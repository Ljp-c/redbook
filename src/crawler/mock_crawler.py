"""
: mock_crawler.py
:  - 
? Assistant
: 2026-02-18
"""

import asyncio
import logging
import random
from datetime import datetime, date
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class MockCrawler:
    """
    ?- 
    
    Firecrawl API?    """
    
    # 
    MOCK_TOPICS = [
        {"topic_name": "CA", "topic_tag": "#CA?, "category": ""},
        {"topic_name": "2026", "topic_tag": "#", "category": ""},
        {"topic_name": "?, "topic_tag": "#?, "category": ""},
        {"topic_name": "", "topic_tag": "#?, "category": ""},
        {"topic_name": "?, "topic_tag": "#?, "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "AI", "topic_tag": "#AI", "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "?, "topic_tag": "#?, "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "?, "topic_tag": "#", "category": ""},
        {"topic_name": "", "topic_tag": "#?, "category": ""},
        {"topic_name": "", "topic_tag": "#", "category": ""},
        {"topic_name": "?, "topic_tag": "#?, "category": ""},
    ]
    
    def __init__(self):
        """?""
        logger.info("MockCrawler initialized")
    
    async def crawl_hot_topics(self) -> List[Dict[str, Any]]:
        """
        
        
        Returns:
            
        """
        logger.info("?)
        
        await asyncio.sleep(2)
        
        topics = []
        for idx, topic in enumerate(self.MOCK_TOPICS):
            heat_value = random.randint(10000, 5000000)
            note_count = random.randint(100, 100000)
            
            topics.append({
                "topic_name": topic["topic_name"],
                "topic_tag": topic["topic_tag"],
                "category": topic["category"],
                "heat_value": heat_value,
                "note_count": note_count,
            })
        
        logger.info(f" {len(topics)} ?)
        return topics
    
    async def crawl_category_topics(self, category: str) -> List[Dict[str, Any]]:
        """
        ?        
        Args:
            category: 
            
        Returns:
            
        """
        logger.info(f"? {category}")
        
        await asyncio.sleep(1.5)
        
        filtered_topics = [t for t in self.MOCK_TOPICS if t["category"] == category]
        
        topics = []
        for idx, topic in enumerate(filtered_topics):
            heat_value = random.randint(10000, 3000000)
            note_count = random.randint(100, 50000)
            
            topics.append({
                "topic_name": topic["topic_name"],
                "topic_tag": topic["topic_tag"],
                "category": topic["category"],
                "heat_value": heat_value,
                "note_count": note_count,
            })
        
        logger.info(f" {category} ?{len(topics)} ?)
        return topics
    
    async def crawl_all_categories(self) -> List[Dict[str, Any]]:
        """
        
        
        Returns:
            
        """
        logger.info("")
        
        all_topics = []
        
        for topic in self.MOCK_TOPICS:
            heat_value = random.randint(10000, 5000000)
            note_count = random.randint(100, 100000)
            
            all_topics.append({
                "topic_name": topic["topic_name"],
                "topic_tag": topic["topic_tag"],
                "category": topic["category"],
                "heat_value": heat_value,
                "note_count": note_count,
            })
        
        logger.info(f"?{len(all_topics)} ?)
        return all_topics
