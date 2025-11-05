#!/bin/bash

# Automated setup script for Notion-Telegram Bot on Google Cloud VM
# Follows best practices from deployment methodology

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}╔════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Notion-Telegram Bot Setup Script            ║${NC}"
echo -e "${GREEN}║   VM-based deployment with systemd             ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════╝${NC}\n"

# Auto-detect username and paths
USERNAME=$(whoami)
BOT_DIR="$HOME/notion-telegram-bot"

echo -e "${BLUE}[INFO]${NC} Detected username: ${GREEN}$USERNAME${NC}"
echo -e "${BLUE}[INFO]${NC} Bot directory: ${GREEN}$BOT_DIR${NC}\n"

# Check if we're in the bot directory
if [ ! -f "bot.py" ]; then
    echo -e "${RED}[ERROR]${NC} bot.py not found. Please run this script from the bot directory."
    exit 1
fi

# Get bot credentials
echo -e "${YELLOW}[STEP 1/7]${NC} Collecting bot credentials"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -z "$TELEGRAM_BOT_TOKEN" ]; then
    read -p "Enter your Telegram Bot Token: " TELEGRAM_BOT_TOKEN
fi

if [ -z "$TELEGRAM_CHAT_ID" ]; then
    read -p "Enter your Telegram Chat ID: " TELEGRAM_CHAT_ID
fi

if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ -z "$TELEGRAM_CHAT_ID" ]; then
    echo -e "${RED}[ERROR]${NC} Bot token and chat ID are required."
    exit 1
fi

echo -e "${GREEN}✓${NC} Credentials collected\n"

# Install system dependencies
echo -e "${YELLOW}[STEP 2/7]${NC} Installing system dependencies"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

sudo apt-get update -qq
sudo apt-get install -y python3-pip python3-venv git nano cron

echo -e "${GREEN}✓${NC} System dependencies installed\n"

# Create virtual environment
echo -e "${YELLOW}[STEP 3/7]${NC} Creating Python virtual environment"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓${NC} Virtual environment created"
else
    echo -e "${BLUE}[INFO]${NC} Virtual environment already exists"
fi

# Activate and install dependencies
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo -e "${GREEN}✓${NC} Python dependencies installed\n"

# Create systemd service file
echo -e "${YELLOW}[STEP 4/7]${NC} Creating systemd service"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Generate service file with actual values
cat > notion-telegram-bot.service.tmp << EOF
[Unit]
Description=Notion Telegram Bot - Daily Prompts and Reply Logging
After=network.target

[Service]
Type=simple
User=$USERNAME
WorkingDirectory=$BOT_DIR
Environment="TELEGRAM_BOT_TOKEN=$TELEGRAM_BOT_TOKEN"
Environment="TELEGRAM_CHAT_ID=$TELEGRAM_CHAT_ID"
Environment="NOTION_DATABASE_ID=2a2c5bd8799680ea90b8d73fd44a8246"
Environment="NOTION_DATA_SOURCE_ID=collection://2a2c5bd8-7996-80fd-aa2f-000bb23ad902"
ExecStart=$BOT_DIR/venv/bin/python3 $BOT_DIR/bot.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

sudo cp notion-telegram-bot.service.tmp /etc/systemd/system/notion-telegram-bot.service
rm notion-telegram-bot.service.tmp

echo -e "${GREEN}✓${NC} Systemd service file created\n"

# Set up cron jobs
echo -e "${YELLOW}[STEP 5/7]${NC} Setting up cron jobs for scheduled prompts"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

read -p "Enter your timezone (e.g., America/New_York) [default: UTC]: " USER_TIMEZONE
USER_TIMEZONE=${USER_TIMEZONE:-UTC}

# Create cron job entries
CRON_MORNING="0 12 * * * cd $BOT_DIR && $BOT_DIR/venv/bin/python3 $BOT_DIR/bot.py morning >> $BOT_DIR/logs/cron.log 2>&1"
CRON_EVENING="0 17 * * * cd $BOT_DIR && $BOT_DIR/venv/bin/python3 $BOT_DIR/bot.py evening >> $BOT_DIR/logs/cron.log 2>&1"

# Create logs directory
mkdir -p logs

# Add to crontab if not already present
(crontab -l 2>/dev/null | grep -v "notion-telegram-bot"; echo "$CRON_MORNING"; echo "$CRON_EVENING") | crontab -

echo -e "${GREEN}✓${NC} Cron jobs configured"
echo -e "${BLUE}[INFO]${NC} Morning prompts: 12:00 PM daily"
echo -e "${BLUE}[INFO]${NC} Evening prompts: 5:00 PM daily"
echo -e "${BLUE}[INFO]${NC} Note: Cron uses system timezone. Current: $(timedatectl | grep 'Time zone' | awk '{print $3}')"
echo ""

# Test bot before enabling service
echo -e "${YELLOW}[STEP 6/7]${NC} Testing bot configuration"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo -e "${BLUE}[INFO]${NC} Starting bot in test mode (5 seconds)..."
timeout 5 $BOT_DIR/venv/bin/python3 $BOT_DIR/bot.py || true

echo -e "${GREEN}✓${NC} Bot test completed (check Telegram for /start message)\n"

# Enable and start service
echo -e "${YELLOW}[STEP 7/7]${NC} Enabling and starting systemd service"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

sudo systemctl daemon-reload
sudo systemctl enable notion-telegram-bot
sudo systemctl start notion-telegram-bot

# Wait a moment for service to start
sleep 2

# Check service status
if sudo systemctl is-active --quiet notion-telegram-bot; then
    echo -e "${GREEN}✓${NC} Service is running!\n"
else
    echo -e "${RED}✗${NC} Service failed to start. Checking logs...\n"
    sudo journalctl -u notion-telegram-bot -n 20 --no-pager
    exit 1
fi

# Display summary
echo -e "${GREEN}╔════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║          Setup Complete! 🎉                    ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════╝${NC}\n"

echo -e "${BLUE}Service Status:${NC}"
sudo systemctl status notion-telegram-bot --no-pager -l

echo -e "\n${BLUE}Useful Commands:${NC}"
echo "  Check status:    sudo systemctl status notion-telegram-bot"
echo "  View logs:       sudo journalctl -u notion-telegram-bot -f"
echo "  Restart bot:     sudo systemctl restart notion-telegram-bot"
echo "  Stop bot:        sudo systemctl stop notion-telegram-bot"
echo "  View cron logs:  tail -f $BOT_DIR/logs/cron.log"

echo -e "\n${BLUE}Scheduled Prompts:${NC}"
echo "  Morning: 12:00 PM daily"
echo "  Evening: 5:00 PM daily"

echo -e "\n${BLUE}Test Commands:${NC}"
echo "  Test morning prompt: cd $BOT_DIR && ./venv/bin/python3 bot.py morning"
echo "  Test evening prompt: cd $BOT_DIR && ./venv/bin/python3 bot.py evening"

echo -e "\n${YELLOW}Next Steps:${NC}"
echo "  1. Send /start to your bot in Telegram"
echo "  2. Test with: cd $BOT_DIR && ./venv/bin/python3 bot.py morning"
echo "  3. Monitor logs: sudo journalctl -u notion-telegram-bot -f"

echo -e "\n${GREEN}Happy journaling! 📝${NC}\n"
