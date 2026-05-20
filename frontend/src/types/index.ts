// Menu types
export interface Variation {
  name: string;
  price_change: number;
}

export interface MenuProduct {
  product: string;
  base_price: number;
  variations: Variation[];
}

// Order types
export interface OrderItemRequest {
  product: string;
  variation: string;
}

export interface OrderItemResponse {
  product: string;
  variation: string;
  price: number;
}

export interface OrderResponse {
  id: string;
  items: OrderItemResponse[];
  total_price: number;
  status: 'waiting' | 'preparation' | 'ready' | 'delivered';
  created_at: string;
}

// Error type
export interface ApiError {
  error: string;
}

// Cart types (client-side only)
export interface CartItem {
  product: string;
  variation: string;
  price: number; // Computed: base_price + price_change
}

// Auth types (client-side only)
export interface JwtPayload {
  role: 'customer' | 'manager';
  exp?: number;
  [key: string]: unknown;
}
