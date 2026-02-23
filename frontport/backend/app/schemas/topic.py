from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date

from app.schemas.response import ResponseMeta, BaseResponse


class TopicQueryParams(BaseModel):
    """话题查询参数"""
    search: Optional[str] = Field(None, description="搜索关键词")
    category: Optional[str] = Field(None, description="分类筛选")
    time_range: str = Field("30d", description="时间范围: 7d/30d/90d")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(50, ge=1, le=100, description="每页数量")


class TrendPoint(BaseModel):
    """趋势数据点"""
    date: str = Field(..., description="日期 YYYY-MM-DD")
    value: int = Field(..., description="热度值")


class TopicItem(BaseModel):
    """话题项"""
    id: int
    rank: int
    topic_name: str
    topic_tag: Optional[str]
    category: str
    heat_value: str
    heat_value_raw: int
    note_count: str
    note_count_raw: int
    growth_rate: float
    weekly_growth_rate: float
    trend_data: List[TrendPoint]


class TopicListData(BaseModel):
    """话题列表数据"""
    topics: List[TopicItem]
    total: int


class TopicListResponse(BaseResponse[TopicListData]):
    """话题列表响应"""
    pass


class CategoryItem(BaseModel):
    """分类项"""
    name: str
    topic_count: int
    total_heat: str


class CategoryListData(BaseModel):
    """分类列表数据"""
    categories: List[CategoryItem]


class CategoryListResponse(BaseResponse[CategoryListData]):
    """分类列表响应"""
    pass
