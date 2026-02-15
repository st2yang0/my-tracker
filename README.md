# Serverless Daily Web & Social Update Notifier

A lightweight, automated system that tracks updates from specific websites and social media accounts, sending a consolidated daily summary to your email.

## Features

- **RSS Feed Tracking**: Monitor blogs and news sites with RSS/Atom feeds
- **Social Media Monitoring**: Track X (Twitter) and Zhihu accounts
- **Daily Email Summaries**: Clean HTML emails sent once per day
- **Volume Control**: Automatically limits to top 3 updates per source
- **State Persistence**: Tracks what you've already seen using GitHub repository
- **Self-Hosted**: Runs entirely on GitHub Actions (free tier)

## Quick Start

### 1. Fork/Clone this Repository

```bash
git clone <your-repo-url>
cd <repo-name>
```

### 2. Configure Subscriptions

Edit `subscriptions.json` to add your sources:

```json
{
  "subscriptions": [
    {
      "id": "lilianweng",
      "name": "Lilian Weng's Blog",
      "type": "rss",
      "url": "https://lilianweng.github.io/feed.xml",
      "enabled": true
    },
    {
      "id": "my-twitter",
      "name": "My Twitter",
      "type": "x",
      "handle": "myhandle",
      "enabled": true
    }
  ]
}
```

**Supported Types:**
- `rss`: RSS/Atom feed URLs
- `x`: X (Twitter) handles (without @)
- `zhihu`: Zhihu user handles

### 3. Configure Email Secrets

Go to **Settings → Secrets and variables → Actions** in your GitHub repository and add:

| Secret Name | Description | Example |
|------------|-------------|---------|
| `EMAIL_USER` | Your email address | `your.email@gmail.com` |
| `EMAIL_PASSWORD` | App-specific password (not your main password!) | `xxxx xxxx xxxx xxxx` |
| `EMAIL_TO` | Recipient email address | `recipient@example.com` |
| `SMTP_SERVER` | SMTP server address | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP server port | `587` |

#### Gmail Setup Instructions:

1. **Enable 2-Factor Authentication** on your Google Account
2. **Generate App Password**:
   - Go to Google Account → Security → 2-Step Verification → App passwords
   - Select "Mail" and your device
   - Copy the 16-character password
   - Use this as `EMAIL_PASSWORD` (not your regular Gmail password)

#### Other Email Providers:

- **Outlook/Hotmail**: `smtp.office365.com`, port `587`
- **Yahoo**: `smtp.mail.yahoo.com`, port `587`
- **Custom SMTP**: Use your provider's settings

### 4. Test the Workflow

1. Go to **Actions** tab in your repository
2. Select "Daily Web & Social Update Notifier"
3. Click **Run workflow**
4. Check your email and the workflow logs

### 5. Enable Daily Schedule

The workflow is configured to run daily at 8:00 AM UTC. To change the schedule, edit `.github/workflows/daily_check.yml`:

```yaml
on:
  schedule:
    - cron: '0 8 * * *'  # Daily at 8:00 AM UTC
```

**Cron Format:** `minute hour day month day-of-week`

Common examples:
- `0 8 * * *` - Daily at 8:00 AM UTC
- `0 */6 * * *` - Every 6 hours
- `0 8 * * 1` - Weekly on Monday at 8:00 AM UTC

## Project Structure

```
.
├── .github/
│   └── workflows/
│       └── daily_check.yml    # GitHub Actions workflow
├── main.py                     # Main script
├── scraper.py                  # Content scraping logic
├── email_sender.py             # Email sending module
├── subscriptions.json          # Your subscription configuration
├── state.json                  # Tracking state (auto-managed)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Adding New Sources

### RSS Feeds

Find the RSS feed URL (usually `/feed`, `/rss`, `/feed.xml`, or `/atom.xml`):

```json
{
  "id": "unique-id",
  "name": "Display Name",
  "type": "rss",
  "url": "https://example.com/feed.xml",
  "enabled": true
}
```

### X (Twitter) Accounts

Note: X requires special handling due to API restrictions. The system uses public mirrors which may not always be available.

```json
{
  "id": "twitter-user",
  "name": "User Name",
  "type": "x",
  "handle": "username",  // Without @
  "enabled": true
}
```

### Zhihu Accounts

```json
{
  "id": "zhihu-user",
  "name": "知乎用户",
  "type": "zhihu",
  "handle": "user-handle",  // From URL: zhihu.com/people/HANDLE
  "enabled": true
}
```

## Troubleshooting

### No emails received

1. Check **Actions** tab for workflow errors
2. Verify email secrets are correct
3. Check spam folder
4. Ensure `EMAIL_TO` is set correctly

### RSS feed not working

1. Verify the RSS URL is correct (test in browser)
2. Check if the site requires authentication
3. Some sites block automated requests

### X/Twitter not working

X has strict anti-scraping measures. The system uses public mirrors which may be unreliable. Consider using the official X API if you need reliable access (requires API key).

### Workflow not running

GitHub disables scheduled workflows after 60 days of inactivity. To re-enable:
1. Go to **Actions** tab
2. Select the workflow
3. Click **Enable workflow**

## Customization

### Change Email Template

Edit `email_sender.py` and modify the `_generate_html()` method.

### Adjust Update Limits

Edit `main.py` and change the volume control logic in `find_new_items()`:

```python
# Current: limits to 3 updates per source
if len(new_items) > 3:
    new_items = new_items[:3]
```

### Add New Source Types

Extend `scraper.py` with new methods and update the logic in `main.py`.

## Security Notes

- Never commit email credentials to the repository
- Use app-specific passwords, not your main account password
- The `state.json` file is committed to track seen items - it contains content IDs but no personal data

## License

MIT License - Feel free to modify and use as needed.
