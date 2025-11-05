# Deployment Checklist

Use this checklist to ensure a smooth deployment of your Notion-Telegram bot.

## Pre-Deployment

### Telegram Setup
- [ ] Created bot with @BotFather
- [ ] Saved bot token securely
- [ ] Obtained chat ID from @userinfobot
- [ ] Tested bot responds to messages

### Notion Setup
- [ ] Database has Date field (date type)
- [ ] Pages are named with "Morning" or "Evening"
- [ ] Pages have content (questions/prompts)
- [ ] Notion MCP server is configured
- [ ] Database ID is correct: `2a2c5bd8799680ea90b8d73fd44a8246`
- [ ] Data source ID is correct: `collection://2a2c5bd8-7996-80fd-aa2f-000bb23ad902`

### Google Cloud Setup
- [ ] Created Google Cloud account
- [ ] Billing is enabled (for free tier)
- [ ] Selected eligible region (us-west1, us-central1, or us-east1)

## VM Creation

- [ ] Created e2-micro VM instance
- [ ] Selected Ubuntu 22.04 LTS
- [ ] Configured 10 GB standard persistent disk
- [ ] VM is running
- [ ] Can connect via SSH

## Bot Deployment

### Automated Setup (Recommended)
- [ ] Connected to VM via SSH
- [ ] Downloaded/cloned bot files
- [ ] Made setup.sh executable (`chmod +x setup.sh`)
- [ ] Ran `./setup.sh`
- [ ] Provided bot token when prompted
- [ ] Provided chat ID when prompted
- [ ] Provided timezone when prompted
- [ ] Setup completed without errors

### Manual Setup (If Automated Failed)
- [ ] Installed system dependencies
- [ ] Created bot directory
- [ ] Copied bot files to VM
- [ ] Created Python virtual environment
- [ ] Installed Python dependencies
- [ ] Tested bot in foreground mode
- [ ] Created systemd service file
- [ ] Updated service file with correct paths and credentials
- [ ] Copied service file to /etc/systemd/system/
- [ ] Ran `sudo systemctl daemon-reload`
- [ ] Enabled service with `sudo systemctl enable`
- [ ] Started service with `sudo systemctl start`
- [ ] Created cron jobs for scheduled prompts
- [ ] Created logs directory

## Verification

### Bot Service
- [ ] Service status shows "active (running)"
- [ ] No errors in logs (`sudo journalctl -u notion-telegram-bot -n 50`)
- [ ] Bot responds to /start command in Telegram
- [ ] Bot responds to /status command
- [ ] Bot survives SSH disconnect

### Scheduled Prompts
- [ ] Cron jobs are listed (`crontab -l`)
- [ ] Morning prompt time is correct (12:00 PM)
- [ ] Evening prompt time is correct (5:00 PM)
- [ ] Manually tested morning prompt works
- [ ] Manually tested evening prompt works
- [ ] Cron logs directory exists (`~/notion-telegram-bot/logs/`)

### Notion Integration
- [ ] Bot can query Notion database
- [ ] Bot can fetch page content
- [ ] Bot can update pages with replies
- [ ] Replies appear under "Replies" section in Notion

### Reply Logging
- [ ] Sent test reply to a prompt
- [ ] Reply was logged to correct Notion page
- [ ] Character count warning works (test with 500+ chars)
- [ ] Multiple messages are combined correctly
- [ ] State is cleared after logging

## Post-Deployment

### Monitoring
- [ ] Checked service logs for any warnings
- [ ] Verified cron logs are being created
- [ ] Tested bot for 24 hours to ensure stability
- [ ] Set up monitoring script (optional)
- [ ] Configured alerts (optional)

### Documentation
- [ ] Documented any custom configuration
- [ ] Noted any issues encountered and solutions
- [ ] Updated README if needed
- [ ] Saved backup of service file
- [ ] Saved backup of crontab

### Security
- [ ] Bot token is not in code or Git
- [ ] Service file permissions are correct
- [ ] Only responds to configured chat ID
- [ ] VM firewall rules are configured (optional)
- [ ] SSH keys are set up (optional)

## Ongoing Maintenance

### Weekly
- [ ] Check service status
- [ ] Review logs for errors
- [ ] Verify prompts are being sent

### Monthly
- [ ] Update system packages (`sudo apt-get update && sudo apt-get upgrade`)
- [ ] Check disk usage (`df -h`)
- [ ] Review cron logs
- [ ] Backup bot_state.json

### As Needed
- [ ] Update bot code
- [ ] Update Python dependencies
- [ ] Rotate credentials
- [ ] Adjust prompt times
- [ ] Update timezone

## Troubleshooting Reference

If something goes wrong, check:

1. **Service status**: `sudo systemctl status notion-telegram-bot`
2. **Service logs**: `sudo journalctl -u notion-telegram-bot -n 100`
3. **Cron logs**: `tail -f ~/notion-telegram-bot/logs/cron.log`
4. **Test manually**: `cd ~/notion-telegram-bot && ./venv/bin/python3 bot.py morning`
5. **Check crontab**: `crontab -l`
6. **Verify MCP**: `manus-mcp-cli tool list --server notion`

## Success Criteria

Your deployment is successful when:

✅ Bot service is running and stable  
✅ Bot responds to commands in Telegram  
✅ Morning prompts are sent at 12:00 PM  
✅ Evening prompts are sent at 5:00 PM  
✅ Replies are logged to Notion correctly  
✅ Bot survives VM reboots  
✅ No errors in logs  
✅ State persists between restarts  

## Notes

- Keep this checklist for future reference
- Document any custom steps you took
- Share your experience to help others
- Update this checklist based on your deployment

---

**Deployment Date**: _______________  
**Deployed By**: _______________  
**VM Name**: _______________  
**Region**: _______________  
**Timezone**: _______________  
