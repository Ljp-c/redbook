-- 数据库迁移脚本: 001_create_tables.sql
-- 描述: 创建爬虫系统所需的数据表
-- 作者: Assistant
-- 创建日期: 2026-02-11

-- 小红书笔记主表
CREATE TABLE IF NOT EXISTS xiaohongshu_notes (
    id BIGSERIAL PRIMARY KEY,
    note_id VARCHAR(64) UNIQUE NOT NULL,
    title VARCHAR(500),
    content TEXT,
    author_name VARCHAR(255),
    author_id VARCHAR(64),
    cover_image TEXT,
    image_list JSONB DEFAULT '[]',
    video_url TEXT,
    like_count INTEGER DEFAULT 0,
    collect_count INTEGER DEFAULT 0,
    comment_count INTEGER DEFAULT 0,
    share_count INTEGER DEFAULT 0,
    tags JSONB DEFAULT '[]',
    publish_time TIMESTAMP,
    note_url TEXT,
    source_page VARCHAR(255),
    raw_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE
);

-- 爬取任务表
CREATE TABLE IF NOT EXISTS crawl_tasks (
    id BIGSERIAL PRIMARY KEY,
    task_id UUID UNIQUE NOT NULL,
    target_url TEXT NOT NULL,
    task_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    priority INTEGER DEFAULT 0,
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    result_count INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 爬取日志表
CREATE TABLE IF NOT EXISTS crawl_logs (
    id BIGSERIAL PRIMARY KEY,
    task_id UUID REFERENCES crawl_tasks(task_id),
    log_level VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    extra_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引优化查询性能
CREATE INDEX IF NOT EXISTS idx_notes_author_id ON xiaohongshu_notes(author_id);
CREATE INDEX IF NOT EXISTS idx_notes_publish_time ON xiaohongshu_notes(publish_time DESC);
CREATE INDEX IF NOT EXISTS idx_notes_created_at ON xiaohongshu_notes(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notes_tags ON xiaohongshu_notes USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON crawl_tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_created_at ON crawl_tasks(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_logs_task_id ON crawl_logs(task_id);
CREATE INDEX IF NOT EXISTS idx_logs_created_at ON crawl_logs(created_at DESC);

-- 创建触发器函数: 自动更新 updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为 xiaohongshu_notes 表添加触发器
DROP TRIGGER IF EXISTS update_notes_updated_at ON xiaohongshu_notes;
CREATE TRIGGER update_notes_updated_at
    BEFORE UPDATE ON xiaohongshu_notes
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 添加表注释
COMMENT ON TABLE xiaohongshu_notes IS '小红书笔记主表';
COMMENT ON TABLE crawl_tasks IS '爬取任务表';
COMMENT ON TABLE crawl_logs IS '爬取日志表';

-- 添加字段注释
COMMENT ON COLUMN xiaohongshu_notes.note_id IS '笔记唯一标识';
COMMENT ON COLUMN xiaohongshu_notes.title IS '笔记标题';
COMMENT ON COLUMN xiaohongshu_notes.content IS '笔记正文';
COMMENT ON COLUMN xiaohongshu_notes.author_name IS '作者昵称';
COMMENT ON COLUMN xiaohongshu_notes.author_id IS '作者ID';
COMMENT ON COLUMN xiaohongshu_notes.cover_image IS '封面图片URL';
COMMENT ON COLUMN xiaohongshu_notes.image_list IS '图片列表，JSON数组';
COMMENT ON COLUMN xiaohongshu_notes.video_url IS '视频URL';
COMMENT ON COLUMN xiaohongshu_notes.like_count IS '点赞数';
COMMENT ON COLUMN xiaohongshu_notes.collect_count IS '收藏数';
COMMENT ON COLUMN xiaohongshu_notes.comment_count IS '评论数';
COMMENT ON COLUMN xiaohongshu_notes.share_count IS '分享数';
COMMENT ON COLUMN xiaohongshu_notes.tags IS '标签列表，JSON数组';
COMMENT ON COLUMN xiaohongshu_notes.publish_time IS '发布时间';
COMMENT ON COLUMN xiaohongshu_notes.note_url IS '笔记链接';
COMMENT ON COLUMN xiaohongshu_notes.source_page IS '来源页面';
COMMENT ON COLUMN xiaohongshu_notes.raw_data IS '原始数据，JSON格式';
COMMENT ON COLUMN xiaohongshu_notes.is_deleted IS '是否已删除（软删除）';

COMMENT ON COLUMN crawl_tasks.task_id IS '任务唯一标识';
COMMENT ON COLUMN crawl_tasks.target_url IS '目标URL';
COMMENT ON COLUMN crawl_tasks.task_type IS '任务类型';
COMMENT ON COLUMN crawl_tasks.status IS '任务状态';
COMMENT ON COLUMN crawl_tasks.priority IS '优先级';
COMMENT ON COLUMN crawl_tasks.retry_count IS '重试次数';
COMMENT ON COLUMN crawl_tasks.max_retries IS '最大重试次数';
COMMENT ON COLUMN crawl_tasks.result_count IS '结果数量';
COMMENT ON COLUMN crawl_tasks.error_message IS '错误信息';
COMMENT ON COLUMN crawl_tasks.started_at IS '开始时间';
COMMENT ON COLUMN crawl_tasks.completed_at IS '完成时间';

COMMENT ON COLUMN crawl_logs.task_id IS '关联的任务ID';
COMMENT ON COLUMN crawl_logs.log_level IS '日志级别';
COMMENT ON COLUMN crawl_logs.message IS '日志消息';
COMMENT ON COLUMN crawl_logs.extra_data IS '额外数据，JSON格式';
