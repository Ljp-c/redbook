// 通用响应类型定义

export interface ResponseMeta {
  server_time: string;
  updated_at?: string;
  request_id: string;
}

export interface ApiResponse<T = any> {
  code: number;
  message: string;
  data: T;
  meta: ResponseMeta;
}

export interface PaginationParams {
  page?: number;
  page_size?: number;
}

export interface ApiError {
  code: number;
  message: string;
  data: null;
  meta: ResponseMeta;
}
