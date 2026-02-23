// 话题数据Hook

import { useState, useEffect, useCallback } from 'react';
import type { TopicItem, TopicQueryParams, CategoryItem } from '../types/topic';
import { getHotTopics, getCategories } from '../api/topics';

interface UseTopicsReturn {
  topics: TopicItem[];
  categories: CategoryItem[];
  total: number;
  isLoading: boolean;
  error: string | null;
  updatedAt: string | null;
  serverTime: string | null;
  fetchTopics: (params?: TopicQueryParams) => Promise<void>;
  fetchCategories: () => Promise<void>;
  refetch: () => Promise<void>;
}

export function useTopics(initialParams: TopicQueryParams = {}): UseTopicsReturn {
  const [topics, setTopics] = useState<TopicItem[]>([]);
  const [categories, setCategories] = useState<CategoryItem[]>([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [updatedAt, setUpdatedAt] = useState<string | null>(null);
  const [serverTime, setServerTime] = useState<string | null>(null);
  const [currentParams, setCurrentParams] = useState<TopicQueryParams>(initialParams);

  const fetchTopics = useCallback(async (params: TopicQueryParams = {}) => {
    setIsLoading(true);
    setError(null);

    const mergedParams = { ...currentParams, ...params };
    setCurrentParams(mergedParams);

    try {
      const response = await getHotTopics(mergedParams);

      if (response.code === 200) {
        setTopics(response.data.topics);
        setTotal(response.data.total);
        setUpdatedAt(response.meta.updated_at || null);
        setServerTime(response.meta.server_time);
      } else {
        setError(response.message);
      }
    } catch (err: any) {
      setError(err.response?.data?.message || '获取话题列表失败');
    } finally {
      setIsLoading(false);
    }
  }, [currentParams]);

  const fetchCategories = useCallback(async () => {
    try {
      const response = await getCategories();

      if (response.code === 200) {
        setCategories(response.data.categories);
      }
    } catch (err: any) {
      console.error('获取分类列表失败:', err);
    }
  }, []);

  const refetch = useCallback(async () => {
    await Promise.all([fetchTopics(), fetchCategories()]);
  }, [fetchTopics, fetchCategories]);

  // 初始加载
  useEffect(() => {
    fetchTopics();
    fetchCategories();
  }, []);

  return {
    topics,
    categories,
    total,
    isLoading,
    error,
    updatedAt,
    serverTime,
    fetchTopics,
    fetchCategories,
    refetch,
  };
}
