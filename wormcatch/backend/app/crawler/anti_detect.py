"""
模块名称: anti_detect.py
模块描述: 反检测策略模块，绕过自动化工具检测
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import random
import time
import logging
from typing import Optional, Dict, Any, Callable, Awaitable
from playwright.async_api import Page, BrowserContext

logger = logging.getLogger(__name__)


class AntiDetect:
    """
    反检测策略类
    
    提供绕过自动化工具检测的各种策略
    """
    
    def __init__(self):
        """
        初始化反检测策略
        """
        self.min_delay = 0.5
        self.max_delay = 2.0
        self.mouse_move_steps = 20
        self.mouse_jitter = 2.0
        
    async def bypass_webdriver(self, page: Page):
        """
        绕过 navigator.webdriver 检测
        
        Args:
            page: Playwright 页面实例
        """
        logger.info("执行绕过 webdriver 检测...")
        
        # 注入 JavaScript 绕过检测
        await page.add_init_script("""
            // 覆盖 navigator.webdriver
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            
            // 覆盖其他检测属性
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
            
            Object.defineProperty(navigator, 'languages', {
                get: () => ['zh-CN', 'zh', 'en-US', 'en'],
            });
            
            // 清除 headless 模式特征
            Object.defineProperty(navigator, 'userAgent', {
                get: () => navigator.userAgent.replace('HeadlessChrome', 'Chrome'),
            });
            
            // 模拟真实浏览器指纹
            window.chrome = {
                runtime: {},
            };
            
            // 覆盖 WebGL 指纹
            const getParameter = WebGLRenderingContext.getParameter;
            WebGLRenderingContext.prototype.getParameter = function(parameter) {
                if (parameter === 37445) { // WebGL vendor
                    return 'Intel Inc.';
                }
                if (parameter === 37446) { // WebGL renderer
                    return 'Intel Iris OpenGL Engine';
                }
                return getParameter.call(this, parameter);
            };
        """)
        
        logger.info("绕过 webdriver 检测完成")
    
    async def simulate_human_behavior(self, page: Page):
        """
        模拟人类行为模式
        
        Args:
            page: Playwright 页面实例
        """
        logger.info("模拟人类行为模式...")
        
        # 随机延迟
        await self.random_delay()
        
        # 随机滚动
        await self.random_scroll(page)
        
        # 随机鼠标移动
        await self.random_mouse_move(page)
        
        logger.info("人类行为模拟完成")
    
    async def random_delay(self, min_delay: Optional[float] = None, max_delay: Optional[float] = None):
        """
        随机延迟
        
        Args:
            min_delay: 最小延迟时间（秒）
            max_delay: 最大延迟时间（秒）
        """
        min_delay = min_delay or self.min_delay
        max_delay = max_delay or self.max_delay
        
        delay = random.uniform(min_delay, max_delay)
        logger.info(f"随机延迟 {delay:.2f} 秒")
        await asyncio.sleep(delay)
    
    async def random_scroll(self, page: Page):
        """
        随机滚动页面
        
        Args:
            page: Playwright 页面实例
        """
        scroll_options = [
            lambda: page.evaluate('window.scrollBy(0, window.innerHeight * 0.2)'),
            lambda: page.evaluate('window.scrollBy(0, window.innerHeight * 0.5)'),
            lambda: page.evaluate('window.scrollTo(0, 0)'),
            lambda: page.evaluate('window.scrollTo(0, document.body.scrollHeight)'),
        ]
        
        scroll_action = random.choice(scroll_options)
        await scroll_action()
        logger.info("随机滚动页面")
        await self.random_delay(0.3, 0.8)
    
    async def random_mouse_move(self, page: Page):
        """
        随机鼠标移动
        
        Args:
            page: Playwright 页面实例
        """
        # 获取当前页面尺寸
        viewport = await page.viewport_size()
        if not viewport:
            return
        
        width, height = viewport
        
        # 随机生成目标位置
        target_x = random.randint(100, width - 100)
        target_y = random.randint(100, height - 100)
        
        # 获取当前鼠标位置
        current_pos = await page.evaluate('({x: window.mouseX || 0, y: window.mouseY || 0})')
        current_x = current_pos.get('x', 0)
        current_y = current_pos.get('y', 0)
        
        # 平滑移动鼠标
        await self.smooth_mouse_move(page, current_x, current_y, target_x, target_y)
        logger.info(f"鼠标移动到 ({target_x}, {target_y})")
    
    async def smooth_mouse_move(self, page: Page, start_x: int, start_y: int, end_x: int, end_y: int):
        """
        平滑移动鼠标
        
        Args:
            page: Playwright 页面实例
            start_x: 起始 X 坐标
            start_y: 起始 Y 坐标
            end_x: 目标 X 坐标
            end_y: 目标 Y 坐标
        """
        steps = self.mouse_move_steps
        
        for i in range(steps + 1):
            progress = i / steps
            
            # 缓动函数（S型曲线）
            t = progress ** 2 * (3 - 2 * progress)
            
            # 计算当前位置
            current_x = start_x + (end_x - start_x) * t
            current_y = start_y + (end_y - start_y) * t
            
            # 添加随机抖动
            jitter_x = random.uniform(-self.mouse_jitter, self.mouse_jitter)
            jitter_y = random.uniform(-self.mouse_jitter, self.mouse_jitter)
            
            # 移动鼠标
            await page.mouse.move(current_x + jitter_x, current_y + jitter_y)
            
            # 短暂等待
            await asyncio.sleep(0.01)
    
    async def human_click(self, page: Page, x: int, y: int):
        """
        人类式点击
        
        Args:
            page: Playwright 页面实例
            x: 目标 X 坐标
            y: 目标 Y 坐标
        """
        # 随机延迟
        await self.random_delay(0.1, 0.3)
        
        # 移动鼠标到目标位置
        await self.smooth_mouse_move(page, await page.evaluate('window.mouseX || 0'), 
                                    await page.evaluate('window.mouseY || 0'), x, y)
        
        # 随机延迟
        await self.random_delay(0.05, 0.15)
        
        # 点击
        await page.mouse.click(x, y)
        logger.info(f"人类式点击 ({x}, {y})")
        
        # 点击后延迟
        await self.random_delay(0.1, 0.5)
    
    async def bypass_csp(self, page: Page):
        """
        绕过内容安全策略（CSP）
        
        Args:
            page: Playwright 页面实例
        """
        logger.info("绕过内容安全策略...")
        
        # 注入 JavaScript 绕过 CSP
        await page.add_init_script("""
            // 覆盖 fetch 方法
            const originalFetch = window.fetch;
            window.fetch = async (url, options) => {
                // 移除 CSP 相关头
                if (options && options.headers) {
                    delete options.headers['Content-Security-Policy'];
                }
                return originalFetch(url, options);
            };
        """)
        
        logger.info("绕过内容安全策略完成")
    
    async def setup_stealth(self, page: Page):
        """
        完整的反检测设置
        
        Args:
            page: Playwright 页面实例
        """
        logger.info("执行完整反检测设置...")
        
        # 执行所有反检测策略
        await self.bypass_webdriver(page)
        await self.bypass_csp(page)
        await self.simulate_human_behavior(page)
        
        logger.info("完整反检测设置完成")


# 全局反检测实例
anti_detect = AntiDetect()


async def get_anti_detect() -> AntiDetect:
    """
    获取全局反检测实例
    
    Returns:
        AntiDetect: 全局反检测实例
    """
    return anti_detect