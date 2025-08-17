#!/usr/bin/env python3
"""
Configuration file for Reddit Bot
Customize your bot settings here
"""

from dataclasses import dataclass
from typing import List

@dataclass
class BotConfig:
    """Configuration for the Reddit bot"""
    # Subreddits to monitor
    subreddits: List[str]
    
    # Keywords to look for in posts
    keywords: List[str]
    
    # Scanning frequency (hours)
    scan_interval_hours: int
    
    # Delay between replies (minutes)
    min_reply_delay_minutes: int
    max_reply_delay_minutes: int
    
    # Rate limiting
    max_replies_per_hour: int
    max_replies_per_day: int

# Default configuration
DEFAULT_CONFIG = BotConfig(
    # Subreddits to monitor
    subreddits=[
        'india',
        'AskReddit'
    ],
    
    # Keywords that trigger responses
    keywords=[
        'python',
        'programming',
        'technology',
        'AI',
        'machine learning',
        'software',
        'coding',
        'development',
        'tech',
        'computer science'
    ],
    
    # Scan every hour
    scan_interval_hours=1,
    
    # Random delay between 5-15 minutes before replying
    min_reply_delay_minutes=5,
    max_reply_delay_minutes=15,
    
    # Conservative rate limits to avoid spam
    max_replies_per_hour=3,
    max_replies_per_day=20
)

# Alternative configurations for different use cases

# Conservative config - very limited replies
CONSERVATIVE_CONFIG = BotConfig(
    subreddits=['india'],
    keywords=['python', 'programming'],
    scan_interval_hours=2,
    min_reply_delay_minutes=10,
    max_reply_delay_minutes=30,
    max_replies_per_hour=1,
    max_replies_per_day=5
)

# Active config - more frequent replies
ACTIVE_CONFIG = BotConfig(
    subreddits=['india', 'AskReddit', 'learnpython', 'programming'],
    keywords=[
        'python', 'programming', 'technology', 'AI', 'machine learning',
        'software', 'coding', 'development', 'tech', 'computer science',
        'web development', 'data science', 'javascript', 'react'
    ],
    scan_interval_hours=1,
    min_reply_delay_minutes=3,
    max_reply_delay_minutes=10,
    max_replies_per_hour=5,
    max_replies_per_day=30
)

def get_config(config_name: str = 'default') -> BotConfig:
    """Get configuration by name"""
    configs = {
        'default': DEFAULT_CONFIG,
        'conservative': CONSERVATIVE_CONFIG,
        'active': ACTIVE_CONFIG
    }
    
    return configs.get(config_name.lower(), DEFAULT_CONFIG)

if __name__ == "__main__":
    # Print available configurations
    print("Available Bot Configurations:")
    print("=" * 40)
    
    configs = {
        'default': DEFAULT_CONFIG,
        'conservative': CONSERVATIVE_CONFIG,
        'active': ACTIVE_CONFIG
    }
    
    for name, config in configs.items():
        print(f"\n{name.upper()} CONFIG:")
        print(f"  Subreddits: {', '.join(config.subreddits)}")
        print(f"  Keywords: {len(config.keywords)} keywords")
        print(f"  Scan interval: {config.scan_interval_hours} hours")
        print(f"  Reply delay: {config.min_reply_delay_minutes}-{config.max_reply_delay_minutes} minutes")
        print(f"  Max replies: {config.max_replies_per_hour}/hour, {config.max_replies_per_day}/day")