#!/usr/bin/env python3
"""
Setup script for Reddit Bot
"""

import os
import sqlite3
from dotenv import load_dotenv

def create_env_file():
    """Create .env file from template if it doesn't exist"""
    if not os.path.exists('.env'):
        if os.path.exists('.env.example'):
            print("Creating .env file from template...")
            with open('.env.example', 'r') as example:
                with open('.env', 'w') as env_file:
                    env_file.write(example.read())
            print("✓ .env file created. Please edit it with your API credentials.")
        else:
            print("❌ .env.example not found!")
    else:
        print("✓ .env file already exists")

def test_database():
    """Test database creation"""
    try:
        conn = sqlite3.connect("test_bot.db")
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        conn.close()
        os.remove("test_bot.db")
        print("✓ Database functionality working")
    except Exception as e:
        print(f"❌ Database test failed: {e}")

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = ['praw', 'openai', 'anthropic']
    missing = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} not installed")
    
    if missing:
        print(f"\nInstall missing packages with:")
        print(f"pip install {' '.join(missing)}")
        return False
    return True

def main():
    print("Reddit Bot Setup")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies first")
        return
    
    # Create .env file
    create_env_file()
    
    # Test database
    test_database()
    
    print("\n" + "=" * 50)
    print("Setup completed!")
    print("\nNext steps:")
    print("1. Edit .env file with your Reddit and LLM API credentials")
    print("2. Customize keywords and subreddits in reddit_bot.py")
    print("3. Run: python reddit_bot.py")

if __name__ == "__main__":
    main()