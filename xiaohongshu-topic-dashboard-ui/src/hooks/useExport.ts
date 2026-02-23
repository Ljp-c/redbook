// 数据导出Hook

import { useState, useCallback } from 'react';
import { downloadExport } from '../api/export';

interface UseExportReturn {
  isExporting: boolean;
  error: string | null;
  exportData: (topicIds?: number[], timeRange?: string) => Promise<boolean>;
}

export function useExport(): UseExportReturn {
  const [isExporting, setIsExporting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const exportData = useCallback(async (
    topicIds?: number[],
    timeRange: string = '30d'
  ): Promise<boolean> => {
    setIsExporting(true);
    setError(null);

    try {
      await downloadExport({
        topic_ids: topicIds,
        time_range: timeRange,
      });
      setIsExporting(false);
      return true;
    } catch (err: any) {
      setError(err.response?.data?.message || '导出数据失败');
      setIsExporting(false);
      return false;
    }
  }, []);

  return {
    isExporting,
    error,
    exportData,
  };
}
