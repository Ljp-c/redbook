"""
模块名称: test_parser.py
模块描述: 解析器模块单元测试
作者: Assistant
创建日期: 2026-02-11
"""

import pytest
from datetime import datetime

from xiaohongshu_crawler.core.parser import ContentParser
from xiaohongshu_crawler.database.models import XiaohongshuNote


class TestContentParser:
    """ContentParser 测试类"""

    @pytest.fixture
    def parser(self):
        """创建解析器实例"""
        return ContentParser()

    def test_parse_markdown_content_basic(self, parser):
        """测试基本的 Markdown 内容解析"""
        markdown = """
# 测试标题

这是一段测试内容。

作者: 测试作者
点赞: 100
收藏: 50
评论: 30
"""
        notes = parser.parse_markdown_content(markdown, "https://example.com/note/123")

        assert len(notes) > 0
        assert isinstance(notes[0], XiaohongshuNote)
        assert notes[0].title == "测试标题"
        assert notes[0].content == "这是一段测试内容。"
        assert notes[0].author_name == "测试作者"
        assert notes[0].like_count == 100
        assert notes[0].collect_count == 50
        assert notes[0].comment_count == 30

    def test_parse_markdown_content_with_images(self, parser):
        """测试包含图片的 Markdown 内容解析"""
        markdown = """
# 带图片的笔记

![图片1](https://example.com/image1.jpg)
![图片2](https://example.com/image2.jpg)

笔记内容
"""
        notes = parser.parse_markdown_content(markdown, "https://example.com/note/456")

        assert len(notes) > 0
        assert len(notes[0].image_list) == 2
        assert "https://example.com/image1.jpg" in notes[0].image_list
        assert "https://example.com/image2.jpg" in notes[0].image_list

    def test_parse_markdown_content_with_tags(self, parser):
        """测试包含标签的 Markdown 内容解析"""
        markdown = """
# 带标签的笔记

笔记内容

#美食 #旅行 #生活
"""
        notes = parser.parse_markdown_content(markdown, "https://example.com/note/789")

        assert len(notes) > 0
        assert len(notes[0].tags) == 3
        assert "美食" in notes[0].tags
        assert "旅行" in notes[0].tags
        assert "生活" in notes[0].tags

    def test_parse_html_content_basic(self, parser):
        """测试基本的 HTML 内容解析"""
        html = """
        <html>
        <body>
            <h1>测试标题</h1>
            <div class="content">笔记内容</div>
            <span class="author">测试作者</span>
            <span class="likes">点赞 100</span>
        </body>
        </html>
        """
        notes = parser.parse_html_content(html, "https://example.com/note/abc")

        assert len(notes) > 0
        assert isinstance(notes[0], XiaohongshuNote)

    def test_parse_empty_content(self, parser):
        """测试空内容解析"""
        notes = parser.parse_markdown_content("", "https://example.com")
        assert len(notes) == 0

    def test_extract_author_info(self, parser):
        """测试提取作者信息"""
        markdown = "作者: 测试用户 (ID: user123)"
        author_name, author_id = parser._extract_author_info(markdown)

        assert author_name == "测试用户"
        assert author_id == "user123"

    def test_extract_engagement_metrics(self, parser):
        """测试提取互动数据"""
        markdown = "点赞: 1000 收藏: 500 评论: 200 分享: 50"
        metrics = parser._extract_engagement_metrics(markdown)

        assert metrics["like_count"] == 1000
        assert metrics["collect_count"] == 500
        assert metrics["comment_count"] == 200
        assert metrics["share_count"] == 50

    def test_extract_tags(self, parser):
        """测试提取标签"""
        markdown = "这是一篇 #美食 笔记，关于 #旅行 的 #生活 记录"
        tags = parser._extract_tags(markdown)

        assert len(tags) == 3
        assert "美食" in tags
        assert "旅行" in tags
        assert "生活" in tags

    def test_extract_images(self, parser):
        """测试提取图片"""
        markdown = """
![img1](https://example.com/1.jpg)
![img2](https://example.com/2.png)
![img3](https://example.com/3.gif)
"""
        images = parser._extract_images(markdown)

        assert len(images) == 3
        assert "https://example.com/1.jpg" in images
        assert "https://example.com/2.png" in images
        assert "https://example.com/3.gif" in images

    def test_generate_note_id(self, parser):
        """测试生成笔记 ID"""
        url = "https://www.xiaohongshu.com/explore/abc123"
        note_id = parser._generate_note_id(url)

        assert note_id is not None
        assert len(note_id) > 0

    def test_note_model_validation(self, parser):
        """测试笔记模型验证"""
        note = XiaohongshuNote(
            note_id="test123",
            title="测试笔记",
            content="测试内容",
            author_name="测试作者",
            author_id="author123",
            like_count=100,
            collect_count=50,
            comment_count=30,
            share_count=10,
            tags=["测试", "笔记"],
            note_url="https://example.com/note/test123",
            source_page="https://example.com/explore",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )

        assert note.note_id == "test123"
        assert note.title == "测试笔记"
        assert note.like_count == 100
        assert len(note.tags) == 2
