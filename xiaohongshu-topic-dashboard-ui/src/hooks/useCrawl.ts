// 爬虫控制Hook

import { useState, useCallback, useRef } from 'react';
import type { CrawlTaskInfo } from '../types/topic';
import { startCrawl, getCrawlStatus } from '../api/crawl';

interface UseCrawlReturn {
  isLoading: boolean;
  taskInfo: CrawlTaskInfo | null;
  error: string | null;
  startCrawling: () => Promise<boolean>;
  checkStatus: (taskId: string) => Promise<CrawlTaskInfo | null>;
}

export function useCrawl(onComplete?: () => void): UseCrawlReturn {
  const [isLoading, setIsLoading] = useState(false);
  const [taskInfo, setTaskInfo] = useState<CrawlTaskInfo | null>(null);
  const [error, setError] = useState<string | null>(null);
  const pollingRef = useRef<NodeJS.Timeout | null>(null);

  const stopPolling = useCallback(() => {
    if (pollingRef.current) {
      clearInterval(pollingRef.current);
      pollingRef.current = null;
    }
  }, []);

  const checkStatus = useCallback(async (taskId: string): Promise<CrawlTaskInfo | null> => {
    try {
      const response = await getCrawlStatus(taskId);

      if (response.code === 200) {
        setTaskInfo(response.data);
        return response.data;
      }
      return null;
    } catch (err: any) {
      console.error('检查爬取状态失败:', err);
      return null;
    }
  }, []);

  const startPolling = useCallback((taskId: string) => {
    stopPolling();
    pollingRef.current = setInterval(async () => {
      const status = await checkStatus(taskId);

      if (status) {
        if (status.status === 'success' || status.status === 'failed') {
          stopPolling();
          setIsLoading(false);
          if (status.status === 'success' && onComplete) {
            onComplete();
          }
          if (status.status === 'failed') {
            setError(status.error_message || '爬取任务失败');
          }
        }
      }
    }, 3000);
  }, [checkStatus, stopPolling, onComplete]);

  const startCrawling = useCallback(async (): Promise<boolean> => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await startCrawl();

      if (response.code === 200) {
        const { data } = response;
        setTaskInfo(data);

        if (data.status === 'busy') {
          setError(data.message || '当前有爬取任务正在进行');
          setIsLoading(false);
          return false;
        }

        if (data.status === 'started' || data.status === 'running') {
          startPolling(data.task_id);
          return true;
        }

        return true;
      } else {
        setError(response.message);
        setIsLoading(false);
        return false;
      }
    } catch (err: any) {
      setError(err.response?.data?.message || '启动爬取任务失败');
      setIsLoading(false);
      return false;
    }
  }, [startPolling]);

  return {
    isLoading,
    taskInfo,
    error,
    startCrawling,
    checkStatus,
  };
}
