import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, act } from '@testing-library/react';
import { AuthProvider, AuthContext, type AuthContextValue } from '../../contexts/AuthContext';
import { useContext } from 'react';

// Helper to create a valid JWT-like token from a payload object
function createToken(payload: object): string {
  const header = btoa(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const body = btoa(JSON.stringify(payload));
  const signature = 'fake-signature';
  return `${header}.${body}.${signature}`;
}

// Test component that exposes context values
function TestConsumer({ onRender }: { onRender: (value: AuthContextValue) => void }) {
  const context = useContext(AuthContext);
  if (context) {
    onRender(context);
  }
  return (
    <div>
      <span data-testid="authenticated">{String(context?.isAuthenticated)}</span>
      <span data-testid="role">{context?.role ?? 'null'}</span>
      <span data-testid="token">{context?.token ?? 'null'}</span>
    </div>
  );
}

describe('AuthContext', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('provides default unauthenticated state when no token in localStorage', () => {
    render(
      <AuthProvider>
        <TestConsumer onRender={() => {}} />
      </AuthProvider>
    );

    expect(screen.getByTestId('authenticated').textContent).toBe('false');
    expect(screen.getByTestId('role').textContent).toBe('null');
    expect(screen.getByTestId('token').textContent).toBe('null');
  });

  it('restores session from localStorage on mount with valid token', () => {
    const token = createToken({ role: 'customer', exp: 9999999999 });
    localStorage.setItem('jwt_token', token);

    render(
      <AuthProvider>
        <TestConsumer onRender={() => {}} />
      </AuthProvider>
    );

    expect(screen.getByTestId('authenticated').textContent).toBe('true');
    expect(screen.getByTestId('role').textContent).toBe('customer');
    expect(screen.getByTestId('token').textContent).toBe(token);
  });

  it('clears invalid token from localStorage on mount', () => {
    localStorage.setItem('jwt_token', 'invalid-token');

    render(
      <AuthProvider>
        <TestConsumer onRender={() => {}} />
      </AuthProvider>
    );

    expect(screen.getByTestId('authenticated').textContent).toBe('false');
    expect(screen.getByTestId('role').textContent).toBe('null');
    expect(localStorage.getItem('jwt_token')).toBeNull();
  });

  it('login stores token in localStorage and updates state', () => {
    const token = createToken({ role: 'manager', exp: 9999999999 });
    let contextValue: AuthContextValue | null = null;

    render(
      <AuthProvider>
        <TestConsumer onRender={(value) => { contextValue = value; }} />
      </AuthProvider>
    );

    act(() => {
      contextValue!.login(token);
    });

    expect(screen.getByTestId('authenticated').textContent).toBe('true');
    expect(screen.getByTestId('role').textContent).toBe('manager');
    expect(screen.getByTestId('token').textContent).toBe(token);
    expect(localStorage.getItem('jwt_token')).toBe(token);
  });

  it('logout clears localStorage and resets state', () => {
    const token = createToken({ role: 'customer', exp: 9999999999 });
    localStorage.setItem('jwt_token', token);
    let contextValue: AuthContextValue | null = null;

    render(
      <AuthProvider>
        <TestConsumer onRender={(value) => { contextValue = value; }} />
      </AuthProvider>
    );

    // Verify initially authenticated
    expect(screen.getByTestId('authenticated').textContent).toBe('true');

    act(() => {
      contextValue!.logout();
    });

    expect(screen.getByTestId('authenticated').textContent).toBe('false');
    expect(screen.getByTestId('role').textContent).toBe('null');
    expect(screen.getByTestId('token').textContent).toBe('null');
    expect(localStorage.getItem('jwt_token')).toBeNull();
  });

  it('login with invalid token does not update state', () => {
    let contextValue: AuthContextValue | null = null;

    render(
      <AuthProvider>
        <TestConsumer onRender={(value) => { contextValue = value; }} />
      </AuthProvider>
    );

    act(() => {
      contextValue!.login('not-a-valid-jwt');
    });

    expect(screen.getByTestId('authenticated').textContent).toBe('false');
    expect(screen.getByTestId('role').textContent).toBe('null');
    expect(localStorage.getItem('jwt_token')).toBeNull();
  });

  it('login correctly decodes customer role', () => {
    const token = createToken({ role: 'customer' });
    let contextValue: AuthContextValue | null = null;

    render(
      <AuthProvider>
        <TestConsumer onRender={(value) => { contextValue = value; }} />
      </AuthProvider>
    );

    act(() => {
      contextValue!.login(token);
    });

    expect(screen.getByTestId('role').textContent).toBe('customer');
  });

  it('login correctly decodes manager role', () => {
    const token = createToken({ role: 'manager' });
    let contextValue: AuthContextValue | null = null;

    render(
      <AuthProvider>
        <TestConsumer onRender={(value) => { contextValue = value; }} />
      </AuthProvider>
    );

    act(() => {
      contextValue!.login(token);
    });

    expect(screen.getByTestId('role').textContent).toBe('manager');
  });
});
