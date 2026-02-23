// 本地存储工具函数

import type { UserInfo } from '../types/auth';

const TOKEN_KEY = 'xhs_access_token';
const USER_KEY = 'xhs_user_info';

/**
 * 获取存储的Token
 * @returns Token字符串或null
 */
export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

/**
 * 设置Token到本地存储
 * @param token JWT Token字符串
 */
export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

/**
 * 移除本地存储中的Token
 */
export function removeToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

/**
 * 获取存储的用户信息
 * @returns UserInfo对象或null
 */
export function getUserInfo(): UserInfo | null {
  const userStr = localStorage.getItem(USER_KEY);
  if (userStr) {
    try {
      return JSON.parse(userStr) as UserInfo;
    } catch {
      return null;
    }
  }
  return null;
}

/**
 * 设置用户信息到本地存储
 * @param user UserInfo对象
 */
export function setUserInfo(user: UserInfo): void {
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

/**
 * 移除本地存储中的用户信息
 */
export function removeUserInfo(): void {
  localStorage.removeItem(USER_KEY);
}

/**
 * 清除所有认证相关信息
 */
export function clearAuth(): void {
  removeToken();
  removeUserInfo();
}
