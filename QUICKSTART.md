# Quick Start Guide (VM Deployment)

Get your Notion-Telegram bot running on Google Cloud VM in 15 minutes!

## Prerequisites Checklist

- [ ] Telegram account
- [ ] Notion database with Date field and pages named with "Morning"/"Evening"
- [ ] Google Cloud account (free tier eligible)

## Step-by-Step Setup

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

**Configuration:**
- **Name**: `notion-telegram-bot`
- **Region**: `us-west1` (Oregon), `us-central1` (Iowa), or `us-east1` (South Carolina)
- **Machine type**: `e2-micro` (Always Free eligible)
- **Boot disk**: 
  - Operating system: Ubuntu
  - Version: Ubuntu 22.04 LTS
  - Size: 10 GB
  - Type: Standard persistent disk

4. Click **Create**
5. Wait ~30 seconds for VM to start
6. Click **SSH** button to connect

### 3. Deploy Bot (5 minutes)

In the SSH terminal window:

```bash
# Install git (if not already installed)
sudo apt-get update && sudo apt-get install -y git

# Clone the repository
git clone https://github.com/YOUR_USERNAME/notion-telegram-bot.git
cd notion-telegram-bot

# Or download directly
wget https://github.com/YOUR_USERNAME/notion-telegram-bot/archive/refs/heads/main.zip
unzip main.zip
cd notion-telegram-bot-main

# Run automated setup
chmod +x setup.sh
./setup.sh
```

**The script will prompt you for:**

1. **Telegram Bot Token**: Paste the token from @BotFather
2. **Telegram Chat ID**: Paste your chat ID from @userinfobot
3. **Timezone**: Enter your timezone (e.g., `America/New_York`, `Europe/London`, `Asia/Tokyo`)

**What the script does:**
- ✅ Installs system dependencies (Python, pip, venv, git, nano, cron)
- ✅ Creates Python virtual environment
- ✅ Installs bot dependencies
- ✅ Creates systemd service for 24/7 operation
- ✅ Sets up cron jobs for daily prompts (12 PM & 5 PM)
- ✅ Starts the bot service
- ✅ Verifies everything is working

### 4. Test Your Bot (2 minutes)

1. Open Telegram
2. Find your bot (search for the username you created)
3. Send: `/start`
4. You should get a welcome message!

**Test scheduled prompts manually:**

```bash
cd ~/notion-telegram-bot
./venv/bin/python3 bot.py morning
```

You should receive a prompt from your Notion database!

## What Happens Next?

- **12:00 PM** (noon) - You'll receive morning prompts
- **5:00 PM** - You'll receive evening prompts
- **Reply to prompts** - Your replies will be logged to Notion automatically
- **Bot runs 24/7** - Even if you close SSH, the bot keeps running

## Verify Everything is Working

### Check Bot Service Status

```bash
sudo systemctl status notion-telegram-bot
```

You should see: `Active: active (running)`

### View Bot Logs

```bash
sudo journalctl -u notion-telegram-bot -f
```

Press Ctrl+C to stop viewing logs.

### Check Cron Jobs

```bash
crontab -l
```

You should see two entries for morning and evening prompts.

## Common Issues

### "git: command not found"

```bash
sudo apt-get install git -y
```

### "nano: command not found"

```bash
sudo apt-get install nano -y
# Or use vi instead: vi filename
```

### Bot service failed to start

Check logs:
```bash
sudo journalctl -u notion-telegram-bot -xe
```

Most common causes:
- Wrong bot token or chat ID
- Python dependencies not installed
- Virtual environment not created

**Fix:**
```bash
cd ~/notion-telegram-bot
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart notion-telegram-bot
```

### Prompts not being sent

Check cron logs:
```bash
tail -f ~/notion-telegram-bot/logs/cron.log
```

Test manually:
```bash
cd ~/notion-telegram-bot
./venv/bin/python3 bot.py morning
```

### Timezone issues

Check system timezone:
```bash
timedatectl
```

Change timezone:
```bash
sudo timedatectl set-timezone America/New_York
```

## Useful Commands

### Service Management

| Command | Description |
|---------|-------------|
| `sudo systemctl status notion-telegram-bot` | Check if bot is running |
| `sudo systemctl restart notion-telegram-bot` | Restart bot |
| `sudo systemctl stop notion-telegram-bot` | Stop bot |
| `sudo systemctl start notion-telegram-bot` | Start bot |
| `sudo journalctl -u notion-telegram-bot -f` | View live logs |

### Testing

| Command | Description |
|---------|-------------|
| `cd ~/notion-telegram-bot && ./venv/bin/python3 bot.py morning` | Test morning prompt |
| `cd ~/notion-telegram-bot && ./venv/bin/python3 bot.py evening` | Test evening prompt |
| `tail -f ~/notion-telegram-bot/logs/cron.log` | View cron logs |

### Bot Commands (in Telegram)

| Command | Description |
|---------|-------------|
| `/start` | Show welcome message |
| `/status` | Check bot status |
| `/timezone <tz>` | Change timezone |

## Timezone Examples

- **US Eastern**: `America/New_York`
- **US Pacific**: `America/Los_Angeles`
- **US Central**: `America/Chicago`
- **UK**: `Europe/London`
- **Central Europe**: `Europe/Paris`
- **Japan**: `Asia/Tokyo`
- **Australia**: `Australia/Sydney`

Full list: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones

## Cost

**$0/month** - Everything runs on Google Cloud Always Free tier!

**Requirements to stay free:**
- Use e2-micro instance
- Deploy in us-west1, us-central1, or us-east1
- Keep disk under 30 GB
- Keep outbound traffic under 1 GB/month

## Next Steps

- Read the full [README_VM.md](README_VM.md) for detailed documentation
- Customize message formats in `bot.py`
- Set up monitoring (optional)
- Configure firewall rules (optional)

## Getting Help

1. Check the [README_VM.md](README_VM.md) Troubleshooting section
2. View service logs: `sudo journalctl -u notion-telegram-bot -n 100`
3. View cron logs: `tail -f ~/notion-telegram-bot/logs/cron.log`
4. Open an issue on GitHub

---

**Happy journaling! 📝**
