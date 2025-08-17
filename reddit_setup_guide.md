# Reddit API Setup Guide

This guide will help you set up Reddit API credentials to fix the 401 authentication error.

## Step 1: Create a Reddit Application

1. **Go to Reddit Apps page**: https://www.reddit.com/prefs/apps
2. **Click "Create App" or "Create Another App"**
3. **Fill out the form**:
   - **Name**: `RedditBot` (or any name you prefer)
   - **App type**: Select **"script"** (this is crucial!)
   - **Description**: `Bot for automated Reddit responses`
   - **About URL**: Leave blank or use your GitHub repo
   - **Redirect URI**: `http://localhost:8080` (required but not used)
4. **Click "Create app"**

## Step 2: Get Your Credentials

After creating the app, you'll see:
- **Client ID**: The string under your app name (looks like: `abc123def456`)
- **Client Secret**: The "secret" field (looks like: `xyz789uvw012`)

## Step 3: Update Your .env File

Copy `.env.example` to `.env` and fill in your credentials:

```bash
# Reddit API Credentials
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=RedditBot/1.0 by /u/YourUsername
REDDIT_USERNAME=your_reddit_username
REDDIT_PASSWORD=your_reddit_password
```

### Important Notes:

- **Client ID**: Copy exactly from Reddit (no quotes)
- **Client Secret**: Copy exactly from Reddit (no quotes)
- **Username**: Your Reddit username (without /u/)
- **Password**: Your Reddit account password
- **User Agent**: Must be descriptive and include your username

## Step 4: Account Requirements

### ⚠️ Critical Requirements:
1. **No 2FA**: Two-factor authentication must be DISABLED
2. **App Type**: Must be "script", not "web app"
3. **Account Age**: Account should be at least a few days old
4. **Karma**: Having some karma helps avoid restrictions

### To Disable 2FA:
1. Go to https://www.reddit.com/prefs/update/
2. Scroll to "Two-factor authentication"
3. Click "Disable" if it's enabled

## Step 5: Test Your Setup

Run the test script to verify everything works:

```bash
python test_bot.py
```

## Common Issues and Solutions

### 401 Unauthorized Error
- **Wrong credentials**: Double-check client ID and secret
- **2FA enabled**: Disable two-factor authentication
- **Wrong app type**: Must be "script", not "web app"
- **Incorrect username/password**: Verify login credentials

### 403 Forbidden Error
- **Account too new**: Wait a few days
- **Low karma**: Participate in Reddit to gain karma
- **Rate limiting**: Wait and try again

### User Agent Issues
- **Generic user agent**: Make it descriptive with your username
- **Example**: `RedditBot/1.0 by /u/YourUsername`

## Example .env File

```bash
REDDIT_CLIENT_ID=abc123def456ghi789
REDDIT_CLIENT_SECRET=xyz789uvw012rst345
REDDIT_USER_AGENT=RedditBot/1.0 by /u/myusername
REDDIT_USERNAME=myusername
REDDIT_PASSWORD=mypassword123

# LLM API Keys (at least one required)
OPENAI_API_KEY=sk-your-openai-key-here
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key
GOOGLE_API_KEY=your-google-api-key
DEEPSEEK_API_KEY=your-deepseek-key
```

## Testing Individual Components

### Test Reddit Connection Only:
```python
import praw
import os
from dotenv import load_dotenv

load_dotenv()

reddit = praw.Reddit(
    client_id=os.getenv('REDDIT_CLIENT_ID'),
    client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
    user_agent=os.getenv('REDDIT_USER_AGENT'),
    username=os.getenv('REDDIT_USERNAME'),
    password=os.getenv('REDDIT_PASSWORD')
)

try:
    user = reddit.user.me()
    print(f"Success! Connected as: {user.name}")
except Exception as e:
    print(f"Error: {e}")
```

## Reddit API Limits

- **Rate Limit**: 60 requests per minute
- **Daily Limit**: Varies by account age and karma
- **Comment Limit**: ~10 comments per hour for new accounts

## Security Best Practices

1. **Never commit .env**: Add `.env` to `.gitignore`
2. **Use app passwords**: Consider Reddit app-specific passwords
3. **Monitor usage**: Check Reddit API usage regularly
4. **Rotate credentials**: Change passwords periodically

## Need Help?

If you're still having issues:
1. Run `python test_bot.py` and share the output
2. Check Reddit's API status: https://www.redditstatus.com/
3. Verify your account at: https://www.reddit.com/user/me

## Next Steps

Once authentication works:
1. Test with: `python test_bot.py`
2. Start the bot: `python reddit_bot.py`
3. Monitor logs: `tail -f reddit_bot.log`