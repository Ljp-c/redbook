// 认证相关API

import api from './index';
import type { LoginRequest, LoginResponse, RegisterRequest, RegisterResponse, UserInfoResponse } from '../types/auth';

/**
 * 用户注册
 * @param data 注册请求数据
 * @returns 注册响应
 */
export async function register(data: RegisterRequest): Promise<RegisterResponse> {
  const response = await api.post<RegisterResponse>('/api/v1/auth/register', data);
  return response.data;
}

/**
 * 用户登录
 * @param data 登录请求数据
 * @returns 登录响应
 */
export async function login(data: LoginRequest): Promise<LoginResponse> {
  const response = await api.post<LoginResponse>('/api/v1/auth/login', data);
  return response.data;
}

/**
 * 获取当前用户信息
 * @returns 用户信息响应
 */
export async function getCurrentUser(): Promise<UserInfoResponse> {
  const response = await api.get<UserInfoResponse>('/api/v1/auth/me');
  return response.data;
}

/**
 * 验证Token有效性
 * @returns 是否有效
 */
export async function validateToken(): Promise<boolean> {
  try {
    await api.get('/api/v1/auth/me');
    return true;
  } catch {
    return false;
  }
}
