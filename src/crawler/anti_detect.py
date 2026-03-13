"""
模块名称: anti_detect.py
模块描述: 反检测工具
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import random
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class AntiDetect:
    """
    反检测工具类
    """
    
    def __init__(self):
        """
        初始化反检测工具
        """
        self.min_delay = 0.5
        self.max_delay = 2.0
        self.mouse_move_steps = 20
        self.mouse_jitter = 2.0
        
    async def bypass_webdriver(self, page):
        """
        绕过 webdriver 检测
        """
        logger.info("绕过 webdriver 检测...")
        
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
            
            Object.defineProperty(navigator, 'languages', {
                get: () => ['zh-CN', 'zh', 'en-US', 'en'],
            });
            
            window.chrome = {
                runtime: {},
            };
        """)
        
        logger.info("webdriver 检测绕过完成")
    
    async def simulate_human_behavior(self, page):
        """
        模拟人类行为
        """
        logger.info("模拟人类行为...")
        
        await self.random_delay()
        await self.random_scroll(page)
        
        logger.info("人类行为模拟完成")
    
    async def random_delay(self, min_delay: Optional[float] = None, max_delay: Optional[float] = None):
        """
        随机延迟
        """
        min_delay = min_delay or self.min_delay
        max_delay = max_delay or self.max_delay
        
        delay = random.uniform(min_delay, max_delay)
        logger.info(f"随机延迟 {delay:.2f} 秒")
        await asyncio.sleep(delay)
    
    async def random_scroll(self, page):
        """
        随机滚动
        """
        try:
            await page.evaluate('window.scrollBy(0, window.innerHeight * 0.3)')
            logger.info("随机滚动完成")
            await self.random_delay(0.3, 0.8)
        except Exception as e:
            logger.warning(f"滚动失败: {str(e)}")
    
    async def setup_stealth(self, page):
        """
        设置隐身模式
        """
        logger.info("设置隐身模式...")
        
        await self.bypass_webdriver(page)
        await self.simulate_human_behavior(page)
        
        logger.info("隐身模式设置完成")


# 全局实例
anti_detect = AntiDetect()


async def get_anti_detect() -> AntiDetect:
    """
    获取反检测工具
    """
    return anti_detect
