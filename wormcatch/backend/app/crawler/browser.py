"""
模块名称: browser.py
模块描述: Playwright 浏览器实例管理模块
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
from typing import Optional, Dict, Any, AsyncGenerator
from contextlib import asynccontextmanager

from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from app.config import get_settings

logger = logging.getLogger(__name__)


class BrowserManager:
    """
    Playwright 浏览器实例管理类
    
    负责浏览器实例的创建、管理和销毁，提供上下文隔离和复用功能
    """
    
    def __init__(self):
        """
        初始化浏览器管理器
        """
        self.settings = get_settings()
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.contexts: Dict[str, BrowserContext] = {}
        self._lock = asyncio.Lock()
        
    async def initialize(self):
        """
        初始化浏览器实例
        """
        async with self._lock:
            if self.browser is None:
                logger.info("初始化 Playwright 浏览器...")
                self.playwright = await async_playwright().start()
                
                # 配置浏览器启动参数
                browser_args = [
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--no-zygote",
                    "--single-process",
                ]
                
                # 启动浏览器
                self.browser = await self.playwright.chromium.launch(
                    headless=self.settings.PLAYWRIGHT_HEADLESS,
                    args=browser_args,
                    timeout=self.settings.PLAYWRIGHT_TIMEOUT * 1000,
                )
                
                logger.info("Playwright 浏览器初始化成功")
    
    async def create_context(self, context_id: Optional[str] = None) -> BrowserContext:
        """
        创建浏览器上下文
        
        Args:
            context_id: 上下文ID，用于标识和复用上下文
            
        Returns:
            BrowserContext: 创建的浏览器上下文
        """
        if self.browser is None:
            await self.initialize()
            
        async with self._lock:
            if context_id and context_id in self.contexts:
                return self.contexts[context_id]
            
            # 配置上下文参数
            context_options = {
                "user_agent": self.settings.PLAYWRIGHT_USER_AGENT,
                "viewport": {
                    "width": 1920,
                    "height": 1080,
                },
                "locale": "zh-CN",
                "timezone_id": "Asia/Shanghai",
            }
            
            # 创建新上下文
            context = await self.browser.new_context(**context_options)
            
            if context_id:
                self.contexts[context_id] = context
            
            logger.info(f"创建浏览器上下文成功{' (ID: {context_id})' if context_id else ''}")
            return context
    
    @asynccontextmanager
    async def get_page(self, context_id: Optional[str] = None) -> AsyncGenerator[Page, None]:
        """
        获取页面实例（上下文管理器）
        
        Args:
            context_id: 上下文ID，用于复用上下文
            
        Returns:
            AsyncGenerator[Page, None]: 页面实例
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
        关闭指定的浏览器上下文
        
        Args:
            context_id: 要关闭的上下文ID
        """
        async with self._lock:
            if context_id in self.contexts:
                await self.contexts[context_id].close()
                del self.contexts[context_id]
                logger.info(f"浏览器上下文 {context_id} 已关闭")
    
    async def close_all_contexts(self):
        """
        关闭所有浏览器上下文
        """
        async with self._lock:
            for context_id, context in list(self.contexts.items()):
                await context.close()
                del self.contexts[context_id]
                logger.info(f"浏览器上下文 {context_id} 已关闭")
    
    async def shutdown(self):
        """
        关闭浏览器实例
        """
        async with self._lock:
            await self.close_all_contexts()
            
            if self.browser:
                await self.browser.close()
                self.browser = None
                logger.info("浏览器实例已关闭")
            
            if self.playwright:
                await self.playwright.stop()
                self.playwright = None
                logger.info("Playwright 已停止")
    
    async def __aenter__(self):
        """
        异步上下文管理器进入方法
        """
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc, tb):
        """
        异步上下文管理器退出方法
        """
        await self.shutdown()


# 全局浏览器管理器实例
browser_manager = BrowserManager()


async def get_browser_manager() -> BrowserManager:
    """
    获取全局浏览器管理器实例
    
    Returns:
        BrowserManager: 全局浏览器管理器实例
    """
    return browser_manager