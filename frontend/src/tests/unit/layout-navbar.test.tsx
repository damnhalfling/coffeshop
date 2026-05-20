import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { AuthContext, type AuthContextValue } from '../../contexts/AuthContext';
import { CartContext, type CartContextValue } from '../../contexts/CartContext';
import { Layout } from '../../components/Layout';

function createAuthContextValue(overrides: Partial<AuthContextValue> = {}): AuthContextValue {
  return {
    token: 'fake-token',
    role: 'customer',
    isAuthenticated: true,
    login: () => {},
    logout: () => {},
    ...overrides,
  };
}

function createCartContextValue(overrides: Partial<CartContextValue> = {}): CartContextValue {
  return {
    items: [],
    totalPrice: 0,
    itemCount: 0,
    addItem: () => {},
    removeItem: () => {},
    clearCart: () => {},
    ...overrides,
  };
}

function renderLayout(
  authValue: AuthContextValue,
  cartValue: CartContextValue,
  initialRoute = '/menu',
) {
  return render(
    <AuthContext.Provider value={authValue}>
      <CartContext.Provider value={cartValue}>
        <MemoryRouter initialEntries={[initialRoute]}>
          <Routes>
            <Route element={<Layout />}>
              <Route path="/menu" element={<div data-testid="menu-page">Menu</div>} />
              <Route path="/cart" element={<div data-testid="cart-page">Cart</div>} />
              <Route path="/orders" element={<div data-testid="orders-page">Orders</div>} />
              <Route path="/manager" element={<div data-testid="manager-page">Manager</div>} />
            </Route>
          </Routes>
        </MemoryRouter>
      </CartContext.Provider>
    </AuthContext.Provider>
  );
}

describe('Layout', () => {
  it('renders the Navbar and page content via Outlet', () => {
    const auth = createAuthContextValue();
    const cart = createCartContextValue();
    renderLayout(auth, cart, '/menu');

    expect(screen.getByRole('navigation')).toBeInTheDocument();
    expect(screen.getByTestId('menu-page')).toBeInTheDocument();
  });
});

describe('Navbar', () => {
  it('renders navigation links: Cardápio, Carrinho, Pedidos', () => {
    const auth = createAuthContextValue();
    const cart = createCartContextValue();
    renderLayout(auth, cart);

    expect(screen.getByRole('link', { name: /cardápio/i })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /carrinho/i })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /pedidos/i })).toBeInTheDocument();
  });

  it('does not show Manager link for customer role', () => {
    const auth = createAuthContextValue({ role: 'customer' });
    const cart = createCartContextValue();
    renderLayout(auth, cart);

    expect(screen.queryByRole('link', { name: /manager/i })).not.toBeInTheDocument();
  });

  it('shows Manager link for manager role', () => {
    const auth = createAuthContextValue({ role: 'manager' });
    const cart = createCartContextValue();
    renderLayout(auth, cart);

    expect(screen.getByRole('link', { name: /manager/i })).toBeInTheDocument();
  });

  it('displays cart item count badge when items exist', () => {
    const auth = createAuthContextValue();
    const cart = createCartContextValue({ itemCount: 3 });
    renderLayout(auth, cart);

    expect(screen.getByText('3')).toBeInTheDocument();
  });

  it('does not display cart badge when cart is empty', () => {
    const auth = createAuthContextValue();
    const cart = createCartContextValue({ itemCount: 0 });
    renderLayout(auth, cart);

    expect(screen.queryByLabelText(/itens no carrinho/i)).not.toBeInTheDocument();
  });

  it('highlights the active route link', () => {
    const auth = createAuthContextValue();
    const cart = createCartContextValue();
    renderLayout(auth, cart, '/menu');

    const menuLink = screen.getByRole('link', { name: /cardápio/i });
    expect(menuLink.className).toMatch(/linkActive/);

    const ordersLink = screen.getByRole('link', { name: /pedidos/i });
    expect(ordersLink.className).not.toMatch(/linkActive/);
  });

  it('calls logout when Sair button is clicked', async () => {
    const user = userEvent.setup();
    const logoutFn = vi.fn();
    const auth = createAuthContextValue({ logout: logoutFn });
    const cart = createCartContextValue();
    renderLayout(auth, cart);

    await user.click(screen.getByRole('button', { name: /sair/i }));
    expect(logoutFn).toHaveBeenCalledOnce();
  });

  it('navigates to cart page when Carrinho link is clicked', async () => {
    const user = userEvent.setup();
    const auth = createAuthContextValue();
    const cart = createCartContextValue();
    renderLayout(auth, cart, '/menu');

    await user.click(screen.getByRole('link', { name: /carrinho/i }));
    expect(screen.getByTestId('cart-page')).toBeInTheDocument();
  });
});
