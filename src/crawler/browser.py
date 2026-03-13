"""
模块名称: browser.py
模块描述: Playwright 浏览器管理
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Optional, Dict, Any, AsyncGenerator
from contextlib import asynccontextmanager

from src.config import get_settings

logger = logging.getLogger(__name__)


class BrowserManager:
    """
    Playwright 浏览器管理器
    """
    
    def __init__(self):
        """
        初始化浏览器管理器
        """
        self.settings = get_settings()
        self.playwright = None
        self.browser = None
        self.contexts: Dict[str, Any] = {}
        self._lock = asyncio.Lock()
        
    async def initialize(self):
        """
        初始化浏览器
        """
        async with self._lock:
            if self.browser is None:
                logger.info("初始化 Playwright...")
                from playwright.async_api import async_playwright
                self.playwright = await async_playwright().start()
                
                browser_args = [
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                ]
                
                self.browser = await self.playwright.chromium.launch(
                    headless=True,
                    args=browser_args,
                    timeout=30000,
                )
                
                logger.info("Playwright 初始化完成")
    
    async def create_context(self, context_id: Optional[str] = None):
        """
        创建浏览器上下文
        """
        if self.browser is None:
            await self.initialize()
            
        async with self._lock:
            if context_id and context_id in self.contexts:
                return self.contexts[context_id]
            
            context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                locale="zh-CN",
                timezone_id="Asia/Shanghai",
            )
            
            if context_id:
                self.contexts[context_id] = context
            
            logger.info("创建浏览器上下文")
            return context
    
    @asynccontextmanager
    async def get_page(self, context_id: Optional[str] = None):
        """
        获取页面对象
        """
        context = await self.create_context(context_id)
        page = await context.new_page()
        
        try:
            yield page
        finally:
            await page.close()
            logger.info("页面已关闭")
    
    async def close_context(self, context_id: str):
        """
        关闭指定上下文
        """
        async with self._lock:
            if context_id in self.contexts:
                await self.contexts[context_id].close()
                del self.contexts[context_id]
                logger.info(f"上下文 {context_id} 已关闭")
    
    async def close_all_contexts(self):
        """
        关闭所有上下文
        """
        async with self._lock:
            for context_id, context in list(self.contexts.items()):
                await context.close()
                del self.contexts[context_id]
                logger.info(f"上下文 {context_id} 已关闭")
    
    async def shutdown(self):
        """
        关闭浏览器
        """
        async with self._lock:
            await self.close_all_contexts()
            
            if self.browser:
                await self.browser.close()
                self.browser = None
                logger.info("浏览器已关闭")
            
            if self.playwright:
                await self.playwright.stop()
                self.playwright = None
                logger.info("Playwright 已停止")
    
    async def __aenter__(self):
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc, tb):
        await self.shutdown()


# 全局实例
browser_manager = BrowserManager()


async def get_browser_manager() -> BrowserManager:
    """
    获取浏览器管理器
    """
    return browser_manager
