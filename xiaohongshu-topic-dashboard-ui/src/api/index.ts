// Axios实例配置

import axios, { type AxiosInstance, type AxiosError, type InternalAxiosRequestConfig } from 'axios';
import { getToken, removeToken } from '../utils/storage';
import type { ApiError } from '../types/response';

// 创建axios实例
const api: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = getToken();
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error: AxiosError<ApiError>) => {
    if (error.response) {
      const { status, data } = error.response;

      switch (status) {
        case 401:
          // Token过期或无效，清除认证信息并跳转到登录页
          removeToken();
          window.location.href = '/login';
          break;
        case 403:
          console.error('权限不足');
          break;
        case 429:
          console.error('请求过于频繁，请稍后再试');
          break;
        case 500:
          console.error('服务器错误');
          break;
        default:
          console.error('请求错误:', data?.message || error.message);
      }
    } else if (error.request) {
      console.error('网络错误，请检查网络连接');
    }

    return Promise.reject(error);
  }
);

export default api;
