// 爬虫控制相关API

import api from './index';
import type { CrawlStartResponse, CrawlStatusResponse } from '../types/topic';

/**
 * 启动爬虫任务
 * @param category 指定分类，null表示全部
 * @returns 爬虫启动响应
 */
export async function startCrawl(category?: string | null): Promise<CrawlStartResponse> {
  const response = await api.post<CrawlStartResponse>('/api/v1/crawler/start', {
    category: category || null,
  });
  return response.data;
}

/**
 * 获取爬虫任务状态
 * @param taskId 任务ID
 * @returns 爬虫状态响应
 */
export async function getCrawlStatus(taskId: string): Promise<CrawlStatusResponse> {
  const response = await api.get<CrawlStatusResponse>(`/api/v1/crawler/status/${taskId}`);
  return response.data;
}
