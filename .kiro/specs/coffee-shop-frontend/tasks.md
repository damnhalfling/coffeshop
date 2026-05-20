# Implementation Plan: Coffee Shop Frontend

## Overview

Build a React 18 + TypeScript + Vite single-page application that consumes the existing Coffee Shop API (localhost:8000). The app provides menu browsing, cart management, order placement, and order status management with JWT-based role access (customer/manager). Implementation follows an incremental approach: project setup → types & API layer → contexts → shared components → pages → wiring & integration.

## Tasks

- [x] 1. Initialize project structure and configure tooling
  - [x] 1.1 Scaffold Vite + React + TypeScript project
    - Initialize a new Vite project with the React TypeScript template in a `frontend/` directory
    - Install dependencies: react, react-dom, react-router-dom, axios
    - Install dev dependencies: vitest, @testing-library/react, @testing-library/jest-dom, jsdom, fast-check
    - Configure `vite.config.ts` with dev server proxy to localhost:8000
    - Configure `vitest.config.ts` with jsdom environment and setup file
    - _Requirements: 8.5_

  - [x] 1.2 Create directory structure and base files
    - Create directories: `src/api/`, `src/contexts/`, `src/components/`, `src/pages/`, `src/hooks/`, `src/types/`, `src/utils/`, `src/tests/unit/`, `src/tests/property/`
    - Create `src/main.tsx` entry point rendering `<App />` into root
    - Create placeholder `src/App.tsx` with basic router setup
    - _Requirements: 8.5_

- [x] 2. Define TypeScript types and API client layer
  - [x] 2.1 Create TypeScript interfaces for API data models
    - Create `src/types/index.ts` with interfaces: `Variation`, `MenuProduct`, `OrderItemRequest`, `OrderItemResponse`, `OrderResponse`, `ApiError`, `CartItem`, `JwtPayload`
    - Ensure types match the API response shapes from the backend
    - _Requirements: 2.1, 2.3, 2.4, 4.1, 5.2_

  - [x] 2.2 Implement JWT utility
    - Create `src/utils/jwt.ts` with a `decodeJwtPayload(token: string): JwtPayload` function
    - Decode the base64url-encoded payload segment of the JWT (no verification needed)
    - Handle malformed tokens gracefully by returning null or throwing a descriptive error
    - _Requirements: 1.3_

  - [x] 2.3 Implement Axios API client with interceptors
    - Create `src/api/client.ts` with an Axios instance configured with baseURL `http://localhost:8000`
    - Add request interceptor to attach `Authorization: Bearer {token}` header from localStorage
    - Add response interceptor to handle 401 responses: remove token from localStorage and redirect to `/login`
    - Export API functions: `fetchMenu()`, `createOrder(items)`, `getOrder(id)`, `advanceOrderStatus(id)`
    - _Requirements: 1.6, 1.8, 2.1, 4.1, 5.3, 6.3_

  - [ ]* 2.4 Write unit tests for JWT utility and API client
    - Test `decodeJwtPayload` with valid tokens, malformed tokens, and edge cases
    - Test that request interceptor attaches the Authorization header
    - Test that response interceptor handles 401 correctly
    - _Requirements: 1.3, 1.6, 1.8_

- [x] 3. Implement Auth and Cart contexts
  - [x] 3.1 Implement AuthContext with login/logout
    - Create `src/contexts/AuthContext.tsx` with `AuthProvider` component and `AuthContext`
    - Implement state: `token`, `role`, `isAuthenticated`
    - Implement `login(token)`: store in localStorage, decode role, update state
    - Implement `logout()`: remove from localStorage, clear state
    - On mount: check localStorage for existing token and restore session
    - Create `src/hooks/useAuth.ts` convenience hook
    - _Requirements: 1.2, 1.3, 1.7_

  - [x] 3.2 Implement CartContext with add/remove/clear
    - Create `src/contexts/CartContext.tsx` with `CartProvider` component and `CartContext`
    - Implement state: `items` array, computed `totalPrice`, computed `itemCount`
    - Implement `addItem(item: CartItem)`: append to items, recalculate total
    - Implement `removeItem(index: number)`: remove by index, recalculate total
    - Implement `clearCart()`: empty items, reset total to 0
    - Ensure `totalPrice` always equals sum of all item prices (invariant)
    - Create `src/hooks/useCart.ts` convenience hook
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.7_

  - [ ]* 3.3 Write unit tests for Auth and Cart contexts
    - Test AuthContext login stores token and decodes role correctly
    - Test AuthContext logout clears state and localStorage
    - Test CartContext addItem, removeItem, clearCart operations
    - Test CartContext totalPrice invariant (sum of item prices)
    - _Requirements: 1.2, 1.3, 1.7, 3.1, 3.4, 3.5_

- [x] 4. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Implement shared UI components
  - [x] 5.1 Implement Notification system
    - Create `src/contexts/NotificationContext.tsx` (or integrate into a hook) for managing notifications
    - Create `src/components/Notification.tsx` toast component positioned top-right
    - Support success notifications (auto-dismiss after 3 seconds) and error notifications (persist until dismissed)
    - Create `src/hooks/useNotification.ts` hook exposing `showSuccess(msg)` and `showError(msg)` functions
    - _Requirements: 7.1, 7.4, 7.5_

  - [x] 5.2 Implement AuthGuard component
    - Create `src/components/AuthGuard.tsx` that wraps protected routes
    - Redirect to `/login` if no valid token exists
    - Redirect customers away from `/manager` route to `/menu`
    - Allow managers access to all routes
    - _Requirements: 1.1, 1.4, 1.5_

  - [x] 5.3 Implement Layout and Navbar components
    - Create `src/components/Layout.tsx` with Navbar + `<Outlet />` for nested routes
    - Create `src/components/Navbar.tsx` with links: Cardápio, Carrinho (with item count badge), Pedidos
    - Conditionally show Manager link when role is "manager"
    - Highlight active route link visually
    - Include logout button
    - _Requirements: 8.1, 8.2, 8.3, 3.2, 1.7_

  - [x] 5.4 Implement LoadingSpinner component
    - Create `src/components/LoadingSpinner.tsx` reusable loading indicator
    - Style with CSS Modules
    - _Requirements: 7.3_

- [x] 6. Implement page components
  - [x] 6.1 Implement LoginPage
    - Create `src/pages/LoginPage.tsx` with a form containing a token text input and submit button
    - On submit: call `login(token)` from AuthContext, redirect to `/menu` on success
    - Show error if token is empty or malformed (cannot decode payload)
    - _Requirements: 1.1, 1.2, 1.3_

  - [x] 6.2 Implement MenuPage
    - Create `src/pages/MenuPage.tsx` that fetches menu on mount via `fetchMenu()`
    - Display products in a grid/list with product name and base price
    - Display variations for each product with price change and computed final price
    - Add "Add to Cart" button for each variation that calls `addItem` from CartContext
    - Show LoadingSpinner while fetching, show error notification on failure
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 3.1_

  - [x] 6.3 Implement CartPage
    - Create `src/pages/CartPage.tsx` displaying cart items with product, variation, and price
    - Show total price computed from CartContext
    - Add remove button for each item
    - Add "Place Order" button that calls `createOrder()` with cart items
    - Disable "Place Order" when cart is empty or request is in progress
    - On success: show success notification with order ID, clear cart, redirect to `/orders`
    - On failure: show error notification with API error message
    - Show loading indicator during order submission
    - _Requirements: 3.3, 3.4, 3.5, 3.6, 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_

  - [x] 6.4 Implement OrdersPage
    - Create `src/pages/OrdersPage.tsx` displaying list of orders (stored client-side from creation)
    - Show order ID, status, total price, and creation date for each order
    - On order click: fetch order details via `getOrder(id)` and display items
    - Show visual status indicator differentiated by state (waiting/preparation/ready/delivered)
    - Handle 404 responses with "order not found" message
    - Show loading indicator during fetch
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_

  - [x] 6.5 Implement ManagerPage
    - Create `src/pages/ManagerPage.tsx` displaying orders with current status
    - Show "Advance Status" button for orders not in "delivered" state
    - On button click: call `advanceOrderStatus(id)`, update status in UI on success
    - Hide "Advance Status" button for delivered orders
    - Show error notification on failure (e.g., order already delivered)
    - Display status progression indicator: waiting → preparation → ready → delivered
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7_

  - [ ]* 6.6 Write unit tests for page components
    - Test LoginPage form submission and redirect behavior
    - Test MenuPage renders products and handles loading/error states
    - Test CartPage displays items, calculates total, handles checkout flow
    - Test OrdersPage displays order list and detail view
    - Test ManagerPage advance status button behavior and role guard
    - _Requirements: 1.1, 2.1, 3.3, 4.1, 5.1, 6.1_

- [x] 7. Wire routing, contexts, and responsive layout
  - [x] 7.1 Configure React Router with all routes
    - Update `src/App.tsx` to wrap app with `AuthProvider`, `CartProvider`, `NotificationProvider`
    - Define routes: `/login` (public), `/menu`, `/cart`, `/orders` (customer+), `/manager` (manager only)
    - Wrap protected routes with `AuthGuard`
    - Use `Layout` component as parent route with `<Outlet />`
    - _Requirements: 8.5, 1.1, 1.4, 1.5_

  - [x] 7.2 Add responsive CSS and global styles
    - Create global CSS reset/base styles
    - Add CSS Modules for each component with responsive breakpoints
    - Ensure navigation and pages work on desktop and mobile viewports
    - _Requirements: 8.4_

  - [ ]* 7.3 Write integration tests for routing and auth flow
    - Test unauthenticated user is redirected to login
    - Test customer cannot access manager page
    - Test manager can access all pages
    - Test navigation between pages works without reload
    - _Requirements: 1.1, 1.4, 1.5, 8.5_

- [x] 8. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- The backend API is assumed to be running at localhost:8000 during development
- Cart state is in-memory only (lost on page refresh) as per design decision
- Token input approach is used since the backend has no login endpoint
