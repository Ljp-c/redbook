// 认证上下文

import { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import type { UserInfo, LoginRequest, RegisterRequest } from '../types/auth';
import { login as loginApi, register as registerApi, validateToken } from '../api/auth';
import { getToken, setToken, getUserInfo, setUserInfo, clearAuth } from '../utils/storage';

interface AuthContextType {
  user: UserInfo | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (data: LoginRequest) => Promise<{ success: boolean; message: string }>;
  register: (data: RegisterRequest) => Promise<{ success: boolean; message: string }>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<UserInfo | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // 初始化时检查认证状态
  useEffect(() => {
    const initAuth = async () => {
      const token = getToken();
      const savedUser = getUserInfo();

      if (token && savedUser) {
        const isValid = await validateToken();
        if (isValid) {
          setUser(savedUser);
        } else {
          clearAuth();
        }
      }

      setIsLoading(false);
    };

    initAuth();
  }, []);

  const login = async (data: LoginRequest): Promise<{ success: boolean; message: string }> => {
    try {
      const response = await loginApi(data);

      if (response.code === 200) {
        const { access_token, user: userInfo } = response.data;
        setToken(access_token);
        setUserInfo(userInfo);
        setUser(userInfo);
        return { success: true, message: '登录成功' };
      } else {
        return { success: false, message: response.message };
      }
    } catch (error: any) {
      const message = error.response?.data?.message || '登录失败，请稍后重试';
      return { success: false, message };
    }
  };

  const register = async (data: RegisterRequest): Promise<{ success: boolean; message: string }> => {
    try {
      const response = await registerApi(data);

      if (response.code === 200) {
        return { success: true, message: '注册成功，请登录' };
      } else {
        return { success: false, message: response.message };
      }
    } catch (error: any) {
      const message = error.response?.data?.message || '注册失败，请稍后重试';
      return { success: false, message };
    }
  };

  const logout = () => {
    clearAuth();
    setUser(null);
  };

  const value: AuthContextType = {
    user,
    isAuthenticated: !!user,
    isLoading,
    login,
    register,
    logout,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
