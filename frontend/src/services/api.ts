import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = localStorage.getItem('factoryos_access_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

let isRefreshing = false;
let failedQueue: Array<{ resolve: (token: string) => void; reject: (err: unknown) => void }> = [];

const processQueue = (error: unknown, token: string | null = null) => {
  failedQueue.forEach((p) => {
    if (error) p.reject(error);
    else if (token) p.resolve(token);
  });
  failedQueue = [];
};

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };
    if (error.response?.status === 401 && !originalRequest._retry && !originalRequest.url?.includes('/auth/login/')) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({
            resolve: (token: string) => {
              if (originalRequest.headers) originalRequest.headers.Authorization = `Bearer ${token}`;
              resolve(apiClient(originalRequest));
            },
            reject,
          });
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;
      const refresh = localStorage.getItem('factoryos_refresh_token');
      if (!refresh) {
        isRefreshing = false;
        localStorage.removeItem('factoryos_access_token');
        return Promise.reject(error);
      }

      try {
        const res = await axios.post(`${API_BASE_URL}/auth/refresh/`, { refresh });
        const newAccess = res.data.access;
        localStorage.setItem('factoryos_access_token', newAccess);
        if (res.data.refresh) {
          localStorage.setItem('factoryos_refresh_token', res.data.refresh);
        }
        processQueue(null, newAccess);
        if (originalRequest.headers) originalRequest.headers.Authorization = `Bearer ${newAccess}`;
        return apiClient(originalRequest);
      } catch (refreshErr) {
        processQueue(refreshErr, null);
        localStorage.removeItem('factoryos_access_token');
        localStorage.removeItem('factoryos_refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshErr);
      } finally {
        isRefreshing = false;
      }
    }
    return Promise.reject(error);
  }
);

export const fetchList = async <T = Record<string, unknown>>(url: string, params?: Record<string, unknown>) => {
  const { data } = await apiClient.get(url, { params });
  return data;
};

export const postAction = async <T = Record<string, unknown>>(url: string, payload?: unknown) => {
  const { data } = await apiClient.post<T>(url, payload);
  return data;
};

export const patchAction = async <T = Record<string, unknown>>(url: string, payload?: unknown) => {
  const { data } = await apiClient.patch<T>(url, payload);
  return data;
};

export const deleteAction = async (url: string) => {
  const { data } = await apiClient.delete(url);
  return data;
};
