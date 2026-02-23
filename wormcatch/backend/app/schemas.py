"""
模块名称: schemas.py
模块描述: Pydantic 请求/响应模型定义
作者: Assistant
创建日期: 2026-02-11
"""

from datetime import date, datetime
from typing import List, Optional, Any, Dict
from uuid import uuid4

from pydantic import BaseModel, Field


# ==================== Meta 信息模型 ====================

class MetaInfo(BaseModel):
    """响应元信息"""
    server_time: str = Field(..., description="服务器时间")
    request_id: str = Field(..., description="请求ID")
    updated_at: Optional[str] = Field(None, description="更新时间（中文格式）")


# ==================== 统一响应模型 ====================

class UnifiedResponse(BaseModel):
    """统一响应格式"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="消息")
    data: Optional[Any] = Field(None, description="数据")
    meta: MetaInfo = Field(..., description="元信息")


class ErrorResponse(BaseModel):
    """错误响应模型"""
    code: int = Field(..., description="错误码")
    message: str = Field(..., description="错误消息")
    data: Optional[Any] = Field(None, description="数据")
    meta: MetaInfo = Field(..., description="元信息")


# ==================== 分页模型 ====================

class PaginationParams(BaseModel):
    """分页参数"""
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页数量")


class PaginationInfo(BaseModel):
    """分页信息"""
    total: int = Field(..., description="总数量")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")


# ==================== 认证相关模型 ====================

class RegisterRequest(BaseModel):
    """用户注册请求"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: str = Field(..., description="邮箱地址")
    password: str = Field(..., min_length=6, description="密码")


class LoginRequest(BaseModel):
    """用户登录请求"""
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class UserInfo(BaseModel):
    """用户信息"""
    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")


class LoginResponseData(BaseModel):
    """登录响应数据"""
    access_token: str = Field(..., description="访问令牌")
    token_type: str = Field("bearer", description="令牌类型")
    expires_in: int = Field(86400, description="过期时间（秒）")
    user: UserInfo = Field(..., description="用户信息")


# ==================== 话题相关模型 ====================

class TopicBase(BaseModel):
    """话题基础模型"""
    topic_name: str = Field(..., max_length=200, description="话题名称")
    topic_tag: Optional[str] = Field(None, max_length=100, description="话题标签")
    category: str = Field(..., max_length=50, description="分类")


class TopicCreate(TopicBase):
    """创建话题请求模型"""
    pass


class TopicUpdate(BaseModel):
    """更新话题请求模型"""
    topic_name: Optional[str] = Field(None, max_length=200, description="话题名称")
    topic_tag: Optional[str] = Field(None, max_length=100, description="话题标签")
    category: Optional[str] = Field(None, max_length=50, description="分类")


class TopicTrendPoint(BaseModel):
    """趋势数据点"""
    date: str = Field(..., description="日期")
    value: int = Field(..., description="热度值")


class HotTopicItem(BaseModel):
    """热门话题列表项"""
    id: int = Field(..., description="话题ID")
    rank: int = Field(..., description="排名")
    topic_name: str = Field(..., description="话题名称")
    topic_tag: str = Field(..., description="话题标签")
    category: str = Field(..., description="分类")
    heat_value: str = Field(..., description="热度值（格式化）")
    heat_value_raw: int = Field(..., description="热度值（原始数值）")
    note_count: str = Field(..., description="笔记数（格式化）")
    note_count_raw: int = Field(..., description="笔记数（原始数值）")
    growth_rate: float = Field(..., description="日增长率")
    weekly_growth_rate: float = Field(..., description="周增长率")
    trend_data: List[TopicTrendPoint] = Field([], description="趋势数据")


class HotTopicsResponseData(BaseModel):
    """热门话题响应数据"""
    topics: List[HotTopicItem] = Field(..., description="话题列表")
    total: int = Field(..., description="总数")


class TopicDetailResponse(BaseModel):
    """话题详情响应"""
    id: int = Field(..., description="话题ID")
    topic_name: str = Field(..., description="话题名称")
    topic_tag: str = Field(..., description="话题标签")
    category: str = Field(..., description="分类")
    created_at: str = Field(..., description="创建时间")
    current_heat: str = Field(..., description="当前热度（格式化）")
    current_heat_raw: int = Field(..., description="当前热度（原始数值）")
    note_count: str = Field(..., description="笔记数（格式化）")
    note_count_raw: int = Field(..., description="笔记数（原始数值）")
    daily_growth_rate: float = Field(..., description="日增长率")
    weekly_growth_rate: float = Field(..., description="周增长率")
    trend_data: List[TopicTrendPoint] = Field([], description="趋势数据")
    updated_at: str = Field(..., description="更新时间")


class CategoryItem(BaseModel):
    """分类项"""
    name: str = Field(..., description="分类名称")
    topic_count: int = Field(..., description="话题数量")
    total_heat: str = Field(..., description="总热度")


class CategoriesResponseData(BaseModel):
    """分类列表响应数据"""
    categories: List[CategoryItem] = Field(..., description="分类列表")


# ==================== 话题趋势模型 ====================

class TopicTrendBase(BaseModel):
    """话题趋势基础模型"""
    record_date: date = Field(..., description="记录日期")
    heat_value: int = Field(..., ge=0, description="热度值")
    note_count: int = Field(..., ge=0, description="笔记数量")


class TopicTrendCreate(TopicTrendBase):
    """创建趋势请求模型"""
    topic_id: int = Field(..., description="话题ID")


class TopicTrendResponse(TopicTrendBase):
    """话题趋势响应模型"""
    id: int = Field(..., description="趋势ID")
    topic_id: int = Field(..., description="话题ID")
    crawl_time: datetime = Field(..., description="爬取时间")
    
    class Config:
        from_attributes = True


# ==================== 爬虫相关模型 ====================

class CrawlRequest(BaseModel):
    """爬取请求模型"""
    category: Optional[str] = Field(None, description="分类名称（为空则爬取所有）")


class CrawlStartResponseData(BaseModel):
    """爬取启动响应数据"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    start_time: str = Field(..., description="开始时间")
    estimated_duration: str = Field(..., description="预计耗时")


class CrawlStatusResponseData(BaseModel):
    """爬取状态响应数据"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态: pending/running/success/failed")
    start_time: str = Field(..., description="开始时间")
    end_time: Optional[str] = Field(None, description="结束时间")
    topics_count: Optional[int] = Field(None, description="话题数量")
    error_message: Optional[str] = Field(None, description="错误信息")


# ==================== 导出相关模型 ====================

class ExportRequest(BaseModel):
    """导出请求"""
    topic_ids: Optional[List[int]] = Field(None, description="指定话题ID列表")
    time_range: str = Field("30d", description="时间范围: 7d/30d/90d")


# ==================== 搜索相关模型 ====================

class TopicSearchRequest(BaseModel):
    """话题搜索请求"""
    keyword: str = Field(..., min_length=1, max_length=100, description="搜索关键词")
    category: Optional[str] = Field(None, description="分类筛选")
    time_range: str = Field("30d", description="时间范围: 7d/30d/90d")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(50, ge=1, le=100, description="每页数量")


# ==================== 统计相关模型 ====================

class TopicStats(BaseModel):
    """话题统计"""
    total_topics: int = Field(..., description="话题总数")
    total_categories: int = Field(..., description="分类总数")
    today_new_topics: int = Field(..., description="今日新增话题")
    hot_topics_count: int = Field(..., description="热门话题数")


class TrendStats(BaseModel):
    """趋势统计"""
    avg_heat_value: float = Field(..., description="平均热度")
    max_heat_value: int = Field(..., description="最高热度")
    total_notes: int = Field(..., description="总笔记数")


class StatsResponseData(BaseModel):
    """统计响应数据"""
    stats: TopicStats = Field(..., description="统计数据")
