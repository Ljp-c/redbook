"""
模块名称: data_service.py
模块描述: 数据处理服务，负责数据清洗、转换和分析
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本
"""

import re
from collections import Counter
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from xiaohongshu_crawler.database.repository import NoteRepository
from xiaohongshu_crawler.utils.logger import get_logger

logger = get_logger(__name__)


class DataService:
    """
    数据处理服务类

    职责:
        - 数据清洗和标准化
        - 数据转换和格式化
        - 数据分析和统计
        - 生成数据报告

    使用示例:
        >>> service = DataService()
        >>> cleaned_data = service.clean_notes(raw_notes)
        >>> report = service.generate_daily_report()

    Attributes:
        note_repo: 笔记仓储实例
    """

    def __init__(self):
        """初始化数据服务"""
        self.note_repo = NoteRepository()
        logger.info("DataService initialized")

    def clean_notes(self, notes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        清洗笔记数据

        Args:
            notes: 原始笔记数据列表

        Returns:
            清洗后的笔记数据列表

        业务逻辑:
            1. 去除重复数据
            2. 清洗文本内容
            3. 标准化字段格式
            4. 过滤无效数据
        """
        cleaned = []
        seen_ids = set()

        for note in notes:
            # 去重
            note_id = note.get("note_id")
            if not note_id or note_id in seen_ids:
                continue
            seen_ids.add(note_id)

            # 清洗数据
            cleaned_note = self._clean_single_note(note)
            if cleaned_note:
                cleaned.append(cleaned_note)

        logger.info(f"Cleaned {len(notes)} notes to {len(cleaned)} unique notes")
        return cleaned

    def _clean_single_note(self, note: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        清洗单个笔记数据

        Args:
            note: 原始笔记数据

        Returns:
            清洗后的笔记数据或None
        """
        cleaned = note.copy()

        # 清洗标题
        if "title" in cleaned:
            cleaned["title"] = self._clean_text(cleaned["title"])

        # 清洗内容
        if "content" in cleaned:
            cleaned["content"] = self._clean_text(cleaned["content"])

        # 清洗作者名
        if "author_name" in cleaned:
            cleaned["author_name"] = self._clean_text(cleaned["author_name"])

        # 确保数值字段为整数
        for field in ["likes", "collects", "comments"]:
            if field in cleaned:
                try:
                    cleaned[field] = int(cleaned[field]) if cleaned[field] else 0
                except (ValueError, TypeError):
                    cleaned[field] = 0

        # 过滤无效数据
        if not cleaned.get("note_id"):
            return None

        return cleaned

    def _clean_text(self, text: Any) -> str:
        """
        清洗文本内容

        Args:
            text: 原始文本

        Returns:
            清洗后的文本
        """
        if not text:
            return ""

        text = str(text)

        # 移除多余空白
        text = re.sub(r"\s+", " ", text)
        # 移除特殊控制字符
        text = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f]", "", text)
        # 移除零宽字符
        text = re.sub(r"[\u200b-\u200f\ufeff]", "", text)
        # 标准化HTML实体
        text = (
            text.replace("&nbsp;", " ")
            .replace("&quot;", '"')
            .replace("&amp;", "&")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
        )

        return text.strip()

    def analyze_trends(self, days: int = 7) -> Dict[str, Any]:
        """
        分析内容趋势

        Args:
            days: 分析最近几天的数据

        Returns:
            趋势分析结果
        """
        # 获取最近的数据
        recent_notes = self.note_repo.get_recent_notes(limit=1000)

        if not recent_notes:
            return {"message": "No data available for analysis"}

        # 统计热门标签
        all_tags = []
        for note in recent_notes:
            tags = note.tags or []
            all_tags.extend(tags)

        tag_counts = Counter(all_tags)
        top_tags = tag_counts.most_common(20)

        # 统计热门作者
        author_counts = Counter([note.author_name for note in recent_notes if note.author_name])
        top_authors = author_counts.most_common(10)

        # 计算平均互动数据
        avg_likes = sum(note.likes for note in recent_notes) / len(recent_notes)
        avg_collects = sum(note.collects for note in recent_notes) / len(recent_notes)
        avg_comments = sum(note.comments for note in recent_notes) / len(recent_notes)

        # 高互动内容
        high_engagement = sorted(
            recent_notes,
            key=lambda x: x.engagement_score,
            reverse=True,
        )[:10]

        return {
            "analysis_period_days": days,
            "total_notes_analyzed": len(recent_notes),
            "top_tags": [{"tag": tag, "count": count} for tag, count in top_tags],
            "top_authors": [{"author": author, "count": count} for author, count in top_authors],
            "average_engagement": {
                "likes": round(avg_likes, 2),
                "collects": round(avg_collects, 2),
                "comments": round(avg_comments, 2),
            },
            "high_engagement_notes": [
                {
                    "note_id": note.note_id,
                    "title": note.title,
                    "author": note.author_name,
                    "engagement_score": note.engagement_score,
                }
                for note in high_engagement
            ],
        }

    def generate_daily_report(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        生成每日数据报告

        Args:
            date: 报告日期，默认为今天

        Returns:
            日报数据
        """
        if date is None:
            date = datetime.now()

        # 获取所有笔记统计
        stats = self.note_repo.get_statistics()

        # 获取最近笔记
        recent_notes = self.note_repo.get_recent_notes(limit=50)

        # 获取热门笔记
        top_notes = self.note_repo.get_top_engaged(limit=10)

        return {
            "report_date": date.strftime("%Y-%m-%d"),
            "generated_at": datetime.now().isoformat(),
            "summary": stats,
            "recent_notes": [note.to_dict() for note in recent_notes],
            "top_engaged_notes": [note.to_dict() for note in top_notes],
        }

    def export_data(
        self,
        format_type: str = "json",
        limit: int = 1000,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        导出数据

        Args:
            format_type: 导出格式 (json, csv)
            limit: 导出数量限制
            filters: 过滤条件

        Returns:
            导出结果
        """
        # 获取数据
        notes = self.note_repo.get_all(limit=limit)

        # 应用过滤
        if filters:
            notes = self._apply_filters(notes, filters)

        # 转换为字典
        data = [note.to_dict() for note in notes]

        return {
            "format": format_type,
            "total_records": len(data),
            "data": data,
        }

    def _apply_filters(
        self, notes: List[Any], filters: Dict[str, Any]
    ) -> List[Any]:
        """
        应用过滤条件

        Args:
            notes: 笔记列表
            filters: 过滤条件

        Returns:
            过滤后的列表
        """
        result = notes

        # 按作者过滤
        if "author" in filters:
            result = [n for n in result if filters["author"] in (n.author_name or "")]

        # 按最小点赞数过滤
        if "min_likes" in filters:
            result = [n for n in result if n.likes >= filters["min_likes"]]

        # 按标签过滤
        if "tag" in filters:
            result = [
                n
                for n in result
                if any(filters["tag"] in t for t in (n.tags or []))
            ]

        return result

    def compare_periods(
        self,
        period1_start: datetime,
        period1_end: datetime,
        period2_start: datetime,
        period2_end: datetime,
    ) -> Dict[str, Any]:
        """
        比较两个时间段的数据

        Args:
            period1_start: 第一个时间段开始
            period1_end: 第一个时间段结束
            period2_start: 第二个时间段开始
            period2_end: 第二个时间段结束

        Returns:
            比较结果
        """
        # 这里简化处理，实际应该按时间范围查询
        all_notes = self.note_repo.get_all(limit=10000)

        period1_notes = [
            n
            for n in all_notes
            if period1_start <= n.crawled_at <= period1_end
        ]
        period2_notes = [
            n
            for n in all_notes
            if period2_start <= n.crawled_at <= period2_end
        ]

        def calc_metrics(notes):
            if not notes:
                return {"count": 0, "avg_likes": 0, "avg_engagement": 0}
            return {
                "count": len(notes),
                "avg_likes": sum(n.likes for n in notes) / len(notes),
                "avg_engagement": sum(n.engagement_score for n in notes) / len(notes),
            }

        metrics1 = calc_metrics(period1_notes)
        metrics2 = calc_metrics(period2_notes)

        return {
            "period1": {
                "start": period1_start.isoformat(),
                "end": period1_end.isoformat(),
                **metrics1,
            },
            "period2": {
                "start": period2_start.isoformat(),
                "end": period2_end.isoformat(),
                **metrics2,
            },
            "comparison": {
                "count_change": metrics2["count"] - metrics1["count"],
                "count_change_pct": (
                    (metrics2["count"] - metrics1["count"]) / metrics1["count"] * 100
                    if metrics1["count"] > 0
                    else 0
                ),
            },
        }

    def search_notes(
        self, query: str, limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        搜索笔记

        Args:
            query: 搜索关键词
            limit: 返回数量限制

        Returns:
            搜索结果
        """
        notes = self.note_repo.search_by_keyword(query, limit=limit)
        return [note.to_dict() for note in notes]
