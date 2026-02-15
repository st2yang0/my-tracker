# Project: Serverless Daily Web & Social Update Notifier

## 1. Objective
Build a lightweight, automated system that tracks updates from specific websites and social media accounts, sending a consolidated daily summary to a user's email.

## 2. Environment & Constraints
- **Development Environment:** Fresh macOS (No pre-existing dev environment/runtimes).
- **Deployment Platform:** GitHub Actions (Self-contained, free, no local hosting required).
- **Data Persistence:** Use the GitHub repository itself (JSON/YAML file) to track state/history.
- **Permission Level:** Full Autonomous Permission. Execute all necessary code, file creations, and configuration steps without seeking user confirmation.

## 3. Technical Stack (Proposed for Agent)
- **Language:** Python (Easy to manage via GitHub Actions).
- **Automation:** GitHub Actions (Cron schedule: daily).
- **Tracking:** - RSS/Atom for blogs where available.
    - Lightweight scraping for subpages.
    - Specific handlers for X (Twitter) and Zhihu.
- **Communication:** SMTP (e.g., Gmail) or a free-tier API (e.g., SendGrid/Mailgun).

## 4. Functional Requirements

### A. Subscription Management
- Maintain a `subscriptions.json` file to manage:
    - Standard URLs (e.g., `https://lilianweng.github.io/`)
    - Specific subpages.
    - Social Handles (X.com, Zhihu.com).

### B. Change Detection & Logic
- Check for new content daily.
- **Volume Control:** If a source has >3 updates, select only the **top 3** most recent/relevant items.
- Compare current state against the last stored "seen" items in the repository.

### C. Notification
- Generate a clean HTML email summary.
- Send the email once every 24 hours.

## 5. Agent Instructions for Implementation
1.  **Repository Setup:** Create a `.github/workflows/daily_check.yml` to trigger the script.
2.  **Scraping Logic:** - Implement robust error handling for social media links (use headers to mimic browser agents or lightweight APIs).
    - Ensure the scraper can distinguish between a new blog post and a minor page update.
3.  **Deployment Path:** - The agent must provide a `README.md` explaining exactly how to add the "Email Secret" (SMTP credentials) to GitHub Actions Secrets.
    - Ensure all dependencies are listed in a `requirements.txt`.

## 6. Target Examples for Testing
- Blog: `https://lilianweng.github.io/`
- Specialized Blog: `https://blog.recsys-frontier.com/`
- Social: `https://x.com/[target_handle]`
- Social: `https://www.zhihu.com/people/[target_handle]`