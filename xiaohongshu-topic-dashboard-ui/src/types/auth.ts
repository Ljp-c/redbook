// 认证相关类型定义

import type { ResponseMeta } from './response';

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface UserInfo {
  id: number;
  username: string;
  email: string;
}

export interface TokenData {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: UserInfo;
}

export interface LoginResponse {
  code: number;
  message: string;
  data: TokenData;
  meta: ResponseMeta;
}

export interface RegisterResponse {
  code: number;
  message: string;
  data: {
    user_id: number;
    username: string;
  };
  meta: ResponseMeta;
}

export interface UserInfoResponse {
  code: number;
  message: string;
  data: UserInfo;
  meta: ResponseMeta;
}
