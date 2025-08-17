#!/usr/bin/env python3
"""
Test script for Reddit Bot components
"""

import os
import sys
from dotenv import load_dotenv
from llm_integration import LLMManager

def test_environment():
    """Test environment variables"""
    print("Testing environment variables...")
    load_dotenv()
    
    required_reddit = ['REDDIT_CLIENT_ID', 'REDDIT_CLIENT_SECRET', 'REDDIT_USERNAME', 'REDDIT_PASSWORD']
    optional_llm = ['OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 'GOOGLE_API_KEY', 'DEEPSEEK_API_KEY']
    
    missing_reddit = []
    for var in required_reddit:
        if not os.getenv(var):
            missing_reddit.append(var)
    
    available_llm = []
    for var in optional_llm:
        if os.getenv(var):
            available_llm.append(var)
    
    if missing_reddit:
        print(f"❌ Missing Reddit credentials: {', '.join(missing_reddit)}")
        return False
    else:
        print("✓ Reddit credentials found")
    
    if available_llm:
        print(f"✓ LLM providers available: {', '.join(available_llm)}")
    else:
        print("⚠️  No LLM API keys found - bot will use fallback responses")
    
    return True

def test_llm_integration():
    """Test LLM integration"""
    print("\nTesting LLM integration...")
    
    try:
        llm_manager = LLMManager()
        
        if not llm_manager.providers:
            print("⚠️  No LLM providers initialized - using fallback")
        else:
            print(f"✓ {len(llm_manager.providers)} LLM provider(s) initialized")
        
        # Test response generation
        test_response = llm_manager.generate_response(
            "Test post about Python programming",
            "I'm learning Python and need help with loops",
            "python"
        )
        
        print(f"✓ Test response generated: {test_response[:50]}...")
        return True
        
    except Exception as e:
        print(f"❌ LLM integration test failed: {e}")
        return False

def test_reddit_connection():
    """Test Reddit API connection"""
    print("\nTesting Reddit connection...")
    
    try:
        import praw
        from dotenv import load_dotenv
        load_dotenv()
        
        # Check if all required credentials are present
        required_creds = {
            'REDDIT_CLIENT_ID': os.getenv('REDDIT_CLIENT_ID'),
            'REDDIT_CLIENT_SECRET': os.getenv('REDDIT_CLIENT_SECRET'),
            'REDDIT_USERNAME': os.getenv('REDDIT_USERNAME'),
            'REDDIT_PASSWORD': os.getenv('REDDIT_PASSWORD')
        }
        
        missing_creds = [key for key, value in required_creds.items() if not value]
        if missing_creds:
            print(f"❌ Missing Reddit credentials: {', '.join(missing_creds)}")
            print("Please check your .env file")
            return False
        
        print("✓ All Reddit credentials found")
        
        # Test Reddit connection
        reddit = praw.Reddit(
            client_id=required_creds['REDDIT_CLIENT_ID'],
            client_secret=required_creds['REDDIT_CLIENT_SECRET'],
            user_agent=os.getenv('REDDIT_USER_AGENT', 'RedditBot/1.0 Test by /u/' + required_creds['REDDIT_USERNAME']),
            username=required_creds['REDDIT_USERNAME'],
            password=required_creds['REDDIT_PASSWORD']
        )
        
        # Test authentication
        try:
            user = reddit.user.me()
            print(f"✓ Connected to Reddit as: {user.name}")
        except Exception as auth_error:
            print(f"❌ Reddit authentication failed: {auth_error}")
            print("\nTroubleshooting steps:")
            print("1. Verify your Reddit username and password")
            print("2. Check if 2FA is enabled (not supported with password auth)")
            print("3. Verify your app credentials at https://www.reddit.com/prefs/apps")
            print("4. Make sure your app type is 'script'")
            return False
        
        # Test subreddit access (read-only)
        try:
            subreddit = reddit.subreddit('test')
            posts = list(subreddit.hot(limit=1))
            print("✓ Can access subreddits")
        except Exception as sub_error:
            print(f"⚠️  Subreddit access issue: {sub_error}")
        
        return True
        
    except Exception as e:
        print(f"❌ Reddit connection test failed: {e}")
        print("\nCommon solutions:")
        print("- Check your .env file exists and has correct credentials")
        print("- Verify Reddit app is type 'script' not 'web app'")
        print("- Ensure no 2FA is enabled on your Reddit account")
        return False

def test_database():
    """Test database functionality"""
    print("\nTesting database...")
    
    try:
        import sqlite3
        
        # Test database creation
        conn = sqlite3.connect("test_bot_db.db")
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY,
                test_data TEXT
            )
        ''')
        
        cursor.execute("INSERT INTO test_table (test_data) VALUES (?)", ("test",))
        cursor.execute("SELECT * FROM test_table")
        result = cursor.fetchone()
        
        conn.commit()
        conn.close()
        
        # Clean up test database
        os.remove("test_bot_db.db")
        
        print("✓ Database functionality working")
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Reddit Bot Component Tests")
    print("=" * 50)
    
    tests = [
        test_environment,
        test_database,
        test_llm_integration,
        test_reddit_connection
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
    
    print("\n" + "=" * 50)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! Bot is ready to run.")
        print("\nTo start the bot:")
        print("python reddit_bot.py")
    else:
        print("⚠️  Some tests failed. Please fix issues before running the bot.")
        
        if passed == 0:
            print("\nQuick setup checklist:")
            print("1. Copy .env.example to .env")
            print("2. Add your Reddit API credentials to .env")
            print("3. Add at least one LLM API key to .env")
            print("4. Install dependencies: pip install -r requirements.txt")

if __name__ == "__main__":
    main()