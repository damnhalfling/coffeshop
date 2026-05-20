# Technical Design Document: Coffee Shop Frontend

## Overview

This document describes the technical design for a React single-page application (SPA) that serves as the frontend for the Coffee Shop Order Management API. The application provides interfaces for customers to browse the menu, manage a shopping cart, and place orders, while managers can additionally advance order statuses through the fulfillment pipeline.

### Technology Choices

**Framework: React 18 with Vite**

- **React 18**: Industry-standard UI library with excellent ecosystem support, hooks-based state management, and component composition patterns
- **Vite**: Fast build tool with HMR, native ES modules, and minimal configuration compared to Create React App or webpack
- **TypeScript**: Type safety catches integration bugs at compile time (mismatched API response shapes, incorrect prop types)

**Routing: React Router v6**

Client-side routing without page reloads (Requirement 8.5). React Router v6 provides nested routes, layout routes, and route guards for role-based access.

**HTTP Client: Axios**

- Interceptors for automatic JWT header injection (Requirement 1.8)
- Interceptors for global 401 handling (Requirement 1.6)
- Clean error handling with typed responses

**State Management: React Context + useReducer**

- **Auth Context**: JWT token, decoded role, login/logout actions
- **Cart Context**: Cart items, add/remove/clear actions with computed totals
- No external state library needed — the app state is simple and localized

**Styling: CSS Modules**

Scoped styles without runtime overhead. Keeps the project lightweight and avoids introducing a CSS-in-JS dependency.

**Testing: Vitest + React Testing Library + fast-check**

- **Vitest**: Fast, Vite-native test runner with Jest-compatible API
- **React Testing Library**: Tests components from the user's perspective
- **fast-check**: Property-based testing library for JavaScript/TypeScript

### Design Decisions

1. **Token input, not credentials form**: The backend doesn't have a login endpoint — it only validates JWTs. The frontend accepts a pre-generated token directly.
2. **Client-side JWT decoding**: The token payload is decoded (not verified — that's the backend's job) to extract the role for UI routing decisions.
3. **Optimistic cart, pessimistic orders**: Cart operations are instant (client-side state). Order creation waits for API confirmation before clearing the cart.
4. **No server-side state for orders list**: The frontend doesn't maintain a local cache of all orders. It fetches fresh data on navigation to the orders page.

## Architecture

```mermaid
graph TD
    subgraph "React SPA"
        Router[React Router] --> AuthGuard[Auth Guard]
        AuthGuard --> Layout[App Layout + Navbar]
        Layout --> MenuPage[Menu Page]
        Layout --> CartPage[Cart Page]
        Layout --> OrdersPage[Orders Page]
        Layout --> ManagerPage[Manager Panel]
        
        MenuPage --> CartCtx[Cart Context]
        CartPage --> CartCtx
        
        AuthGuard --> AuthCtx[Auth Context]
        Layout --> AuthCtx
        
        MenuPage --> API[API Client Layer]
        OrdersPage --> API
        ManagerPage --> API
        CartPage --> API
    end
    
    API -->|HTTP + JWT| Backend[FastAPI Backend<br/>localhost:8000]
```

### Component Architecture

```
src/
├── main.tsx                    # App entry point
├── App.tsx                     # Router setup, context providers
├── api/
│   └── client.ts              # Axios instance, interceptors, API functions
├── contexts/
│   ├── AuthContext.tsx         # JWT storage, role, login/logout
│   └── CartContext.tsx         # Cart items, add/remove/clear, total
├── components/
│   ├── Layout.tsx             # Navbar + main content area
│   ├── Navbar.tsx             # Navigation links, cart badge, logout
│   ├── AuthGuard.tsx          # Redirects to login if no token
│   ├── Notification.tsx       # Toast/alert component for feedback
│   └── LoadingSpinner.tsx     # Reusable loading indicator
├── pages/
│   ├── LoginPage.tsx          # Token input form
│   ├── MenuPage.tsx           # Product grid with add-to-cart
│   ├── CartPage.tsx           # Cart items, total, checkout button
│   ├── OrdersPage.tsx         # Order list + detail view
│   └── ManagerPage.tsx        # Order list with advance-status buttons
├── hooks/
│   ├── useAuth.ts             # Convenience hook for AuthContext
│   ├── useCart.ts             # Convenience hook for CartContext
│   └── useNotification.ts    # Hook for showing notifications
├── types/
│   └── index.ts               # TypeScript interfaces matching API responses
├── utils/
│   └── jwt.ts                 # JWT payload decoding (base64)
└── tests/
    ├── unit/                  # Component and logic unit tests
    └── property/              # Property-based tests
```

### Data Flow

1. **Authentication**: User enters JWT → stored in localStorage → decoded for role → Axios interceptor attaches to all requests
2. **Menu browsing**: Page mount → GET /menu → render products with variations → user clicks "Add" → item added to Cart Context
3. **Checkout**: User clicks "Place Order" → POST /orders with cart items → on success: clear cart, redirect to orders → on failure: show error notification
4. **Order viewing**: Navigate to orders → display list (client maintains order IDs from creation) → click order → GET /orders/{id} → show details
5. **Manager flow**: Navigate to manager panel → display orders with status → click "Advance" → PATCH /orders/{id}/status → update UI on success

## Components and Interfaces

### API Client (`api/client.ts`)

```typescript
import axios, { AxiosInstance } from 'axios';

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
  apiClient.get('/menu').then(r => r.data);

export const createOrder = (items: OrderItemRequest[]): Promise<OrderResponse> =>
  apiClient.post('/orders', { items }).then(r => r.data);

export const getOrder = (id: string): Promise<OrderResponse> =>
  apiClient.get(`/orders/${id}`).then(r => r.data);

export const advanceOrderStatus = (id: string): Promise<OrderResponse> =>
  apiClient.patch(`/orders/${id}/status`).then(r => r.data);
```

### Auth Context (`contexts/AuthContext.tsx`)

```typescript
interface AuthState {
  token: string | null;
  role: 'customer' | 'manager' | null;
  isAuthenticated: boolean;
}

interface AuthContextValue extends AuthState {
  login: (token: string) => void;
  logout: () => void;
}
```

**Behavior:**
- On mount: check localStorage for existing token, decode role
- `login(token)`: store in localStorage, decode payload, set role
- `logout()`: remove from localStorage, clear state, redirect to /login

### Cart Context (`contexts/CartContext.tsx`)

```typescript
interface CartItem {
  product: string;
  variation: string;
  price: number;
}

interface CartState {
  items: CartItem[];
  totalPrice: number;
  itemCount: number;
}

interface CartContextValue extends CartState {
  addItem: (item: CartItem) => void;
  removeItem: (index: number) => void;
  clearCart: () => void;
}
```

**Behavior:**
- `addItem`: appends to items array, recalculates total
- `removeItem`: removes by index, recalculates total
- `clearCart`: empties array, resets total to 0
- `totalPrice`: always equals sum of all item prices (invariant)

### Page Components

| Page | Route | Role Required | Key Behavior |
|------|-------|---------------|--------------|
| LoginPage | `/login` | None | Token input, submit, redirect to /menu |
| MenuPage | `/menu` | customer+ | Fetch menu, display products, add to cart |
| CartPage | `/cart` | customer+ | Show cart items, total, place order button |
| OrdersPage | `/orders` | customer+ | List orders, view details |
| ManagerPage | `/manager` | manager | List orders, advance status buttons |

### AuthGuard Component

Wraps protected routes. If no valid token exists, redirects to `/login`. If user is customer trying to access `/manager`, redirects to `/menu`.

### Notification System

A context-based notification system that supports:
- Success messages (auto-dismiss after 3 seconds)
- Error messages (persist until manually dismissed)
- Positioned as toast notifications (top-right)

## Data Models

### TypeScript Interfaces (matching API responses)

```typescript
// Menu types
interface Variation {
  name: string;
  price_change: number;
}

interface MenuProduct {
  product: string;
  base_price: number;
  variations: Variation[];
}

// Order types
interface OrderItemRequest {
  product: string;
  variation: string;
}

interface OrderItemResponse {
  product: string;
  variation: string;
  price: number;
}

interface OrderResponse {
  id: string;
  items: OrderItemResponse[];
  total_price: number;
  status: 'waiting' | 'preparation' | 'ready' | 'delivered';
  created_at: string;
}

// Error type
interface ApiError {
  error: string;
}

// Cart types (client-side only)
interface CartItem {
  product: string;
  variation: string;
  price: number;  // Computed: base_price + price_change
}

// Auth types (client-side only)
interface JwtPayload {
  role: 'customer' | 'manager';
  exp?: number;
  [key: string]: unknown;
}
```

### State Shape

```typescript
// Auth state (persisted in localStorage)
{
  token: string | null,       // Raw JWT string
  role: 'customer' | 'manager' | null  // Decoded from token payload
}

// Cart state (in-memory, lost on refresh)
{
  items: CartItem[],          // Ordered list of items added
  totalPrice: number,         // Sum of all item prices
  itemCount: number           // items.length
}
```

