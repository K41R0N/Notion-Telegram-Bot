"""
Notion-Telegram Bot
Sends daily prompts from Notion database and logs replies back to Notion
Runs as systemd service on Google Cloud VM
"""

import os
import json
import logging
from datetime import datetime
from typing import Optional, Dict, List
import subprocess
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Environment variables
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')
NOTION_DATABASE_ID = os.environ.get('NOTION_DATABASE_ID', '2a2c5bd8799680ea90b8d73fd44a8246')
NOTION_DATA_SOURCE_ID = os.environ.get('NOTION_DATA_SOURCE_ID', 'collection://2a2c5bd8-7996-80fd-aa2f-000bb23ad902')

# State file for tracking
STATE_FILE = os.path.expanduser('~/notion-telegram-bot/bot_state.json')
THREADS_CHAR_LIMIT = 500

class BotState:
    """Manages bot state including last sent prompt and user timezone"""
    
    def __init__(self):
        self.state = self.load_state()
    
    def load_state(self) -> Dict:
        """Load state from file"""
        try:
            if os.path.exists(STATE_FILE):
                with open(STATE_FILE, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading state: {e}")
        
        return {
            'last_sent_prompt': None,
            'user_timezone': 'UTC',
            'pending_replies': []
        }
    
    def save_state(self):
        """Save state to file"""
        try:
            os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
            with open(STATE_FILE, 'w') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving state: {e}")
    
    def set_last_prompt(self, page_url: str, page_id: str, time_type: str):
        """Record the last sent prompt"""
        self.state['last_sent_prompt'] = {
            'page_url': page_url,
            'page_id': page_id,
            'time_type': time_type,
            'sent_at': datetime.now().isoformat()
        }
        self.save_state()
    
    def get_last_prompt(self) -> Optional[Dict]:
        """Get the last sent prompt"""
        return self.state.get('last_sent_prompt')
    
    def clear_last_prompt(self):
        """Clear the last prompt after reply is logged"""
        self.state['last_sent_prompt'] = None
        self.save_state()
    
    def set_timezone(self, timezone: str):
        """Set user timezone"""
        self.state['user_timezone'] = timezone
        self.save_state()
    
    def get_timezone(self) -> str:
        """Get user timezone"""
        return self.state.get('user_timezone', 'UTC')
    
    def add_pending_reply(self, message: str):
        """Add a message to pending replies"""
        if 'pending_replies' not in self.state:
            self.state['pending_replies'] = []
        self.state['pending_replies'].append(message)
        self.save_state()
    
    def get_pending_replies(self) -> List[str]:
        """Get all pending replies"""
        return self.state.get('pending_replies', [])
    
    def clear_pending_replies(self):
        """Clear pending replies after logging"""
        self.state['pending_replies'] = []
        self.save_state()

# Initialize state
bot_state = BotState()

def get_post_time_type(page_name: str) -> str:
    """Detect if page is for morning or evening"""
    name_lower = page_name.lower()
    if 'morning' in name_lower:
        return 'morning'
    elif 'evening' in name_lower:
        return 'evening'
    return 'unknown'

def query_notion_pages_by_date(date_str: str, time_type: str) -> Optional[Dict]:
    """Query Notion database for pages matching date and time type"""
    try:
        search_cmd = [
            'manus-mcp-cli', 'tool', 'call', 'notion-search',
            '--server', 'notion',
            '--input', json.dumps({
                "query": date_str,
                "data_source_url": NOTION_DATA_SOURCE_ID
            })
        ]
        
        result = subprocess.run(
            search_cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            logger.error(f"Notion search failed: {result.stderr}")
            return None
        
        output = result.stdout
        
        if 'Tool execution result:' in output:
            json_str = output.split('Tool execution result:')[1].strip()
            search_results = json.loads(json_str)
            
            for page in search_results.get('results', []):
                page_title = page.get('title', '')
                if get_post_time_type(page_title) == time_type:
                    return fetch_notion_page(page['url'])
            
        return None
        
    except Exception as e:
        logger.error(f"Error querying Notion: {e}")
        return None

def fetch_notion_page(page_url: str) -> Optional[Dict]:
    """Fetch full page content from Notion"""
    try:
        fetch_cmd = [
            'manus-mcp-cli', 'tool', 'call', 'notion-fetch',
            '--server', 'notion',
            '--input', json.dumps({"id": page_url})
        ]
        
        result = subprocess.run(
            fetch_cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            logger.error(f"Notion fetch failed: {result.stderr}")
            return None
        
        output = result.stdout
        
        if 'Tool execution result:' in output:
            json_str = output.split('Tool execution result:')[1].strip()
            return json.loads(json_str)
        
        return None
        
    except Exception as e:
        logger.error(f"Error fetching Notion page: {e}")
        return None

def extract_page_content(page_data: Dict) -> Dict:
    """Extract relevant information from Notion page data"""
    try:
        import re
        text = page_data.get('text', '')
        
        properties_match = re.search(r'<properties>\s*(\{.*?\})\s*</properties>', text, re.DOTALL)
        content_match = re.search(r'<content>\s*(.*?)\s*</content>', text, re.DOTALL)
        
        properties = {}
        if properties_match:
            properties = json.loads(properties_match.group(1))
        
        content = content_match.group(1) if content_match else ''
        
        return {
            'title': page_data.get('title', ''),
            'url': page_data.get('url', ''),
            'properties': properties,
            'content': content.strip()
        }
        
    except Exception as e:
        logger.error(f"Error extracting page content: {e}")
        return None

def format_prompt_message(page_info: Dict) -> str:
    """Format the Notion page content for Telegram"""
    title = page_info['title']
    properties = page_info['properties']
    content = page_info['content']
    
    time_type = get_post_time_type(title)
    emoji = "🌅" if time_type == 'morning' else "🌆"
    greeting = "Good afternoon!" if time_type == 'morning' else "Good evening!"
    
    week_theme = properties.get('Week Theme', 'N/A')
    
    message = f"{greeting}\n\n"
    message += f"{emoji} <b>{title}</b>\n"
    message += f"🎯 <i>{week_theme}</i>\n\n"
    message += content
    message += f"\n\n💬 Reply to this message to log your response to Notion."
    
    return message

def update_notion_page_with_reply(page_url: str, reply_text: str) -> bool:
    """Update Notion page by appending reply under Replies section"""
    try:
        page_data = fetch_notion_page(page_url)
        if not page_data:
            logger.error("Failed to fetch page for update")
            return False
        
        page_info = extract_page_content(page_data)
        current_content = page_info['content']
        
        if '# Replies' in current_content or '## Replies' in current_content:
            new_content = current_content + f"\n\n{reply_text}"
        else:
            new_content = current_content + f"\n\n# Replies\n\n{reply_text}"
        
        page_id = page_url.split('/')[-1].split('?')[0]
        
        update_cmd = [
            'manus-mcp-cli', 'tool', 'call', 'notion-update-page',
            '--server', 'notion',
            '--input', json.dumps({
                "page_id": page_id,
                "content": new_content
            })
        ]
        
        result = subprocess.run(
            update_cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            logger.error(f"Notion update failed: {result.stderr}")
            return False
        
        logger.info(f"Successfully updated Notion page: {page_url}")
        return True
        
    except Exception as e:
        logger.error(f"Error updating Notion page: {e}")
        return False

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text(
        "👋 Welcome to Notion Prompt Bot!\n\n"
        "Commands:\n"
        "/timezone <tz> - Set your timezone (e.g., /timezone America/New_York)\n"
        "/status - Check bot status"
    )

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command"""
    last_prompt = bot_state.get_last_prompt()
    tz = bot_state.get_timezone()
    
    status = f"📊 <b>Bot Status</b>\n\n"
    status += f"🌍 Timezone: {tz}\n"
    
    if last_prompt:
        status += f"📝 Last prompt: {last_prompt['time_type']} ({last_prompt['sent_at']})\n"
    else:
        status += f"📝 No active prompt\n"
    
    await update.message.reply_text(status, parse_mode='HTML')

async def timezone_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /timezone command"""
    if not context.args:
        await update.message.reply_text(
            "❌ Please provide a timezone.\n\n"
            "Example: /timezone America/New_York\n\n"
            "Find your timezone: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones"
        )
        return
    
    timezone = ' '.join(context.args)
    
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo(timezone)
        bot_state.set_timezone(timezone)
        await update.message.reply_text(
            f"✅ Timezone updated to: <b>{timezone}</b>\n\n"
            "Note: This only updates the bot's internal timezone. "
            "You'll need to manually update your cron jobs to match.",
            parse_mode='HTML'
        )
    except Exception as e:
        await update.message.reply_text(
            f"❌ Invalid timezone: {timezone}\n\n"
            "Please use IANA timezone format (e.g., America/New_York, Europe/London)"
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages (replies to prompts)"""
    # Only respond to configured chat
    if str(update.effective_chat.id) != str(TELEGRAM_CHAT_ID):
        logger.warning(f"Ignoring message from unauthorized chat: {update.effective_chat.id}")
        return
    
    text = update.message.text
    
    # Add to pending replies
    bot_state.add_pending_reply(text)
    
    # Get all pending replies
    pending = bot_state.get_pending_replies()
    combined_reply = "\n\n".join(pending)
    
    # Check character count
    char_count = len(combined_reply)
    warning = ""
    if char_count > THREADS_CHAR_LIMIT:
        warning = f"\n\n⚠️ <b>Warning:</b> Your reply is {char_count} characters (Instagram Threads limit is {THREADS_CHAR_LIMIT}). Consider splitting into multiple posts."
    
    # Get last prompt
    last_prompt = bot_state.get_last_prompt()
    
    if not last_prompt:
        await update.message.reply_text("❌ No active prompt to reply to. Replies are cleared after each prompt.")
        bot_state.clear_pending_replies()
        return
    
    # Log to Notion
    success = update_notion_page_with_reply(last_prompt['page_url'], combined_reply)
    
    if success:
        response = f"✅ Reply logged to Notion!\n\n"
        response += f"📝 <b>Your reply ({char_count} chars):</b>\n{combined_reply[:200]}{'...' if len(combined_reply) > 200 else ''}"
        response += warning
        await update.message.reply_text(response, parse_mode='HTML')
        
        # Clear state
        bot_state.clear_last_prompt()
        bot_state.clear_pending_replies()
    else:
        await update.message.reply_text("❌ Failed to log reply to Notion. Please try again or add manually.")

def send_scheduled_prompt(time_type: str):
    """Send scheduled prompt (called by cron)"""
    try:
        logger.info(f"Sending {time_type} prompt")
        
        today = datetime.now().strftime('%Y-%m-%d')
        page_data = query_notion_pages_by_date(today, time_type)
        
        if not page_data:
            logger.warning(f"No {time_type} post found for {today}")
            return
        
        page_info = extract_page_content(page_data)
        message = format_prompt_message(page_info)
        
        # Send via Telegram API directly
        import requests
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            'chat_id': TELEGRAM_CHAT_ID,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        response = requests.post(url, json=payload, timeout=10)
        
        if response.ok:
            page_id = page_info['url'].split('/')[-1].split('?')[0]
            bot_state.set_last_prompt(page_info['url'], page_id, time_type)
            logger.info(f"Successfully sent {time_type} prompt")
        else:
            logger.error(f"Failed to send message: {response.text}")
            
    except Exception as e:
        logger.error(f"Error in send_scheduled_prompt: {e}", exc_info=True)

def main():
    """Main function to run the bot"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set")
        return
    
    if not TELEGRAM_CHAT_ID:
        logger.error("TELEGRAM_CHAT_ID environment variable not set")
        return
    
    logger.info("Starting Notion-Telegram Bot...")
    
    # Create application
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("timezone", timezone_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Run the bot
    logger.info("Bot is running. Press Ctrl+C to stop.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    import sys
    
    # Check if running as cron job
    if len(sys.argv) > 1 and sys.argv[1] in ['morning', 'evening']:
        send_scheduled_prompt(sys.argv[1])
    else:
        main()
