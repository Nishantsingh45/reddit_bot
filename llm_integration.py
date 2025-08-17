"""
LLM Integration module for Reddit Bot
Supports multiple LLM providers: OpenAI, Anthropic, Google, DeepSeek
"""

import os
import logging
from typing import Optional
import openai
from openai import OpenAI
import anthropic
import google.generativeai as genai
import requests
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class LLMProvider:
    """Base class for LLM providers"""
    
    def generate_response(self, prompt: str) -> str:
        raise NotImplementedError

class OpenAIProvider(LLMProvider):
    def __init__(self):
        try:
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            self.client = None
            self.initialized = False
    
    def generate_response(self, prompt: str) -> str:
        if not self.initialized:
            return None
            
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return None


class AnthropicProvider(LLMProvider):
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
    
    def generate_response(self, prompt: str) -> str:
        try:
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=150,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text.strip()
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return None

class GoogleProvider(LLMProvider):
    def __init__(self):
        genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))
        self.model = genai.GenerativeModel('gemini-2.5-pro')
    
    def generate_response(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Google API error: {e}")
            return None

class DeepSeekProvider(LLMProvider):
    def __init__(self):
        self.api_key = os.getenv('DEEPSEEK_API_KEY')
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
    
    def generate_response(self, prompt: str) -> str:
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 150,
                "temperature": 0.7
            }
            response = requests.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        except Exception as e:
            logger.error(f"DeepSeek API error: {e}")
            return None

class LLMManager:
    """Manages multiple LLM providers with fallback"""
    
    def __init__(self):
        self.providers = []
        
        # Initialize available providers with error handling
        if os.getenv('OPENAI_API_KEY'):
            try:
                provider = OpenAIProvider()
                if provider.initialized:
                    self.providers.append(provider)
                    logger.info("OpenAI provider initialized successfully")
                else:
                    logger.warning("OpenAI provider failed to initialize")
            except Exception as e:
                logger.error(f"Failed to create OpenAI provider: {e}")
        
        if os.getenv('ANTHROPIC_API_KEY'):
            try:
                self.providers.append(AnthropicProvider())
                logger.info("Anthropic provider initialized successfully")
            except Exception as e:
                logger.error(f"Failed to create Anthropic provider: {e}")
        
        if os.getenv('GOOGLE_API_KEY'):
            try:
                self.providers.append(GoogleProvider())
                logger.info("Google provider initialized successfully")
            except Exception as e:
                logger.error(f"Failed to create Google provider: {e}")
        
        if os.getenv('DEEPSEEK_API_KEY'):
            try:
                self.providers.append(DeepSeekProvider())
                logger.info("DeepSeek provider initialized successfully")
            except Exception as e:
                logger.error(f"Failed to create DeepSeek provider: {e}")
        
        if not self.providers:
            logger.warning("No LLM providers configured! Bot will use fallback responses.")
    
    def generate_response(self, post_title: str, post_content: str, keyword: str) -> str:
        """Generate response using available LLM providers with fallback"""
        
        prompt = f"""You are a helpful Reddit user responding to a post. Be natural, conversational, and helpful.

Post Title: {post_title}
Post Content: {post_content[:500]}...
Keyword that triggered response: {keyword}

Provide a helpful, relevant response that adds value to the discussion.
Keep it concise (2-3 sentences) and avoid being promotional or spammy.
Write in a casual, friendly tone like a real Reddit user would."""

        # Try each provider until one succeeds
        for provider in self.providers:
            try:
                response = provider.generate_response(prompt)
                if response:
                    return response
            except Exception as e:
                logger.error(f"Provider {type(provider).__name__} failed: {e}")
                continue
        
        # Fallback response if all providers fail
        return f"That's an interesting point about {keyword}. Thanks for sharing!"