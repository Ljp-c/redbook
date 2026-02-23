"""
模块名称: categories.py
模块描述: 分类管理 API 路由
作者: Assistant
创建日期: 2026-02-11
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.models import Category, Topic
from app.schemas import CategoryItem as CategoryResponse, CategoriesResponseData as CategoryListResponse

router = APIRouter()


@router.get("/", response_model=CategoryListResponse)
async def get_categories(
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取所有分类
    
    返回分类列表，按显示顺序排序
    """
    result = await db.execute(
        select(Category).order_by(Category.display_order)
    )
    categories = result.scalars().all()
    
    return CategoryListResponse(
        data=[CategoryResponse.model_validate(c) for c in categories]
    )


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: int,
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取分类详情
    
    返回指定分类的详细信息
    """
    result = await db.execute(
        select(Category).where(Category.id == category_id)
    )
    category = result.scalar_one_or_none()
    
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    return CategoryResponse.model_validate(category)


@router.get("/{category_id}/topics")
async def get_category_topics(
    category_id: int,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db_session),
):
    """
    获取分类下的话题
    
    返回指定分类的话题列表
    """
    # 检查分类是否存在
    result = await db.execute(
        select(Category).where(Category.id == category_id)
    )
    category = result.scalar_one_or_none()
    
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    # 查询话题
    from sqlalchemy import func
    
    query = select(Topic).where(Topic.category == category.name)
    
    # 获取总数
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # 分页
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    topics = result.scalars().all()
    
    total_pages = (total + page_size - 1) // page_size
    
    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in topics],
        "pagination": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }
    }
