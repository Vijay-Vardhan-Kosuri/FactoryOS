import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { apiClient } from '@/services/api';
import { User } from '@/types';

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshProfile: () => Promise<void>;
  hasPermission: (code: string) => boolean;
  hasAnyPermission: (codes: string[]) => boolean;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const refreshProfile = useCallback(async () => {
    const token = localStorage.getItem('factoryos_access_token');
    if (!token) {
      setUser(null);
      setIsLoading(false);
      return;
    }
    try {
      const { data } = await apiClient.get<User>('/auth/profile/');
      setUser(data);
    } catch {
      localStorage.removeItem('factoryos_access_token');
      localStorage.removeItem('factoryos_refresh_token');
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshProfile();
  }, [refreshProfile]);

  const login = async (email: string, password: string) => {
    const { data } = await apiClient.post('/auth/login/', { email, password });
    localStorage.setItem('factoryos_access_token', data.access);
    localStorage.setItem('factoryos_refresh_token', data.refresh);
    setUser(data.user);
  };

  const logout = async () => {
    const refresh = localStorage.getItem('factoryos_refresh_token');
    try {
      await apiClient.post('/auth/logout/', { refresh });
    } catch {
      // ignore logout error
    } finally {
      localStorage.removeItem('factoryos_access_token');
      localStorage.removeItem('factoryos_refresh_token');
      setUser(null);
    }
  };

  const hasPermission = useCallback(
    (code: string) => {
      if (!user) return false;
      if (user.is_super_admin) return true;
      return user.permissions.includes(code);
    },
    [user]
  );

  const hasAnyPermission = useCallback(
    (codes: string[]) => {
      if (!user) return false;
      if (user.is_super_admin) return true;
      return codes.some((c) => user.permissions.includes(c));
    },
    [user]
  );

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated: !!user,
        login,
        logout,
        refreshProfile,
        hasPermission,
        hasAnyPermission,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
};
