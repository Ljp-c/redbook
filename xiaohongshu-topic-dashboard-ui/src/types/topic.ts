// 话题相关类型定义

import type { ResponseMeta } from './response';

export interface TrendPoint {
  date: string;
  value: number;
}

export interface TopicItem {
  id: number;
  rank: number;
  topic_name: string;
  topic_tag: string;
  category: string;
  heat_value: string; // 格式化后的值，如 "2.8M"
  heat_value_raw: number; // 原始数值
  note_count: string; // 格式化后的值，如 "156.8K"
  note_count_raw: number; // 原始数值
  growth_rate: number; // 日增长率
  weekly_growth_rate: number; // 周增长率
  trend_data: TrendPoint[]; // 趋势数据
}

export interface TopicListData {
  topics: TopicItem[];
  total: number;
}

export interface TopicQueryParams {
  search?: string;
  category?: string;
  time_range?: '7d' | '30d' | '90d';
  page?: number;
  page_size?: number;
}

export interface TopicListResponse {
  code: number;
  message: string;
  data: TopicListData;
  meta: ResponseMeta;
}

export interface CategoryItem {
  name: string;
  topic_count: number;
  total_heat: string;
}

export interface CategoryListData {
  categories: CategoryItem[];
}

export interface CategoryListResponse {
  code: number;
  message: string;
  data: CategoryListData;
  meta: ResponseMeta;
}

export interface CrawlTaskInfo {
  task_id: string;
  status: 'pending' | 'running' | 'success' | 'failed';
  start_time?: string;
  end_time?: string;
  topics_count?: number;
  estimated_duration?: string;
  error_message?: string | null;
}

export interface CrawlStartResponse {
  code: number;
  message: string;
  data: CrawlTaskInfo;
  meta: ResponseMeta;
}

export interface CrawlStatusResponse {
  code: number;
  message: string;
  data: CrawlTaskInfo;
  meta: ResponseMeta;
}

// 话题详情类型定义
export interface TopicDetail {
  id: number;
  topic_name: string;
  topic_tag: string;
  category: string;
  created_at: string;
  current_heat: string;
  current_heat_raw: number;
  note_count: string;
  note_count_raw: number;
  daily_growth_rate: number;
  weekly_growth_rate: number;
  trend_data: TrendPoint[];
  updated_at: string;
}

export interface TopicDetailResponse {
  code: number;
  message: string;
  data: TopicDetail;
  meta: ResponseMeta;
}

// 话题趋势数据类型
export interface TrendDataPoint {
  date: string;
  value: number;
}

export interface TopicTrendsResponse {
  code: number;
  message: string;
  data: TrendDataPoint[];
  meta: ResponseMeta;
}
