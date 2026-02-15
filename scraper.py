#!/usr/bin/env python3
"""
Content Scraper Module
Handles fetching content from RSS feeds and social media.
"""

import logging
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
from urllib.parse import urljoin, urlparse

import requests
import feedparser
from bs4 import BeautifulSoup
from dateutil import parser as date_parser

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContentScraper:
    """Scraper for various content sources."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def fetch_rss(self, url: str) -> List[Dict[str, Any]]:
        """Fetch and parse RSS/Atom feed."""
        logger.info(f"Fetching RSS feed: {url}")
        
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            items = []
            
            for entry in feed.entries:
                item = {
                    'id': entry.get('id', entry.get('link', '')),
                    'title': entry.get('title', 'No Title'),
                    'url': entry.get('link', ''),
                    'summary': self._clean_html(entry.get('summary', '')),
                    'published': self._parse_date(entry.get('published', entry.get('updated', '')))
                }
                items.append(item)
            
            logger.info(f"Found {len(items)} items in RSS feed")
            return items
            
        except Exception as e:
            logger.error(f"Error fetching RSS feed {url}: {e}")
            return []
    
    def fetch_x(self, handle: str) -> List[Dict[str, Any]]:
        """Fetch posts from X (Twitter) - uses alternative methods since API is restricted."""
        logger.info(f"Fetching X posts for: @{handle}")
        
        if not handle:
            return []
        
        try:
            # Method 1: Try to fetch from nitter instance (public X mirror)
            nitter_instances = [
                'https://nitter.net',
                'https://nitter.it',
            ]
            
            for instance in nitter_instances:
                try:
                    url = f"{instance}/{handle}"
                    response = self.session.get(url, timeout=15)
                    
                    if response.status_code == 200:
                        items = self._parse_nitter(response.text, handle)
                        if items:
                            logger.info(f"Found {len(items)} posts from X via {instance}")
                            return items
                            
                except Exception as e:
                    logger.warning(f"Failed to fetch from {instance}: {e}")
                    continue
            
            # If all methods fail, return empty list
            logger.warning(f"Could not fetch X posts for @{handle}")
            return []
            
        except Exception as e:
            logger.error(f"Error fetching X posts: {e}")
            return []
    
    def _parse_nitter(self, html: str, handle: str) -> List[Dict[str, Any]]:
        """Parse HTML from Nitter to extract tweets."""
        items = []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            tweets = soup.find_all('div', class_='timeline-item')
            
            for tweet in tweets[:5]:  # Get last 5 tweets
                try:
                    content_div = tweet.find('div', class_='tweet-content')
                    if not content_div:
                        continue
                    
                    text_elem = content_div.find('div', class_='tweet-content')
                    text = text_elem.get_text(strip=True) if text_elem else ''
                    
                    link_elem = tweet.find('a', class_='tweet-link')
                    url = link_elem['href'] if link_elem else f"https://x.com/{handle}"
                    
                    date_elem = tweet.find('span', class_='tweet-date')
                    date_str = ''
                    if date_elem and date_elem.find('a'):
                        date_str = date_elem.find('a').get('title', '')
                    
                    items.append({
                        'id': url,
                        'title': text[:100] + '...' if len(text) > 100 else text,
                        'url': url,
                        'summary': text,
                        'published': self._parse_date(date_str)
                    })
                    
                except Exception as e:
                    logger.warning(f"Error parsing tweet: {e}")
                    continue
            
            return items
            
        except Exception as e:
            logger.error(f"Error parsing Nitter HTML: {e}")
            return []
    
    def fetch_zhihu(self, handle: str) -> List[Dict[str, Any]]:
        """Fetch posts from Zhihu user profile."""
        logger.info(f"Fetching Zhihu posts for: {handle}")
        
        if not handle:
            return []
        
        try:
            # Zhihu API endpoint for user activities
            url = f"https://www.zhihu.com/api/v4/members/{handle}/activities"
            
            params = {
                'limit': 10,
                'offset': 0
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Referer': f'https://www.zhihu.com/people/{handle}',
            }
            
            response = self.session.get(url, params=params, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                items = []
                
                for activity in data.get('data', []):
                    try:
                        target = activity.get('target', {})
                        
                        # Handle different activity types
                        if 'question' in target:
                            # Answer to question
                            title = target.get('question', {}).get('title', 'No Title')
                            content = target.get('content', '')
                            url = target.get('question', {}).get('url', '')
                        elif 'title' in target:
                            # Article
                            title = target.get('title', 'No Title')
                            content = target.get('content', '')
                            url = target.get('url', '')
                        else:
                            continue
                        
                        items.append({
                            'id': str(target.get('id', '')),
                            'title': title,
                            'url': url,
                            'summary': self._clean_html(content)[:200] + '...' if len(content) > 200 else self._clean_html(content),
                            'published': self._parse_date(activity.get('created_time', ''))
                        })
                        
                    except Exception as e:
                        logger.warning(f"Error parsing Zhihu activity: {e}")
                        continue
                
                logger.info(f"Found {len(items)} activities from Zhihu")
                return items
            
            else:
                logger.warning(f"Zhihu API returned status {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error fetching Zhihu posts: {e}")
            return []
    
    def _clean_html(self, html: str) -> str:
        """Remove HTML tags and clean text."""
        if not html:
            return ''
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        text = soup.get_text(separator=' ', strip=True)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text[:500]  # Limit length
    
    def _parse_date(self, date_str: str) -> Optional[str]:
        """Parse date string to ISO format."""
        if not date_str:
            return None
        
        try:
            # Handle timestamps (numeric)
            if date_str.isdigit():
                dt = datetime.fromtimestamp(int(date_str))
                return dt.isoformat()
            
            # Try various date formats
            dt = date_parser.parse(date_str)
            return dt.isoformat()
            
        except Exception as e:
            logger.warning(f"Could not parse date '{date_str}': {e}")
            return None
