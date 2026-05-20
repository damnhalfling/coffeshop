import axios, { type AxiosInstance } from 'axios';
import type { MenuProduct, OrderItemRequest, OrderResponse } from '../types';

const API_BASE_URL = 'http://localhost:8000';

// Create axios instance with base config
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

// Request interceptor: attach JWT
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('jwt_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor: handle 401 globally
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('jwt_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// API functions
export const fetchMenu = (): Promise<MenuProduct[]> =>
  apiClient.get('/menu').then((r) => r.data);

export const createOrder = (items: OrderItemRequest[]): Promise<OrderResponse> =>
  apiClient.post('/orders', { items }).then((r) => r.data);

export const getOrder = (id: string): Promise<OrderResponse> =>
  apiClient.get(`/orders/${id}`).then((r) => r.data);

export const advanceOrderStatus = (id: string): Promise<OrderResponse> =>
  apiClient.patch(`/orders/${id}/status`).then((r) => r.data);

export default apiClient;
