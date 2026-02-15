#!/usr/bin/env python3
"""
Daily Web & Social Update Notifier
Tracks updates from websites and social media, sends daily email summary.
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, List, Any

from scraper import ContentScraper
from email_sender import EmailSender

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_json_file(filepath: str) -> Any:
    """Load and parse a JSON file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"File not found: {filepath}")
        return None
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {filepath}: {e}")
        return None


def save_json_file(filepath: str, data: Any) -> bool:
    """Save data to a JSON file."""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Failed to save {filepath}: {e}")
        return False


def load_subscriptions() -> List[Dict[str, Any]]:
    """Load subscription configuration."""
    data = load_json_file('subscriptions.json')
    if data and 'subscriptions' in data:
        return [s for s in data['subscriptions'] if s.get('enabled', False)]
    logger.error("No valid subscriptions found")
    return []


def load_state() -> Dict[str, Any]:
    """Load tracking state from file."""
    data = load_json_file('state.json')
    if data:
        return data
    return {"last_run": None, "sources": {}}


def save_state(state: Dict[str, Any]) -> None:
    """Save tracking state to file."""
    state['last_run'] = datetime.now().isoformat()
    save_json_file('state.json', state)


def find_new_items(current_items: List[Dict], seen_ids: List[str]) -> List[Dict]:
    """Find items that haven't been seen before."""
    seen_set = set(seen_ids)
    new_items = []
    
    for item in current_items:
        item_id = item.get('id') or item.get('url') or item.get('title')
        if item_id and item_id not in seen_set:
            new_items.append(item)
    
    # Volume control: if more than 3 updates, take top 3 most recent
    if len(new_items) > 3:
        logger.info(f"Limiting {len(new_items)} updates to top 3")
        new_items = new_items[:3]
    
    return new_items


def main():
    """Main execution function."""
    logger.info("Starting daily update check...")
    
    # Load configuration and state
    subscriptions = load_subscriptions()
    if not subscriptions:
        logger.error("No enabled subscriptions found. Exiting.")
        sys.exit(1)
    
    state = load_state()
    scraper = ContentScraper()
    
    updates = []
    total_new = 0
    
    # Check each subscription
    for sub in subscriptions:
        source_id = sub['id']
        source_name = sub['name']
        source_type = sub['type']
        
        logger.info(f"Checking {source_name} ({source_type})...")
        
        try:
            # Fetch current content based on type
            if source_type == 'rss':
                current_items = scraper.fetch_rss(sub['url'])
            elif source_type == 'x':
                current_items = scraper.fetch_x(sub.get('handle', ''))
            elif source_type == 'zhihu':
                current_items = scraper.fetch_zhihu(sub.get('handle', ''))
            else:
                logger.warning(f"Unknown source type: {source_type}")
                continue
            
            # Get previously seen items
            seen_ids = state['sources'].get(source_id, [])
            
            # Find new items
            new_items = find_new_items(current_items, seen_ids)
            
            if new_items:
                logger.info(f"Found {len(new_items)} new items from {source_name}")
                updates.append({
                    'source_name': source_name,
                    'source_type': source_type,
                    'items': new_items
                })
                total_new += len(new_items)
                
                # Update state with new item IDs
                new_ids = [item.get('id') or item.get('url') or item.get('title') 
                          for item in new_items]
                state['sources'][source_id] = seen_ids + new_ids
                # Keep only last 100 IDs to prevent state bloat
                state['sources'][source_id] = state['sources'][source_id][-100:]
            else:
                logger.info(f"No new items from {source_name}")
                
        except Exception as e:
            logger.error(f"Error processing {source_name}: {e}")
            continue
    
    # Save updated state
    save_state(state)
    logger.info(f"Total new items found: {total_new}")
    
    # Send email if there are updates
    if updates:
        logger.info("Sending email notification...")
        email_sender = EmailSender()
        success = email_sender.send_daily_summary(updates)
        if success:
            logger.info("Email sent successfully")
        else:
            logger.error("Failed to send email")
            sys.exit(1)
    else:
        logger.info("No updates to report")
    
    logger.info("Daily check completed")


if __name__ == '__main__':
    main()
