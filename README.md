# Notion-Telegram Bot (VM Deployment)

An interactive Telegram bot that sends daily prompts from your Notion database and logs your replies back to Notion. Deployed on Google Cloud Always Free tier VM with systemd for 24/7 operation.

## Features

✅ **Dual Daily Scheduling** - Morning prompts at noon, evening prompts at 5 PM  
✅ **Smart Time Detection** - Automatically detects "Morning" or "Evening" from page names  
✅ **Reply Logging** - Logs your Telegram replies directly to the Notion page  
✅ **Timezone Management** - Change your timezone anytime with `/timezone` command  
✅ **Character Warnings** - Warns when replies exceed Instagram Threads' 500-character limit  
✅ **Multi-Message Support** - Combines multiple consecutive messages into one reply  
✅ **Always Free** - Runs on Google Cloud e2-micro VM (free tier)  
✅ **Persistent State** - State survives reboots and restarts  
✅ **Auto-Restart** - systemd ensures bot runs 24/7 with automatic recovery  

## Architecture

```
Google Cloud VM (e2-micro)
    ↓
systemd service (bot.py running 24/7)
    ↓
Telegram Bot API (polling)
    ↓
Cron jobs (12 PM & 5 PM daily)
    ↓
Notion MCP (query & update pages)
```

## Prerequisites

### Required Accounts
- [x] Telegram account
- [x] Notion database with Date field and pages named with "Morning"/"Evening"
- [x] Google Cloud account (free tier eligible)

### Required Tools
- [x] SSH access to Google Cloud VM
- [x] Notion MCP server configured on VM

### Notion Database Requirements
- Database must have a `Date` property (date type)
- Pages must be named with "Morning" or "Evening" (e.g., "Friday 2025-11-07 - Morning")
- Pages must have content (questions/prompts)

## Quick Start (15 minutes)

### 1. Create Telegram Bot (5 minutes)

1. Open Telegram, search for `@BotFather`
2. Send: `/newbot`
3. Name your bot (e.g., "My Notion Bot")
4. Choose username (e.g., "my_notion_bot")
5. **Save the bot token** (looks like `123456789:ABCdef...`)
6. Search for `@userinfobot`
7. Send: `/start`
8. **Save your chat ID** (numeric, e.g., `123456789`)

### 2. Create Google Cloud VM (5 minutes)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to **Compute Engine** → **VM instances**
3. Click **Create Instance**
4. Configure:
   - **Name**: `notion-telegram-bot`
   - **Region**: `us-west1`, `us-central1`, or `us-east1` (for free tier)
   - **Machine type**: `e2-micro` (0.25-1 vCPU, 1 GB memory)
   - **Boot disk**: Ubuntu 22.04 LTS, 10 GB standard persistent disk
5. Click **Create**
6. Wait for VM to start, then click **SSH** to connect

### 3. Deploy Bot (5 minutes)

In the SSH terminal:

```bash
# Download bot files
wget https://github.com/YOUR_USERNAME/notion-telegram-bot/archive/refs/heads/main.zip
unzip main.zip
cd notion-telegram-bot-main

# Or clone with git
git clone https://github.com/YOUR_USERNAME/notion-telegram-bot.git
cd notion-telegram-bot

# Run automated setup
chmod +x setup.sh
./setup.sh
```

The script will prompt you for:
- Telegram bot token
- Telegram chat ID
- Your timezone

That's it! The bot is now running 24/7.

## Manual Setup (Alternative)

If you prefer manual setup or the automated script fails:

### Step 1: Install System Dependencies

```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv git nano cron
```

### Step 2: Set Up Bot Directory

```bash
cd ~
mkdir -p notion-telegram-bot
cd notion-telegram-bot

# Copy bot files here (bot.py, requirements.txt, etc.)
```

### Step 3: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 4: Test Bot

```bash
export TELEGRAM_BOT_TOKEN="your_token_here"
export TELEGRAM_CHAT_ID="your_chat_id_here"
python3 bot.py
```

Press Ctrl+C to stop after verifying it works.

### Step 5: Create systemd Service

Create service file:

```bash
nano notion-telegram-bot.service
```

Paste this content (replace `YOUR_USERNAME`, `YOUR_BOT_TOKEN`, and `YOUR_CHAT_ID`):

```ini
[Unit]
Description=Notion Telegram Bot - Daily Prompts and Reply Logging
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/notion-telegram-bot
Environment="TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN"
Environment="TELEGRAM_CHAT_ID=YOUR_CHAT_ID"
Environment="NOTION_DATABASE_ID=2a2c5bd8799680ea90b8d73fd44a8246"
Environment="NOTION_DATA_SOURCE_ID=collection://2a2c5bd8-7996-80fd-aa2f-000bb23ad902"
ExecStart=/home/YOUR_USERNAME/notion-telegram-bot/venv/bin/python3 /home/YOUR_USERNAME/notion-telegram-bot/bot.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Save and exit (Ctrl+X, Y, Enter).

Install and start the service:

```bash
sudo cp notion-telegram-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable notion-telegram-bot
sudo systemctl start notion-telegram-bot
sudo systemctl status notion-telegram-bot
```

### Step 6: Set Up Cron Jobs

Edit crontab:

```bash
crontab -e
```

Add these lines (replace `/home/YOUR_USERNAME` with your actual path):

```cron
# Morning prompts at 12:00 PM
0 12 * * * cd /home/YOUR_USERNAME/notion-telegram-bot && /home/YOUR_USERNAME/notion-telegram-bot/venv/bin/python3 /home/YOUR_USERNAME/notion-telegram-bot/bot.py morning >> /home/YOUR_USERNAME/notion-telegram-bot/logs/cron.log 2>&1

# Evening prompts at 5:00 PM
0 17 * * * cd /home/YOUR_USERNAME/notion-telegram-bot && /home/YOUR_USERNAME/notion-telegram-bot/venv/bin/python3 /home/YOUR_USERNAME/notion-telegram-bot/bot.py evening >> /home/YOUR_USERNAME/notion-telegram-bot/logs/cron.log 2>&1
```

Save and exit.

Create logs directory:

```bash
mkdir -p ~/notion-telegram-bot/logs
```

## Usage

### Receiving Prompts

The bot will automatically send you prompts at:
- **12:00 PM** (noon) - Morning prompts
- **5:00 PM** - Evening prompts

Example message:
```
Good afternoon!

🌅 Friday 2025-11-07 - Morning
🎯 Week 1: Wake-Up Call

1. How have you felt like a 'digital serf' this week?
2. What's the true purpose of the platforms we use daily?
3. When did the line between 'user' and 'product' blur for you?
4. If your attention is the new currency, what are you buying with it?
5. Are we building on platforms, or just for them? What's the difference?

💬 Reply to this message to log your response to Notion.
```

### Replying to Prompts

Simply send a message in Telegram after receiving a prompt. You can send multiple messages and they'll be combined into one reply.

The bot will:
1. Combine multiple consecutive messages
2. Check character count and warn if > 500 characters
3. Log your reply to the Notion page under "Replies" section
4. Confirm successful logging

### Commands

| Command | Description |
|---------|-------------|
| `/start` | Show welcome message |
| `/status` | Check bot status and last prompt |
| `/timezone <tz>` | Change timezone (e.g., `/timezone America/Los_Angeles`) |

### Changing Timezone

Use the `/timezone` command in Telegram:

```
/timezone America/Los_Angeles
```

**Note:** This updates the bot's internal timezone tracking. The cron jobs use the system timezone. To change the system timezone:

```bash
# Check current timezone
timedatectl

# Change timezone
sudo timedatectl set-timezone America/Los_Angeles

# Verify
timedatectl
```

## Management Commands

### Service Management

```bash
# Check status
sudo systemctl status notion-telegram-bot

# View logs (live)
sudo journalctl -u notion-telegram-bot -f

# View recent logs
sudo journalctl -u notion-telegram-bot -n 100

# Restart bot
sudo systemctl restart notion-telegram-bot

# Stop bot
sudo systemctl stop notion-telegram-bot

# Start bot
sudo systemctl start notion-telegram-bot
```

### Cron Logs

```bash
# View cron logs
tail -f ~/notion-telegram-bot/logs/cron.log

# View recent cron logs
tail -n 50 ~/notion-telegram-bot/logs/cron.log
```

### Manual Testing

Test prompt sending without waiting for cron:

```bash
cd ~/notion-telegram-bot
source venv/bin/activate

# Test morning prompt
python3 bot.py morning

# Test evening prompt
python3 bot.py evening
```

## Troubleshooting

### Bot not responding to messages

1. Check if service is running:
   ```bash
   sudo systemctl status notion-telegram-bot
   ```

2. Check logs for errors:
   ```bash
   sudo journalctl -u notion-telegram-bot -n 50
   ```

3. Restart service:
   ```bash
   sudo systemctl restart notion-telegram-bot
   ```

### Prompts not being sent

1. Check cron logs:
   ```bash
   tail -f ~/notion-telegram-bot/logs/cron.log
   ```

2. Test manually:
   ```bash
   cd ~/notion-telegram-bot
   ./venv/bin/python3 bot.py morning
   ```

3. Verify crontab:
   ```bash
   crontab -l
   ```

### Module not found errors

```bash
cd ~/notion-telegram-bot
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart notion-telegram-bot
```

### Permission denied errors

Check service file has correct username:

```bash
whoami  # Check your username
sudo nano /etc/systemd/system/notion-telegram-bot.service
# Update User, WorkingDirectory, and ExecStart paths
sudo systemctl daemon-reload
sudo systemctl restart notion-telegram-bot
```

### Notion integration not working

1. Verify MCP server is configured:
   ```bash
   manus-mcp-cli tool list --server notion
   ```

2. Test Notion query:
   ```bash
   manus-mcp-cli tool call notion-search --server notion --input '{"query":"test","data_source_url":"collection://2a2c5bd8-7996-80fd-aa2f-000bb23ad902"}'
   ```

### Service fails to start

View detailed error logs:

```bash
sudo journalctl -u notion-telegram-bot -xe
```

Common issues:
- Wrong paths in service file
- Missing environment variables
- Python dependencies not installed
- Virtual environment not created

## Cost Breakdown

### Google Cloud Always Free Tier

| Resource | Free Tier Limit | Usage | Cost |
|----------|----------------|-------|------|
| e2-micro VM | 1 instance/month | 1 instance | $0 |
| Standard disk | 30 GB-months | 10 GB | $0 |
| Outbound traffic | 1 GB/month (North America) | ~100 MB | $0 |

**Total Monthly Cost: $0** ✅

**Requirements to stay free:**
- Use e2-micro instance type
- Deploy in us-west1, us-central1, or us-east1
- Use standard persistent disk (not SSD)
- Keep outbound traffic under 1 GB/month

### Other Services
- Telegram Bot API: Free
- Notion API: Free

## File Structure

```
notion-telegram-bot/
├── bot.py                          # Main bot application
├── requirements.txt                # Python dependencies
├── setup.sh                        # Automated setup script
├── notion-telegram-bot.service     # systemd service template
├── README_VM.md                    # This file
├── QUICKSTART.md                   # Quick start guide
├── .gitignore                      # Git ignore rules
├── .env.example                    # Environment variables template
├── venv/                           # Python virtual environment (created during setup)
├── logs/                           # Log files (created during setup)
│   └── cron.log                    # Cron job logs
└── bot_state.json                  # Bot state (created at runtime)
```

## Security Best Practices

### Credentials
- ✅ Bot token stored in systemd service file (not in code)
- ✅ Service file readable only by root
- ✅ No credentials committed to Git
- ✅ State file stored in user directory

### VM Security
- Keep system updated: `sudo apt-get update && sudo apt-get upgrade`
- Use firewall rules to restrict access
- Monitor logs for suspicious activity
- Use SSH keys instead of passwords

### Bot Security
- Only responds to configured chat ID
- Validates all user input
- Logs errors without exposing sensitive data
- Uses HTTPS for all API calls

## Updating the Bot

### Update Code

```bash
cd ~/notion-telegram-bot
git pull  # If using git

# Or download new version
wget https://github.com/YOUR_USERNAME/notion-telegram-bot/archive/refs/heads/main.zip
unzip -o main.zip
```

### Update Dependencies

```bash
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

### Restart Service

```bash
sudo systemctl restart notion-telegram-bot
```

## Backup and Recovery

### Backup State File

```bash
cp ~/notion-telegram-bot/bot_state.json ~/bot_state_backup.json
```

### Restore State

```bash
cp ~/bot_state_backup.json ~/notion-telegram-bot/bot_state.json
sudo systemctl restart notion-telegram-bot
```

## Monitoring

### Set Up Monitoring

Create a monitoring script:

```bash
nano ~/check_bot.sh
```

Add:

```bash
#!/bin/bash
if ! systemctl is-active --quiet notion-telegram-bot; then
    echo "Bot is down! Restarting..."
    sudo systemctl restart notion-telegram-bot
fi
```

Make executable and add to crontab:

```bash
chmod +x ~/check_bot.sh
crontab -e
# Add: */5 * * * * ~/check_bot.sh
```

### View Resource Usage

```bash
# CPU and memory usage
top

# Disk usage
df -h

# Service resource usage
systemctl status notion-telegram-bot
```

## FAQ

**Q: Can I run multiple bots on the same VM?**  
A: Yes, create separate directories and service files for each bot.

**Q: What happens if the VM restarts?**  
A: The bot automatically starts on boot thanks to systemd.

**Q: Can I change the prompt times?**  
A: Yes, edit the crontab (`crontab -e`) and change the schedule.

**Q: How do I stop receiving prompts temporarily?**  
A: Comment out the cron jobs: `crontab -e` and add `#` before each line.

**Q: Can I use this with a different Notion database?**  
A: Yes, update the `NOTION_DATABASE_ID` and `NOTION_DATA_SOURCE_ID` in the service file.

**Q: Does this work outside Google Cloud?**  
A: Yes, it works on any Linux server with systemd and cron.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review service logs: `sudo journalctl -u notion-telegram-bot -n 100`
3. Review cron logs: `tail -f ~/notion-telegram-bot/logs/cron.log`
4. Open an issue on GitHub

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Built with [python-telegram-bot](https://python-telegram-bot.org/)
- Powered by [Notion API](https://developers.notion.com/)
- Deployed on [Google Cloud Always Free tier](https://cloud.google.com/free)

---

**Made with ❤️ for daily reflection and journaling**
