"""
模块名称: models.py
模块描述: 数据模型定义，使用 Pydantic V2 定义数据模型
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，使用 Pydantic V2
"""

import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import (
    BaseModel, ConfigDict, Field, field_validator, model_validator
)


class BaseModelWithValidation(BaseModel):
    """
    基础模型类，包含通用验证逻辑
    """
    model_config = ConfigDict(
        json_encoders={
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        },
        populate_by_name=True,
        use_enum_values=True,
    )

    @field_validator('*', mode='before')
    @classmethod
    def empty_str_to_none(cls, v):
        """将空字符串转换为 None"""
        if v == '':
            return None
        return v


class XiaohongshuNote(BaseModelWithValidation):
    """
    小红书笔记模型

    职责:
        - 定义小红书笔记的数据结构
        - 包含模型验证逻辑
        - 提供序列化/反序列化方法

    Attributes:
        id: 自增ID
        note_id: 小红书笔记ID
        title: 笔记标题
        content: 笔记正文
        author_name: 作者昵称
        author_id: 作者ID
        cover_image: 封面图片URL
        image_list: 图片列表
        video_url: 视频URL
        like_count: 点赞数
        collect_count: 收藏数
        comment_count: 评论数
        share_count: 分享数
        tags: 标签列表
        publish_time: 发布时间
        note_url: 笔记链接
        source_page: 来源页面
        raw_data: 原始数据
        created_at: 创建时间
        updated_at: 更新时间
        is_deleted: 是否删除
    """

    # 数据库ID
    id: Optional[int] = Field(None, description="自增ID")

    # 核心字段
    note_id: str = Field(
        ..., 
        description="小红书笔记ID",
        min_length=1,
        max_length=64
    )
    title: Optional[str] = Field(
        None, 
        description="笔记标题",
        max_length=500
    )
    content: Optional[str] = Field(
        None, 
        description="笔记正文"
    )

    # 作者信息
    author_name: Optional[str] = Field(
        None, 
        description="作者昵称",
        max_length=255
    )
    author_id: Optional[str] = Field(
        None, 
        description="作者ID",
        max_length=64
    )

    # 媒体内容
    cover_image: Optional[str] = Field(
        None, 
        description="封面图片URL"
    )
    image_list: List[str] = Field(
        default_factory=list, 
        description="图片列表"
    )
    video_url: Optional[str] = Field(
        None, 
        description="视频URL"
    )

    # 互动数据
    like_count: int = Field(
        default=0, 
        ge=0, 
        description="点赞数"
    )
    collect_count: int = Field(
        default=0, 
        ge=0, 
        description="收藏数"
    )
    comment_count: int = Field(
        default=0, 
        ge=0, 
        description="评论数"
    )
    share_count: int = Field(
        default=0, 
        ge=0, 
        description="分享数"
    )

    # 其他信息
    tags: List[str] = Field(
        default_factory=list, 
        description="标签列表"
    )
    publish_time: Optional[datetime] = Field(
        None, 
        description="发布时间"
    )
    note_url: Optional[str] = Field(
        None, 
        description="笔记链接"
    )
    source_page: Optional[str] = Field(
        None, 
        description="来源页面",
        max_length=255
    )
    raw_data: Optional[Dict[str, Any]] = Field(
        default_factory=dict, 
        description="原始数据"
    )

    # 时间戳
    created_at: datetime = Field(
        default_factory=datetime.now, 
        description="创建时间"
    )
    updated_at: datetime = Field(
        default_factory=datetime.now, 
        description="更新时间"
    )

    # 软删除
    is_deleted: bool = Field(
        default=False, 
        description="是否删除"
    )

    @model_validator(mode='before')
    @classmethod
    def set_updated_at(cls, values):
        """更新时间验证器"""
        values['updated_at'] = datetime.now()
        return values

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典

        Returns:
            字典形式的数据
        """
        return self.model_dump()

    def to_json(self) -> str:
        """
        转换为 JSON 字符串

        Returns:
            JSON 字符串
        """
        return self.model_dump_json()

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'XiaohongshuNote':
        """
        从字典创建实例

        Args:
            data: 字典数据

        Returns:
            XiaohongshuNote 实例
        """
        return cls(**data)

    @classmethod
    def from_json(cls, json_str: str) -> 'XiaohongshuNote':
        """
        从 JSON 字符串创建实例

        Args:
            json_str: JSON 字符串

        Returns:
            XiaohongshuNote 实例
        """
        return cls.model_validate_json(json_str)

    def validate_data(self) -> bool:
        """
        验证数据完整性

        Returns:
            数据是否有效
        """
        try:
            self.model_validate(self.model_dump())
            return True
        except Exception:
            return False


class CrawlTask(BaseModelWithValidation):
    """
    爬取任务模型

    职责:
        - 定义爬取任务的数据结构
        - 包含模型验证逻辑
        - 提供序列化/反序列化方法

    Attributes:
        id: 自增ID
        task_id: 任务ID
        target_url: 目标URL
        task_type: 任务类型
        status: 任务状态
        priority: 优先级
        retry_count: 重试次数
        max_retries: 最大重试次数
        result_count: 结果数量
        error_message: 错误信息
        started_at: 开始时间
        completed_at: 完成时间
        created_at: 创建时间
    """

    # 数据库ID
    id: Optional[int] = Field(None, description="自增ID")

    # 核心字段
    task_id: UUID = Field(
        default_factory=uuid4, 
        description="任务ID"
    )
    target_url: str = Field(
        ..., 
        description="目标URL",
        max_length=2048
    )
    task_type: str = Field(
        ..., 
        description="任务类型",
        max_length=50
    )

    # 任务状态
    status: str = Field(
        default="pending", 
        description="任务状态",
        max_length=20
    )
    priority: int = Field(
        default=0, 
        description="优先级"
    )

    # 重试信息
    retry_count: int = Field(
        default=0, 
        ge=0, 
        description="重试次数"
    )
    max_retries: int = Field(
        default=3, 
        ge=0, 
        description="最大重试次数"
    )

    # 结果信息
    result_count: int = Field(
        default=0, 
        ge=0, 
        description="结果数量"
    )
    error_message: Optional[str] = Field(
        None, 
        description="错误信息"
    )

    # 时间戳
    started_at: Optional[datetime] = Field(
        None, 
        description="开始时间"
    )
    completed_at: Optional[datetime] = Field(
        None, 
        description="完成时间"
    )
    created_at: datetime = Field(
        default_factory=datetime.now, 
        description="创建时间"
    )

    @model_validator(mode='before')
    @classmethod
    def validate_task_type(cls, values):
        """验证任务类型"""
        valid_types = ['scrape', 'crawl', 'map', 'batch']
        if 'task_type' in values and values['task_type'] not in valid_types:
            raise ValueError(f"Invalid task type: {values['task_type']}")
        return values

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典

        Returns:
            字典形式的数据
        """
        return self.model_dump()

    def to_json(self) -> str:
        """
        转换为 JSON 字符串

        Returns:
            JSON 字符串
        """
        return self.model_dump_json()

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CrawlTask':
        """
        从字典创建实例

        Args:
            data: 字典数据

        Returns:
            CrawlTask 实例
        """
        if 'task_id' in data and isinstance(data['task_id'], str):
            data['task_id'] = UUID(data['task_id'])
        return cls(**data)

    @classmethod
    def from_json(cls, json_str: str) -> 'CrawlTask':
        """
        从 JSON 字符串创建实例

        Args:
            json_str: JSON 字符串

        Returns:
            CrawlTask 实例
        """
        return cls.model_validate_json(json_str)


class CrawlLog(BaseModelWithValidation):
    """
    爬取日志模型

    职责:
        - 定义爬取日志的数据结构
        - 包含模型验证逻辑
        - 提供序列化/反序列化方法

    Attributes:
        id: 自增ID
        task_id: 任务ID
        log_level: 日志级别
        message: 日志消息
        extra_data: 额外数据
        created_at: 创建时间
    """

    # 数据库ID
    id: Optional[int] = Field(None, description="自增ID")

    # 核心字段
    task_id: UUID = Field(
        ..., 
        description="任务ID"
    )
    log_level: str = Field(
        ..., 
        description="日志级别",
        max_length=20
    )
    message: str = Field(
        ..., 
        description="日志消息"
    )

    # 额外信息
    extra_data: Optional[Dict[str, Any]] = Field(
        default_factory=dict, 
        description="额外数据"
    )

    # 时间戳
    created_at: datetime = Field(
        default_factory=datetime.now, 
        description="创建时间"
    )

    @model_validator(mode='before')
    @classmethod
    def validate_log_level(cls, values):
        """验证日志级别"""
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if 'log_level' in values and values['log_level'] not in valid_levels:
            raise ValueError(f"Invalid log level: {values['log_level']}")
        return values

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典

        Returns:
            字典形式的数据
        """
        return self.model_dump()

    def to_json(self) -> str:
        """
        转换为 JSON 字符串

        Returns:
            JSON 字符串
        """
        return self.model_dump_json()

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CrawlLog':
        """
        从字典创建实例

        Args:
            data: 字典数据

        Returns:
            CrawlLog 实例
        """
        if 'task_id' in data and isinstance(data['task_id'], str):
            data['task_id'] = UUID(data['task_id'])
        return cls(**data)

    @classmethod
    def from_json(cls, json_str: str) -> 'CrawlLog':
        """
        从 JSON 字符串创建实例

        Args:
            json_str: JSON 字符串

        Returns:
            CrawlLog 实例
        """
        return cls.model_validate_json(json_str)


# 导出模型
__all__ = [
    'XiaohongshuNote',
    'CrawlTask',
    'CrawlLog',
]
