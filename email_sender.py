#!/usr/bin/env python3
"""
Email Sender Module
Handles sending HTML email summaries.
"""

import os
import logging
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailSender:
    """Send email notifications with update summaries."""
    
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com') or 'smtp.gmail.com'
        self.smtp_port = int(os.getenv('SMTP_PORT', '587') or '587')
        self.email_user = os.getenv('EMAIL_USER') or ''
        self.email_password = os.getenv('EMAIL_PASSWORD') or ''
        self.email_to = os.getenv('EMAIL_TO') or ''
    
    def send_daily_summary(self, updates: List[Dict[str, Any]]) -> bool:
        """Send daily summary email with all updates."""
        if not all([self.email_user, self.email_password, self.email_to]):
            logger.error("Email credentials not configured")
            return False
        
        try:
            # Create email
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Daily Update Summary - {datetime.now().strftime('%Y-%m-%d')}"
            msg['From'] = self.email_user
            msg['To'] = self.email_to
            
            # Generate HTML content
            html_content = self._generate_html(updates)
            
            # Attach HTML
            msg.attach(MIMEText(html_content, 'html', 'utf-8'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                server.send_message(msg)
            
            logger.info("Email sent successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False
    
    def _generate_html(self, updates: List[Dict[str, Any]]) -> str:
        """Generate HTML email content."""
        date_str = datetime.now().strftime('%B %d, %Y')
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Daily Update Summary</title>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #f5f5f5;
                }}
                .container {{
                    background-color: #ffffff;
                    border-radius: 8px;
                    padding: 30px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 30px;
                    padding-bottom: 20px;
                    border-bottom: 2px solid #eee;
                }}
                .header h1 {{
                    color: #2c3e50;
                    margin: 0 0 10px 0;
                    font-size: 24px;
                }}
                .header .date {{
                    color: #7f8c8d;
                    font-size: 14px;
                }}
                .source-section {{
                    margin-bottom: 30px;
                }}
                .source-header {{
                    background-color: #3498db;
                    color: white;
                    padding: 12px 15px;
                    border-radius: 6px 6px 0 0;
                    font-weight: bold;
                    font-size: 16px;
                }}
                .source-type {{
                    font-size: 12px;
                    opacity: 0.8;
                    margin-left: 10px;
                    text-transform: uppercase;
                }}
                .items-container {{
                    background-color: #f8f9fa;
                    border: 1px solid #e9ecef;
                    border-top: none;
                    border-radius: 0 0 6px 6px;
                    padding: 15px;
                }}
                .item {{
                    background-color: white;
                    padding: 15px;
                    margin-bottom: 10px;
                    border-radius: 4px;
                    border-left: 3px solid #3498db;
                }}
                .item:last-child {{
                    margin-bottom: 0;
                }}
                .item-title {{
                    font-size: 15px;
                    font-weight: 600;
                    margin-bottom: 8px;
                }}
                .item-title a {{
                    color: #2c3e50;
                    text-decoration: none;
                }}
                .item-title a:hover {{
                    color: #3498db;
                    text-decoration: underline;
                }}
                .item-summary {{
                    font-size: 13px;
                    color: #555;
                    line-height: 1.5;
                    margin-bottom: 8px;
                }}
                .item-date {{
                    font-size: 11px;
                    color: #999;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #eee;
                    color: #999;
                    font-size: 12px;
                }}
                .no-updates {{
                    text-align: center;
                    color: #999;
                    padding: 40px;
                    font-style: italic;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📬 Daily Update Summary</h1>
                    <div class="date">{date_str}</div>
                </div>
        """
        
        for update in updates:
            source_name = update['source_name']
            source_type = update['source_type']
            items = update['items']
            
            type_label = {
                'rss': 'Blog/RSS',
                'x': 'X (Twitter)',
                'zhihu': 'Zhihu'
            }.get(source_type, source_type.upper())
            
            html += f"""
                <div class="source-section">
                    <div class="source-header">
                        {source_name}
                        <span class="source-type">{type_label}</span>
                    </div>
                    <div class="items-container">
            """
            
            for item in items:
                title = item.get('title', 'No Title')
                url = item.get('url', '#')
                summary = item.get('summary', '')
                published = item.get('published', '')
                
                # Format date nicely
                date_display = ''
                if published:
                    try:
                        dt = datetime.fromisoformat(published.replace('Z', '+00:00'))
                        date_display = dt.strftime('%b %d, %Y at %H:%M')
                    except:
                        date_display = str(published)[:20]
                
                html += f"""
                        <div class="item">
                            <div class="item-title">
                                <a href="{url}" target="_blank">{title}</a>
                            </div>
                            {f'<div class="item-summary">{summary}</div>' if summary else ''}
                            {f'<div class="item-date">{date_display}</div>' if date_display else ''}
                        </div>
                """
            
            html += """
                    </div>
                </div>
            """
        
        html += f"""
                <div class="footer">
                    <p>Sent automatically by Daily Update Notifier</p>
                    <p>{datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
