import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { AuthContext, type AuthContextValue } from '../../contexts/AuthContext';
import { AuthGuard } from '../../components/AuthGuard';

function createAuthContextValue(overrides: Partial<AuthContextValue> = {}): AuthContextValue {
  return {
    token: null,
    role: null,
    isAuthenticated: false,
    login: () => {},
    logout: () => {},
    ...overrides,
  };
}

function renderWithAuth(
  authValue: AuthContextValue,
  initialRoute: string,
) {
  return render(
    <AuthContext.Provider value={authValue}>
      <MemoryRouter initialEntries={[initialRoute]}>
        <Routes>
          <Route path="/login" element={<div data-testid="login-page">Login</div>} />
          <Route path="/menu" element={<div data-testid="menu-page">Menu</div>} />
          <Route element={<AuthGuard />}>
            <Route path="/protected" element={<div data-testid="protected-page">Protected</div>} />
            <Route path="/manager" element={<div data-testid="manager-page">Manager</div>} />
            <Route path="/manager/orders" element={<div data-testid="manager-orders">Manager Orders</div>} />
          </Route>
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>
  );
}

describe('AuthGuard', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('redirects to /login when user is not authenticated', () => {
    const authValue = createAuthContextValue({ isAuthenticated: false });
    renderWithAuth(authValue, '/protected');

    expect(screen.getByTestId('login-page')).toBeInTheDocument();
    expect(screen.queryByTestId('protected-page')).not.toBeInTheDocument();
  });

  it('allows authenticated customer to access non-manager routes', () => {
    const authValue = createAuthContextValue({
      isAuthenticated: true,
      role: 'customer',
      token: 'fake-token',
    });
    renderWithAuth(authValue, '/protected');

    expect(screen.getByTestId('protected-page')).toBeInTheDocument();
  });

  it('redirects customer away from /manager to /menu', () => {
    const authValue = createAuthContextValue({
      isAuthenticated: true,
      role: 'customer',
      token: 'fake-token',
    });
    renderWithAuth(authValue, '/manager');

    expect(screen.getByTestId('menu-page')).toBeInTheDocument();
    expect(screen.queryByTestId('manager-page')).not.toBeInTheDocument();
  });

  it('redirects customer away from /manager sub-routes to /menu', () => {
    const authValue = createAuthContextValue({
      isAuthenticated: true,
      role: 'customer',
      token: 'fake-token',
    });
    renderWithAuth(authValue, '/manager/orders');

    expect(screen.getByTestId('menu-page')).toBeInTheDocument();
    expect(screen.queryByTestId('manager-orders')).not.toBeInTheDocument();
  });

  it('allows manager to access /manager route', () => {
    const authValue = createAuthContextValue({
      isAuthenticated: true,
      role: 'manager',
      token: 'fake-token',
    });
    renderWithAuth(authValue, '/manager');

    expect(screen.getByTestId('manager-page')).toBeInTheDocument();
  });

  it('allows manager to access non-manager routes', () => {
    const authValue = createAuthContextValue({
      isAuthenticated: true,
      role: 'manager',
      token: 'fake-token',
    });
    renderWithAuth(authValue, '/protected');

    expect(screen.getByTestId('protected-page')).toBeInTheDocument();
  });
});
