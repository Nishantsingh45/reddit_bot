#!/usr/bin/env python3
"""
Reddit Bot for r/india and r/AskReddit
Scans for keywords and replies with LLM-generated responses
"""

import praw
import sqlite3
import time
import re
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json
import os
from dataclasses import dataclass
import random
from llm_integration import LLMManager
from config import get_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reddit_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class BotConfig:
    """Configuration for the Reddit bot"""
    subreddits: List[str]
    keywords: List[str]
    scan_interval_hours: int
    min_reply_delay_minutes: int
    max_reply_delay_minutes: int
    max_replies_per_hour: int
    
class RedditBot:
    def __init__(self, config: BotConfig):
        self.config = config
        self.reddit = None
        self.db_path = "bot_interactions.db"
        self.last_reply_time = {}
        self.hourly_reply_count = 0
        self.hour_start = datetime.now().hour
        self.llm_manager = LLMManager()
        
        self._init_database()
        self._init_reddit()
    
    def _init_database(self):
        """Initialize SQLite database for logging interactions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT UNIQUE,
                subreddit TEXT,
                post_title TEXT,
                post_content TEXT,
                keyword_matched TEXT,
                bot_response TEXT,
                timestamp DATETIME,
                response_success BOOLEAN
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS processed_posts (
                post_id TEXT PRIMARY KEY,
                processed_at DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")   
 
    def _init_reddit(self):
        """Initialize Reddit API connection"""
        try:
            # Load environment variables
            from dotenv import load_dotenv
            load_dotenv()
            
            # Check required credentials
            required_creds = {
                'REDDIT_CLIENT_ID': os.getenv('REDDIT_CLIENT_ID'),
                'REDDIT_CLIENT_SECRET': os.getenv('REDDIT_CLIENT_SECRET'),
                'REDDIT_USERNAME': os.getenv('REDDIT_USERNAME'),
                'REDDIT_PASSWORD': os.getenv('REDDIT_PASSWORD')
            }
            
            missing_creds = [key for key, value in required_creds.items() if not value]
            if missing_creds:
                raise ValueError(f"Missing Reddit credentials: {', '.join(missing_creds)}")
            
            # Initialize Reddit client
            self.reddit = praw.Reddit(
                client_id=required_creds['REDDIT_CLIENT_ID'],
                client_secret=required_creds['REDDIT_CLIENT_SECRET'],
                user_agent=os.getenv('REDDIT_USER_AGENT', f'RedditBot/1.0 by /u/{required_creds["REDDIT_USERNAME"]}'),
                username=required_creds['REDDIT_USERNAME'],
                password=required_creds['REDDIT_PASSWORD']
            )
            
            # Test authentication
            try:
                user = self.reddit.user.me()
                logger.info(f"Reddit API initialized successfully as: {user.name}")
            except Exception as auth_error:
                logger.error(f"Reddit authentication failed: {auth_error}")
                logger.error("Please check reddit_setup_guide.md for troubleshooting steps")
                raise
                
        except Exception as e:
            logger.error(f"Failed to initialize Reddit API: {e}")
            logger.error("Common solutions:")
            logger.error("1. Check your .env file has correct Reddit credentials")
            logger.error("2. Ensure your Reddit app type is 'script'")
            logger.error("3. Disable 2FA on your Reddit account")
            logger.error("4. See reddit_setup_guide.md for detailed setup instructions")
            raise
    
    def _check_keyword_match(self, text: str) -> Optional[str]:
        """Check if any keywords match in the text"""
        text_lower = text.lower()
        for keyword in self.config.keywords:
            if re.search(r'\b' + re.escape(keyword.lower()) + r'\b', text_lower):
                return keyword
        return None
    
    def _is_post_processed(self, post_id: str) -> bool:
        """Check if post has already been processed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM processed_posts WHERE post_id = ?", (post_id,))
        result = cursor.fetchone()
        conn.close()
        return result is not None
    
    def _mark_post_processed(self, post_id: str):
        """Mark post as processed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO processed_posts (post_id, processed_at) VALUES (?, ?)",
            (post_id, datetime.now())
        )
        conn.commit()
        conn.close()
    
    def _can_reply_now(self) -> bool:
        """Check if bot can reply based on rate limiting"""
        current_hour = datetime.now().hour
        
        # Reset hourly counter if new hour
        if current_hour != self.hour_start:
            self.hourly_reply_count = 0
            self.hour_start = current_hour
        
        return self.hourly_reply_count < self.config.max_replies_per_hour
    
    def _generate_llm_response(self, post_title: str, post_content: str, keyword: str) -> str:
        """Generate response using LLM integration"""
        return self.llm_manager.generate_response(post_title, post_content, keyword)  
  
    def _log_interaction(self, post_id: str, subreddit: str, post_title: str, 
                        post_content: str, keyword: str, response: str, success: bool):
        """Log interaction to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO interactions 
            (post_id, subreddit, post_title, post_content, keyword_matched, 
             bot_response, timestamp, response_success)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (post_id, subreddit, post_title, post_content[:1000], 
              keyword, response, datetime.now(), success))
        
        conn.commit()
        conn.close()
    
    def _reply_to_post(self, submission, keyword: str) -> bool:
        """Reply to a Reddit post"""
        try:
            # Generate response
            response = self._generate_llm_response(
                submission.title, 
                submission.selftext, 
                keyword
            )
            
            # Add random delay to appear more human
            delay = random.randint(
                self.config.min_reply_delay_minutes * 60,
                self.config.max_reply_delay_minutes * 60
            )
            logger.info(f"Waiting {delay//60} minutes before replying...")
            #time.sleep(delay)
            
            # Post reply
            submission.reply(response)
            
            # Log successful interaction
            self._log_interaction(
                submission.id, submission.subreddit.display_name,
                submission.title, submission.selftext,
                keyword, response, True
            )
            
            self.hourly_reply_count += 1
            logger.info(f"Successfully replied to post {submission.id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to reply to post {submission.id}: {e}")
            
            # Log failed interaction
            self._log_interaction(
                submission.id, submission.subreddit.display_name,
                submission.title, submission.selftext,
                keyword, f"Failed: {str(e)}", False
            )
            return False
    
    def scan_subreddit(self, subreddit_name: str, limit: int = 25):
        """Scan a subreddit for new posts matching keywords"""
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            logger.info(f"Scanning r/{subreddit_name} for new posts...")
            
            # Get new posts
            for submission in subreddit.new(limit=limit):
                # Skip if already processed
                if self._is_post_processed(submission.id):
                    continue
                
                # Check if we can still reply this hour
                if not self._can_reply_now():
                    logger.info("Hourly reply limit reached, skipping...")
                    break
                
                # Check for keyword matches in title and content
                full_text = f"{submission.title} {submission.selftext}"
                matched_keyword = self._check_keyword_match(full_text)
                
                if matched_keyword:
                    logger.info(f"Found keyword '{matched_keyword}' in post: {submission.title[:50]}...")
                    
                    # Reply to post
                    if self._reply_to_post(submission, matched_keyword):
                        # Mark as processed regardless of reply success
                        self._mark_post_processed(submission.id)
                    
                    # Add delay between processing posts
                    time.sleep(30)  # 30 second delay between posts
                else:
                    # Mark as processed even if no keyword match
                    self._mark_post_processed(submission.id)
                    
        except Exception as e:
            logger.exception(f"Error scanning r/{subreddit_name}: {e}")
            logger.error(f"Error scanning r/{subreddit_name}: {e}")
    
    def run_scan_cycle(self):
        """Run a complete scan cycle for all configured subreddits"""
        logger.info("Starting scan cycle...")
        
        for subreddit_name in self.config.subreddits:
            if self._can_reply_now():
                self.scan_subreddit(subreddit_name)
            else:
                logger.info("Hourly limit reached, skipping remaining subreddits")
                break
        
        logger.info("Scan cycle completed")
    
    def run_forever(self):
        """Run the bot continuously"""
        logger.info("Starting Reddit bot...")
        
        while True:
            try:
                self.run_scan_cycle()
                
                # Wait for next scan
                sleep_time = self.config.scan_interval_hours * 3600
                logger.info(f"Sleeping for {self.config.scan_interval_hours} hours...")
                time.sleep(sleep_time)
                
            except KeyboardInterrupt:
                logger.info("Bot stopped by user")
                break
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                logger.info("Waiting 10 minutes before retry...")
                time.sleep(600)  # Wait 10 minutes before retry

def main():
    """Main function to run the bot"""
    import sys
    
    # Get configuration name from command line argument
    config_name = 'default'
    if len(sys.argv) > 1:
        config_name = sys.argv[1]
    
    # Load configuration
    config = get_config(config_name)
    
    print(f"Starting Reddit Bot with '{config_name}' configuration")
    print(f"Monitoring subreddits: {', '.join(config.subreddits)}")
    print(f"Looking for {len(config.keywords)} keywords")
    print(f"Max replies: {config.max_replies_per_hour}/hour")
    print("-" * 50)
    
    # Create and run bot
    bot = RedditBot(config)
    bot.run_forever()

if __name__ == "__main__":
    main()