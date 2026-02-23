"""
模块名称: alert.py
模块描述: 告警推送功能实现
作者: Assistant
创建日期: 2026-02-18
"""

import asyncio
import logging
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, Optional

import httpx

logger = logging.getLogger(__name__)


class AlertManager:
    """
    告警推送管理器
    
    支持多种告警渠道：邮件、企业微信、钉钉、短信等
    """
    
    def __init__(self):
        """
        初始化告警管理器
        """
        self.config = self._load_config()
        logger.info("告警管理器初始化完成")
        
    def _load_config(self) -> Dict[str, Any]:
        """
        加载告警配置
        
        Returns:
            告警配置字典
        """
        from app.config import get_settings
        settings = get_settings()
        
        return {
            "email": {
                "smtp_server": settings.ALERT_EMAIL_SMTP_SERVER,
                "smtp_port": settings.ALERT_EMAIL_SMTP_PORT,
                "smtp_username": settings.ALERT_EMAIL_SMTP_USERNAME,
                "smtp_password": settings.ALERT_EMAIL_SMTP_PASSWORD,
                "sender_email": settings.ALERT_EMAIL_SENDER,
                "receiver_emails": settings.ALERT_EMAIL_RECEIVERS.split(",") if hasattr(settings, "ALERT_EMAIL_RECEIVERS") else []
            },
            "wechat": {
                "webhook_url": settings.ALERT_WECHAT_WEBHOOK_URL if hasattr(settings, "ALERT_WECHAT_WEBHOOK_URL") else None
            },
            "dingtalk": {
                "webhook_url": settings.ALERT_DINGTALK_WEBHOOK_URL if hasattr(settings, "ALERT_DINGTALK_WEBHOOK_URL") else None
            }
        }
        
    async def send_alert(
        self,
        title: str,
        message: str,
        alert_type: str = "error",
        channels: Optional[list] = None
    ) -> Dict[str, bool]:
        """
        发送告警
        
        Args:
            title: 告警标题
            message: 告警消息
            alert_type: 告警类型（error/warning/info）
            channels: 告警渠道列表（email/wechat/dingtalk）
            
        Returns:
            各渠道发送结果
        """
        if channels is None:
            channels = ["email", "wechat"]
            
        results = {}
        
        for channel in channels:
            try:
                if channel == "email":
                    results["email"] = await self._send_email(title, message, alert_type)
                elif channel == "wechat":
                    results["wechat"] = await self._send_wechat(title, message, alert_type)
                elif channel == "dingtalk":
                    results["dingtalk"] = await self._send_dingtalk(title, message, alert_type)
                else:
                    logger.warning(f"未知的告警渠道: {channel}")
                    results[channel] = False
            except Exception as e:
                logger.error(f"发送 {channel} 告警失败: {str(e)}")
                results[channel] = False
                
        return results
        
    async def _send_email(
        self,
        title: str,
        message: str,
        alert_type: str = "error"
    ) -> bool:
        """
        发送邮件告警
        
        Args:
            title: 邮件标题
            message: 邮件内容
            alert_type: 告警类型
            
        Returns:
            发送成功返回 True，失败返回 False
        """
        try:
            email_config = self.config.get("email", {})
            
            if not email_config.get("smtp_server"):
                logger.warning("邮件告警未配置，跳过发送")
                return False
                
            # 创建邮件内容
            mime_message = MIMEMultipart("alternative")
            mime_message["Subject"] = f"[{alert_type.upper()}] {title}"
            mime_message["From"] = email_config.get("sender_email")
            mime_message["To"] = ", ".join(email_config.get("receiver_emails", []))
            
            # 邮件正文
            html_content = f"""
            <html>
              <body>
                <h2>{title}</h2>
                <p>{message}</p>
                <p>告警类型: {alert_type}</p>
                <p>时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
              </body>
            </html>
            """
            
            # 添加邮件内容
            mime_message.attach(MIMEText(message, "plain"))
            mime_message.attach(MIMEText(html_content, "html"))
            
            # 发送邮件
            context = ssl.create_default_context()
            
            with smtplib.SMTP_SSL(
                email_config.get("smtp_server"),
                email_config.get("smtp_port", 465),
                context=context
            ) as server:
                server.login(
                    email_config.get("smtp_username"),
                    email_config.get("smtp_password")
                )
                server.sendmail(
                    email_config.get("sender_email"),
                    email_config.get("receiver_emails", []),
                    mime_message.as_string()
                )
                
            logger.info("邮件告警发送成功")
            return True
            
        except Exception as e:
            logger.error(f"发送邮件告警失败: {str(e)}")
            return False
            
    async def _send_wechat(
        self,
        title: str,
        message: str,
        alert_type: str = "error"
    ) -> bool:
        """
        发送企业微信告警
        
        Args:
            title: 告警标题
            message: 告警消息
            alert_type: 告警类型
            
        Returns:
            发送成功返回 True，失败返回 False
        """
        try:
            wechat_config = self.config.get("wechat", {})
            webhook_url = wechat_config.get("webhook_url")
            
            if not webhook_url:
                logger.warning("企业微信告警未配置，跳过发送")
                return False
                
            # 构建消息
            msg = {
                "msgtype": "text",
                "text": {
                    "content": f"[{alert_type.upper()}] {title}\n\n{message}"
                }
            }
            
            # 发送请求
            async with httpx.AsyncClient() as client:
                response = await client.post(webhook_url, json=msg)
                response.raise_for_status()
                
            logger.info("企业微信告警发送成功")
            return True
            
        except Exception as e:
            logger.error(f"发送企业微信告警失败: {str(e)}")
            return False
            
    async def _send_dingtalk(
        self,
        title: str,
        message: str,
        alert_type: str = "error"
    ) -> bool:
        """
        发送钉钉告警
        
        Args:
            title: 告警标题
            message: 告警消息
            alert_type: 告警类型
            
        Returns:
            发送成功返回 True，失败返回 False
        """
        try:
            dingtalk_config = self.config.get("dingtalk", {})
            webhook_url = dingtalk_config.get("webhook_url")
            
            if not webhook_url:
                logger.warning("钉钉告警未配置，跳过发送")
                return False
                
            # 构建消息
            msg = {
                "msgtype": "text",
                "text": {
                    "content": f"[{alert_type.upper()}] {title}\n\n{message}"
                }
            }
            
            # 发送请求
            async with httpx.AsyncClient() as client:
                response = await client.post(webhook_url, json=msg)
                response.raise_for_status()
                
            logger.info("钉钉告警发送成功")
            return True
            
        except Exception as e:
            logger.error(f"发送钉钉告警失败: {str(e)}")
            return False
            
    async def send_task_failure_alert(
        self,
        task_name: str,
        error_message: str,
        task_id: Optional[str] = None
    ) -> Dict[str, bool]:
        """
        发送任务失败告警
        
        Args:
            task_name: 任务名称
            error_message: 错误消息
            task_id: 任务ID
            
        Returns:
            各渠道发送结果
        """
        title = f"任务执行失败: {task_name}"
        
        message = f"任务: {task_name}\n"
        if task_id:
            message += f"任务ID: {task_id}\n"
        message += f"错误信息: {error_message}\n"
        message += f"时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return await self.send_alert(title, message, "error")
        
    async def send_system_alert(
        self,
        message: str,
        alert_type: str = "warning"
    ) -> Dict[str, bool]:
        """
        发送系统告警
        
        Args:
            message: 告警消息
            alert_type: 告警类型
            
        Returns:
            各渠道发送结果
        """
        title = f"系统告警: {alert_type.upper()}"
        return await self.send_alert(title, message, alert_type)


# 全局告警管理器实例
alert_manager = AlertManager()


def get_alert_manager() -> AlertManager:
    """
    获取全局告警管理器实例
    
    Returns:
        AlertManager: 全局告警管理器实例
    """
    return alert_manager


# 便捷函数
async def send_task_alert(task_name: str, error_message: str, task_id: Optional[str] = None):
    """
    便捷发送任务告警
    
    Args:
        task_name: 任务名称
        error_message: 错误消息
        task_id: 任务ID
    """
    await alert_manager.send_task_failure_alert(task_name, error_message, task_id)


async def send_system_alert(message: str, alert_type: str = "warning"):
    """
    便捷发送系统告警
    
    Args:
        message: 告警消息
        alert_type: 告警类型
    """
    await alert_manager.send_system_alert(message, alert_type)