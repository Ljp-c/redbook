from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date

from src.schemas.response import ResponseMeta, BaseResponse


class TopicQueryParams(BaseModel):
    """Topic query parameters"""
    search: Optional[str] = Field(None, description="Search keyword")
    category: Optional[str] = Field(None, description="Category filter")
    time_range: str = Field("30d", description="Time range: 7d/30d/90d")
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(50, ge=1, le=100, description="Page size")


class TrendPoint(BaseModel):
    """Trend data point"""
    date: str = Field(..., description="Date (YYYY-MM-DD)")
    value: int = Field(..., description="Heat value")


class TopicItem(BaseModel):
    """Topic item"""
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
    """Topic list data"""
    topics: List[TopicItem]
    total: int


class TopicListResponse(BaseResponse[TopicListData]):
    """Topic list response"""
    pass


class CategoryItem(BaseModel):
    """Category item"""
    name: str
    topic_count: int
    total_heat: str


class CategoryListData(BaseModel):
    """Category list data"""
    categories: List[CategoryItem]


class CategoryListResponse(BaseResponse[CategoryListData]):
    """Category list response"""
    pass
