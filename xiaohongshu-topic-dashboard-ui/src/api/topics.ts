// 话题相关API

import api from './index';
import type { TopicQueryParams, TopicListResponse, CategoryListResponse, TopicDetailResponse, TopicTrendsResponse } from '../types/topic';

/**
 * 获取热门话题列表
 * @param params 查询参数
 * @returns 话题列表响应
 */
export async function getHotTopics(params: TopicQueryParams = {}): Promise<TopicListResponse> {
  const response = await api.get<TopicListResponse>('/api/v1/topics/hot', {
    params: {
      search: params.search || undefined,
      category: params.category === '全部分类' ? undefined : params.category,
      time_range: params.time_range || '30d',
      page: params.page || 1,
      page_size: params.page_size || 50,
    },
  });
  return response.data;
}

/**
 * 获取分类列表
 * @returns 分类列表响应
 */
export async function getCategories(): Promise<CategoryListResponse> {
  const response = await api.get<CategoryListResponse>('/api/v1/topics/categories/list');
  return response.data;
}

/**
 * 获取话题详情
 * @param topicId 话题ID
 * @returns 话题详情响应
 */
export async function getTopicDetail(topicId: number): Promise<TopicDetailResponse> {
  const response = await api.get<TopicDetailResponse>(`/api/v1/topics/${topicId}`);
  return response.data;
}

/**
 * 获取话题趋势数据
 * @param topicId 话题ID
 * @param days 天数，默认30天
 * @returns 话题趋势数据响应
 */
export async function getTopicTrends(topicId: number, days: number = 30): Promise<TopicTrendsResponse> {
  const response = await api.get<TopicTrendsResponse>(`/api/v1/topics/${topicId}/trends`, {
    params: { days },
  });
  return response.data;
}
