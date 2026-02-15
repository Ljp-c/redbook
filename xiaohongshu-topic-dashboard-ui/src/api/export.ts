// 数据导出相关API

import api from './index';

/**
 * 导出参数接口
 */
export interface ExportParams {
  topic_ids?: number[];
  time_range?: string;
}

/**
 * 导出话题数据
 * @param params 导出参数
 * @returns Blob数据
 */
export async function exportTopics(params: ExportParams = {}): Promise<Blob> {
  const response = await api.get('/api/v1/export/topics', {
    params: {
      topic_ids: params.topic_ids && params.topic_ids.length > 0 ? params.topic_ids : undefined,
      time_range: params.time_range || '30d',
    },
    responseType: 'blob',
  });
  return response.data;
}

/**
 * 下载导出文件
 * @param params 导出参数
 */
export async function downloadExport(params: ExportParams = {}): Promise<void> {
  const blob = await exportTopics(params);
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `xhs_topics_export_${new Date().toISOString().split('T')[0]}.txt`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
}
