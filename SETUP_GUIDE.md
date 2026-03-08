# Instagram Auto-Post Setup Guide

## 1. Install Dependencies
```bash
pip install anthropic requests python-dotenv pillow
```

## 2. Setup Your .env File
Rename `.env.template` to `.env` and fill in your API keys.

## 3. Get Your Instagram Account ID
Run this in your terminal (replace with your token):
```bash
curl "https://graph.facebook.com/v19.0/me/accounts?access_token=YOUR_TOKEN"
```
Then:
```bash
curl "https://graph.facebook.com/v19.0/PAGE_ID?fields=instagram_business_account&access_token=YOUR_TOKEN"
```

## 4. Test the Script
```bash
python instagram_automation.py
```

## 5. Schedule Daily Auto-Posts

### On Mac/Linux (cron job - runs every day at 9 AM):
```bash
crontab -e
# Add this line:
0 9 * * * /usr/bin/python3 /path/to/instagram_automation.py >> /path/to/log.txt 2>&1
```

### On Windows (Task Scheduler):
1. Open Task Scheduler
2. Create Basic Task → Daily → 9:00 AM
3. Action: Start a Program → `python.exe`
4. Arguments: `C:\path\to\instagram_automation.py`

### On a Server (always-on, recommended):
Use a free server like **Railway.app** or **Render.com** with a cron job.

## 6. Customize Your Content
Edit the `DAILY_THEMES` list in the script to match your niche/aesthetic.

## Notes
- Stability AI gives ~25 free image credits/month. Upgrade for daily use.
- Instagram allows up to 25 API posts per day.
- For production image hosting, use Cloudinary (free tier: 25GB/month).
