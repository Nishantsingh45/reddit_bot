# Reddit Bot with AI Responses

An intelligent Reddit bot that monitors subreddits for keywords and replies with AI-generated responses.

## 🚀 Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup credentials**:
   ```bash
   cp .env.example .env
   # Edit .env with your Reddit and LLM API keys
   ```

3. **Test setup**:
   ```bash
   python test_bot.py
   ```

4. **Run the bot**:
   ```bash
   python reddit_bot.py
   ```

## 🔧 Configuration

### Reddit API Setup
1. Go to https://www.reddit.com/prefs/apps
2. Create "script" type app
3. Add credentials to `.env`
4. **Important**: Disable 2FA on your Reddit account

### LLM Providers (choose one or more)
- **OpenAI**: GPT-4o model
- **Anthropic**: Claude-3-Haiku
- **Google**: Gemini-2.5-Pro  
- **DeepSeek**: DeepSeek-Chat

## ⚙️ How It Works

### Current Behavior:
1. **Scans** r/india and r/AskReddit every hour
2. **Searches** for keywords like "python", "programming", "AI", etc.
3. **Generates** contextual responses using AI
4. **Replies** to matching posts (max 3 per hour)
5. **Logs** all interactions to SQLite database

### Anti-Spam Features:
- Rate limiting (3 replies/hour)
- Random delays (5-15 minutes)
- Duplicate post tracking
- Natural AI responses

### File Structure:
```
reddit_bot.py       # Main bot logic
llm_integration.py  # AI provider management  
config.py          # Bot configuration
test_bot.py        # Testing suite
diagnose_reddit_auth.py  # Auth troubleshooting
bot_interactions.db     # SQLite logs (auto-created)
reddit_bot.log         # Activity logs
```

## 🛠️ Troubleshooting

**401 Authentication Error?**
```bash
python diagnose_reddit_auth.py
```

**Test individual components:**
```bash
python test_bot.py
```

## 📊 Monitoring

- **Logs**: Check `reddit_bot.log` for activity
- **Database**: View `bot_interactions.db` for interaction history
- **Rate limits**: Bot automatically respects Reddit API limits

## 🔒 Safety

- Conservative reply limits to avoid spam
- Contextual AI responses only
- Comprehensive logging for transparency
- Respects Reddit's Terms of Service