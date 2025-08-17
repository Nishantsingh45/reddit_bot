#!/usr/bin/env python3
"""
Reddit Authentication Diagnostic Tool
Helps identify and fix 401 authentication errors
"""

import os
import praw
from dotenv import load_dotenv

def check_env_file():
    """Check if .env file exists and has required variables"""
    print("🔍 Checking .env file...")
    
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("Solution: Copy .env.example to .env and fill in your credentials")
        return False
    
    load_dotenv()
    
    required_vars = [
        'REDDIT_CLIENT_ID',
        'REDDIT_CLIENT_SECRET', 
        'REDDIT_USERNAME',
        'REDDIT_PASSWORD'
    ]
    
    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing.append(var)
        else:
            # Show partial value for verification
            if 'PASSWORD' in var:
                print(f"✓ {var}: {'*' * len(value)}")
            else:
                print(f"✓ {var}: {value[:8]}...")
    
    if missing:
        print(f"❌ Missing variables: {', '.join(missing)}")
        return False
    
    print("✓ All required environment variables found")
    return True

def test_reddit_auth():
    """Test Reddit authentication step by step"""
    print("\n🔐 Testing Reddit authentication...")
    
    try:
        # Create Reddit instance
        reddit = praw.Reddit(
            client_id=os.getenv('REDDIT_CLIENT_ID'),
            client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
            user_agent=f"RedditBot/1.0 by /u/{os.getenv('REDDIT_USERNAME')}",
            username=os.getenv('REDDIT_USERNAME'),
            password=os.getenv('REDDIT_PASSWORD')
        )
        
        print("✓ Reddit client created successfully")
        
        # Test authentication
        user = reddit.user.me()
        print(f"✓ Authentication successful! Logged in as: {user.name}")
        
        # Test basic API access
        subreddit = reddit.subreddit('test')
        posts = list(subreddit.hot(limit=1))
        print("✓ API access working - can read subreddits")
        
        return True
        
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        
        # Provide specific error guidance
        error_str = str(e).lower()
        
        if '401' in error_str or 'unauthorized' in error_str:
            print("\n🔧 401 Unauthorized Error Solutions:")
            print("1. Check your Reddit username and password are correct")
            print("2. Disable 2FA on your Reddit account")
            print("3. Verify your app credentials at https://www.reddit.com/prefs/apps")
            print("4. Make sure your app type is 'script', not 'web app'")
            
        elif '403' in error_str or 'forbidden' in error_str:
            print("\n🔧 403 Forbidden Error Solutions:")
            print("1. Your account might be too new")
            print("2. Try gaining some karma by participating in Reddit")
            print("3. Wait a few hours and try again")
            
        elif 'user_agent' in error_str:
            print("\n🔧 User Agent Error Solutions:")
            print("1. Make your user agent more descriptive")
            print("2. Include your Reddit username in the user agent")
            print("3. Example: 'RedditBot/1.0 by /u/yourusername'")
            
        return False

def check_reddit_app_setup():
    """Guide user through Reddit app setup verification"""
    print("\n📱 Reddit App Setup Checklist:")
    print("Go to https://www.reddit.com/prefs/apps and verify:")
    print("1. ✓ App exists and is active")
    print("2. ✓ App type is 'script' (NOT 'web app')")
    print("3. ✓ Client ID matches your .env file")
    print("4. ✓ Client secret matches your .env file")
    print("\nIf any of these are wrong, update them and try again.")

def check_account_requirements():
    """Check Reddit account requirements"""
    print("\n👤 Reddit Account Requirements:")
    print("1. ✓ Account should be at least a few days old")
    print("2. ✓ Two-factor authentication (2FA) must be DISABLED")
    print("3. ✓ Account should have some karma (participate in Reddit)")
    print("4. ✓ No recent suspicious activity")
    
    print("\nTo disable 2FA:")
    print("- Go to https://www.reddit.com/prefs/update/")
    print("- Find 'Two-factor authentication' section")
    print("- Click 'Disable' if it's currently enabled")

def main():
    """Run complete diagnostic"""
    print("Reddit Authentication Diagnostic Tool")
    print("=" * 50)
    
    # Step 1: Check environment
    if not check_env_file():
        print("\n❌ Fix your .env file first, then run this script again")
        return
    
    # Step 2: Test authentication
    if test_reddit_auth():
        print("\n🎉 SUCCESS! Reddit authentication is working correctly.")
        print("You can now run: python reddit_bot.py")
        return
    
    # Step 3: Provide troubleshooting guidance
    print("\n" + "=" * 50)
    print("TROUBLESHOOTING GUIDE")
    print("=" * 50)
    
    check_reddit_app_setup()
    check_account_requirements()
    
    print("\n📚 Additional Resources:")
    print("- Detailed setup guide: reddit_setup_guide.md")
    print("- Reddit API docs: https://www.reddit.com/dev/api/")
    print("- PRAW docs: https://praw.readthedocs.io/")
    
    print("\n🔄 After making changes, run this script again to test.")

if __name__ == "__main__":
    main()