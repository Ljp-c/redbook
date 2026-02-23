"""
模块名称: parser.py
模块描述: 爬取内容解析器，提取小红书笔记结构化数据
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，支持小红书笔记数据提取
"""

import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

from bs4 import BeautifulSoup
from markdown import markdown

from xiaohongshu_crawler.utils.exceptions import ParserError
from xiaohongshu_crawler.utils.logger import get_logger
from xiaohongshu_crawler.utils.validators import validate_url

logger = get_logger(__name__)


class ContentParser:
    """
    内容解析器类

    职责:
        - 解析 Firecrawl 返回的 Markdown 内容
        - 解析 Firecrawl 返回的 HTML 内容
        - 提取小红书笔记结构化数据
        - 数据清洗和标准化处理

    使用示例:
        >>> parser = ContentParser()
        >>> note_data = parser.parse_xiaohongshu_note(html_content, url)

    Attributes:
        None
    """

    def __init__(self):
        """
        初始化解析器
        """
        logger.info("ContentParser initialized")

    def parse_firecrawl_result(
        self, result: Dict[str, Any], url: str
    ) -> Dict[str, Any]:
        """
        解析 Firecrawl 返回的结果

        Args:
            result: Firecrawl API 返回的结果
            url: 原始URL

        Returns:
            解析后的笔记数据

        Raises:
            ParserError: 解析失败时抛出
        """
        try:
            # 从结果中提取内容
            data = result.get("data", {})

            # 优先使用 markdown 内容
            markdown_content = data.get("markdown", "")
            html_content = data.get("html", "")

            if markdown_content:
                return self.parse_markdown_content(markdown_content, url)
            elif html_content:
                return self.parse_html_content(html_content, url)
            else:
                raise ParserError("No content found in Firecrawl result")

        except Exception as e:
            raise ParserError(f"Failed to parse Firecrawl result: {e}")

    def parse_markdown_content(
        self, markdown_content: str, url: str
    ) -> Dict[str, Any]:
        """
        解析 Markdown 内容

        Args:
            markdown_content: Markdown 格式的内容
            url: 原始URL

        Returns:
            解析后的笔记数据

        Raises:
            ParserError: 解析失败时抛出
        """
        try:
            # 提取基本信息
            note_id = self._extract_note_id(url)

            # 解析标题
            title_match = re.search(r"^#\s+(.+)$", markdown_content, re.MULTILINE)
            title = title_match.group(1).strip() if title_match else ""

            # 提取正文
            content = re.sub(r"^#\s+.+$", "", markdown_content, flags=re.MULTILINE)
            content = content.strip()

            # 提取图片
            image_pattern = r"!\[([^\]]*)\]\(([^)]+)\)"
            images = [match.group(2) for match in re.finditer(image_pattern, markdown_content)]

            # 提取链接
            link_pattern = r"\[([^\]]+)\]\(([^)]+)\)"
            links = [match.group(2) for match in re.finditer(link_pattern, markdown_content)]

            # 提取标签
            tag_pattern = r"#([^\s#]+)"
            tags = [match.group(1) for match in re.finditer(tag_pattern, markdown_content)]

            # 构建笔记数据
            note_data = {
                "note_id": note_id,
                "title": self._clean_text(title),
                "content": self._clean_text(content),
                "author_name": "",
                "author_id": "",
                "cover_image": images[0] if images else "",
                "image_list": images,
                "video_url": "",
                "like_count": 0,
                "collect_count": 0,
                "comment_count": 0,
                "share_count": 0,
                "tags": tags,
                "publish_time": None,
                "note_url": url,
                "source_page": url,
                "raw_data": {
                    "markdown": markdown_content,
                    "url": url
                }
            }

            logger.debug(f"Parsed Markdown content for note {note_id}")
            return note_data

        except Exception as e:
            raise ParserError(f"Failed to parse Markdown content: {e}")

    def parse_html_content(
        self, html_content: str, url: str
    ) -> Dict[str, Any]:
        """
        解析 HTML 内容

        Args:
            html_content: HTML 格式的内容
            url: 原始URL

        Returns:
            解析后的笔记数据

        Raises:
            ParserError: 解析失败时抛出
        """
        try:
            soup = BeautifulSoup(html_content, "html.parser")

            # 提取笔记ID
            note_id = self._extract_note_id(url)

            # 提取标题
            title = self._extract_title(soup)

            # 提取正文
            content = self._extract_content(soup)

            # 提取作者信息
            author_info = self._extract_author_info(soup)

            # 提取媒体内容
            media_info = self._extract_media_content(soup)

            # 提取互动数据
            engagement_info = self._extract_engagement_data(soup)

            # 提取标签
            tags = self._extract_tags(soup)

            # 提取发布时间
            publish_time = self._extract_publish_time(soup)

            # 构建完整数据
            note_data = {
                "note_id": note_id,
                "title": self._clean_text(title),
                "content": self._clean_text(content),
                "author_name": self._clean_text(author_info.get("name", "")),
                "author_id": author_info.get("id", ""),
                "cover_image": media_info.get("cover_image", ""),
                "image_list": media_info.get("images", []),
                "video_url": media_info.get("video", ""),
                "like_count": engagement_info.get("likes", 0),
                "collect_count": engagement_info.get("collects", 0),
                "comment_count": engagement_info.get("comments", 0),
                "share_count": engagement_info.get("shares", 0),
                "tags": tags,
                "publish_time": publish_time,
                "note_url": url,
                "source_page": url,
                "raw_data": {
                    "html": html_content[:10000],  # 限制大小
                    "url": url
                }
            }

            logger.debug(f"Parsed HTML content for note {note_id}")
            return note_data

        except Exception as e:
            raise ParserError(f"Failed to parse HTML content: {e}")

    def parse_xiaohongshu_explore_page(
        self, html_content: str, url: str
    ) -> List[Dict[str, Any]]:
        """
        解析小红书探索页面，提取多个笔记

        Args:
            html_content: 探索页面的 HTML 内容
            url: 原始URL

        Returns:
            解析后的笔记数据列表
        """
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            notes = []

            # 查找笔记卡片
            note_cards = soup.select(
                [
                    ".note-item", ".feed-item", ".note-card",
                    "[data-note-id]", "[class*='note']", "article"
                ]
            )

            for card in note_cards:
                try:
                    note_data = self._parse_note_card(card, url)
                    if note_data:
                        notes.append(note_data)
                except Exception as e:
                    logger.debug(f"Failed to parse note card: {e}")
                    continue

            logger.info(f"Parsed {len(notes)} notes from explore page")
            return notes

        except Exception as e:
            raise ParserError(f"Failed to parse explore page: {e}")

    def _extract_note_id(self, url: str) -> str:
        """
        从 URL 中提取笔记 ID

        Args:
            url: 小红书笔记 URL

        Returns:
            笔记 ID
        """
        patterns = [
            r"/explore/([a-zA-Z0-9]+)",
            r"/note/([a-zA-Z0-9]+)",
            r"/([a-zA-Z0-9]{24})"
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        # 如果没有找到，生成基于URL的ID
        return re.sub(r"[^a-zA-Z0-9]", "", url)[:24]

    def _extract_title(self, soup: BeautifulSoup) -> str:
        """
        提取标题

        Args:
            soup: BeautifulSoup 实例

        Returns:
            标题文本
        """
        selectors = [
            "h1", "h2", ".title", ".note-title",
            "[class*='title']", "[data-title]",
            "meta[property='og:title']"
        ]

        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                if selector.startswith("meta"):
                    return element.get("content", "")
                return element.get_text(strip=True)

        return ""

    def _extract_content(self, soup: BeautifulSoup) -> str:
        """
        提取正文内容

        Args:
            soup: BeautifulSoup 实例

        Returns:
            正文文本
        """
        selectors = [
            ".content", ".note-content", ".desc", ".text",
            "[class*='content']", "[class*='desc']",
            "article", "main", "section"
        ]

        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text(separator="\n", strip=True)

        return ""

    def _extract_author_info(self, soup: BeautifulSoup) -> Dict[str, str]:
        """
        提取作者信息

        Args:
            soup: BeautifulSoup 实例

        Returns:
            作者信息字典
        """
        author_info = {"name": "", "id": ""}

        # 提取作者名
        author_selectors = [
            ".author-name", ".nickname", ".user-name",
            "[class*='author']", "[class*='user']", "[class*='nickname']"
        ]

        for selector in author_selectors:
            element = soup.select_one(selector)
            if element:
                author_info["name"] = element.get_text(strip=True)
                break

        # 提取作者ID
        author_link_selectors = [
            ".author-link", "[href*='user']", "[href*='profile']"
        ]

        for selector in author_link_selectors:
            element = soup.select_one(selector)
            if element and element.get("href"):
                href = element.get("href")
                user_id_match = re.search(r"user/([a-zA-Z0-9]+)", href)
                if user_id_match:
                    author_info["id"] = user_id_match.group(1)
                break

        return author_info

    def _extract_media_content(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """
        提取媒体内容

        Args:
            soup: BeautifulSoup 实例

        Returns:
            媒体信息字典
        """
        media_info = {
            "cover_image": "",
            "images": [],
            "video": ""
        }

        # 提取图片
        img_selectors = [
            "img[src]", ".image img", ".img img",
            "[class*='image'] img", "[class*='img'] img"
        ]

        images = []
        for selector in img_selectors:
            for img in soup.select(selector):
                src = img.get("src") or img.get("data-src")
                if src and validate_url(src):
                    images.append(src)

        if images:
            media_info["cover_image"] = images[0]
            media_info["images"] = images

        # 提取视频
        video_selectors = [
            "video[src]", "[class*='video'] video",
            "video source[src]"
        ]

        for selector in video_selectors:
            for video in soup.select(selector):
                src = video.get("src")
                if src and validate_url(src):
                    media_info["video"] = src
                    break

        return media_info

    def _extract_engagement_data(self, soup: BeautifulSoup) -> Dict[str, int]:
        """
        提取互动数据

        Args:
            soup: BeautifulSoup 实例

        Returns:
            互动数据字典
        """
        engagement_info = {
            "likes": 0,
            "collects": 0,
            "comments": 0,
            "shares": 0
        }

        # 提取点赞数
        like_selectors = [
            ".like-count", ".likes", ".vote-count",
            "[class*='like']", "[class*='vote']"
        ]

        for selector in like_selectors:
            element = soup.select_one(selector)
            if element:
                count = self._extract_number(element.get_text())
                if count > 0:
                    engagement_info["likes"] = count
                    break

        # 提取收藏数
        collect_selectors = [
            ".collect-count", ".collects", ".favorite-count",
            "[class*='collect']", "[class*='favorite']"
        ]

        for selector in collect_selectors:
            element = soup.select_one(selector)
            if element:
                count = self._extract_number(element.get_text())
                if count > 0:
                    engagement_info["collects"] = count
                    break

        # 提取评论数
        comment_selectors = [
            ".comment-count", ".comments", ".reply-count",
            "[class*='comment']", "[class*='reply']"
        ]

        for selector in comment_selectors:
            element = soup.select_one(selector)
            if element:
                count = self._extract_number(element.get_text())
                if count > 0:
                    engagement_info["comments"] = count
                    break

        # 提取分享数
        share_selectors = [
            ".share-count", ".shares",
            "[class*='share']"
        ]

        for selector in share_selectors:
            element = soup.select_one(selector)
            if element:
                count = self._extract_number(element.get_text())
                if count > 0:
                    engagement_info["shares"] = count
                    break

        return engagement_info

    def _extract_tags(self, soup: BeautifulSoup) -> List[str]:
        """
        提取标签

        Args:
            soup: BeautifulSoup 实例

        Returns:
            标签列表
        """
        tags = []

        # 提取标签元素
        tag_selectors = [
            ".tag", ".note-tag", "a[href*='tag']",
            "[class*='tag']"
        ]

        for selector in tag_selectors:
            for tag in soup.select(selector):
                tag_text = tag.get_text(strip=True)
                if tag_text and tag_text not in tags:
                    tags.append(tag_text)

        # 从文本中提取标签
        text = soup.get_text()
        tag_pattern = r"#([^\s#]+)"
        for match in re.finditer(tag_pattern, text):
            tag = match.group(1)
            if tag and tag not in tags:
                tags.append(tag)

        return tags

    def _extract_publish_time(self, soup: BeautifulSoup) -> Optional[datetime]:
        """
        提取发布时间

        Args:
            soup: BeautifulSoup 实例

        Returns:
            发布时间
        """
        time_selectors = [
            "time", ".publish-time", ".time",
            "[class*='time']", "meta[property='article:published_time']"
        ]

        for selector in time_selectors:
            element = soup.select_one(selector)
            if element:
                if selector.startswith("meta"):
                    datetime_str = element.get("content")
                elif element.get("datetime"):
                    datetime_str = element.get("datetime")
                else:
                    datetime_str = element.get_text(strip=True)

                if datetime_str:
                    try:
                        # 尝试解析 ISO 格式
                        return datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
                    except Exception:
                        # 尝试解析相对时间
                        try:
                            if "分钟前" in datetime_str:
                                minutes = int(re.search(r"(\d+)分钟前", datetime_str).group(1))
                                return datetime.now().replace(second=0, microsecond=0) - timedelta(minutes=minutes)
                            elif "小时前" in datetime_str:
                                hours = int(re.search(r"(\d+)小时前", datetime_str).group(1))
                                return datetime.now().replace(second=0, microsecond=0) - timedelta(hours=hours)
                            elif "天前" in datetime_str:
                                days = int(re.search(r"(\d+)天前", datetime_str).group(1))
                                return datetime.now().replace(second=0, microsecond=0) - timedelta(days=days)
                        except Exception:
                            pass

        return None

    def _extract_number(self, text: str) -> int:
        """
        从文本中提取数字

        Args:
            text: 包含数字的文本

        Returns:
            提取的数字
        """
        # 处理中文数字
        text = text.replace("k", "000")
        text = text.replace("w", "0000")
        text = text.replace("万", "0000")

        # 提取数字
        match = re.search(r"\d+", text)
        if match:
            return int(match.group(0))
        return 0

    def _clean_text(self, text: str) -> str:
        """
        清洗文本

        Args:
            text: 原始文本

        Returns:
            清洗后的文本
        """
        if not text:
            return ""

        # 去除多余空白
        text = re.sub(r"\s+", " ", text)

        # 去除控制字符
        text = re.sub(r"[\x00-\x1f\x7f]", "", text)

        # 去除 HTML 实体
        text = text.replace("&nbsp;", " ")
        text = text.replace("&amp;", "&")
        text = text.replace("&lt;", "<")
        text = text.replace("&gt;", ">")
        text = text.replace("&quot;", '"')

        return text.strip()

    def _parse_note_card(self, card: BeautifulSoup, base_url: str) -> Dict[str, Any]:
        """
        解析单个笔记卡片

        Args:
            card: 笔记卡片元素
            base_url: 基础URL

        Returns:
            解析后的笔记数据
        """
        note_data = {
            "note_id": "",
            "title": "",
            "cover_image": "",
            "author_name": "",
            "like_count": 0,
            "note_url": ""
        }

        # 提取链接
        link = card.find("a", href=True)
        if link:
            href = link.get("href")
            if href.startswith("/"):
                note_data["note_url"] = base_url.rstrip("/") + href
            else:
                note_data["note_url"] = href
            note_data["note_id"] = self._extract_note_id(note_data["note_url"])

        # 提取标题
        title = card.find(class_=re.compile("title|desc|text"))
        if title:
            note_data["title"] = title.get_text(strip=True)

        # 提取封面图
        img = card.find("img")
        if img:
            src = img.get("src") or img.get("data-src")
            if src:
                note_data["cover_image"] = src

        # 提取作者
        author = card.find(class_=re.compile("author|user|nickname"))
        if author:
            note_data["author_name"] = author.get_text(strip=True)

        # 提取点赞数
        likes = card.find(class_=re.compile("like|vote|count"))
        if likes:
            note_data["like_count"] = self._extract_number(likes.get_text())

        return note_data

    def validate_note_data(self, note_data: Dict[str, Any]) -> bool:
        """
        验证笔记数据的完整性

        Args:
            note_data: 笔记数据

        Returns:
            是否有效
        """
        required_fields = ["note_id", "title", "content"]

        for field in required_fields:
            if not note_data.get(field):
                return False

        return True


# 全局解析器实例
_parser_instance: Optional[ContentParser] = None


def get_parser() -> ContentParser:
    """
    获取解析器实例 (单例模式)

    Returns:
        ContentParser: 解析器实例
    """
    global _parser_instance
    if _parser_instance is None:
        _parser_instance = ContentParser()
    return _parser_instance


def parse_content(content: Union[str, Dict], url: str) -> Dict[str, Any]:
    """
    解析内容的便捷函数

    Args:
        content: 内容 (字符串或字典)
        url: 原始URL

    Returns:
        解析后的笔记数据
    """
    parser = get_parser()

    if isinstance(content, dict):
        return parser.parse_firecrawl_result(content, url)
    elif isinstance(content, str):
        if content.startswith('#'):
            return parser.parse_markdown_content(content, url)
        else:
            return parser.parse_html_content(content, url)
    else:
        raise ParserError("Invalid content type")
