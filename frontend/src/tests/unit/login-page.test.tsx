import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AuthProvider } from '../../contexts/AuthContext';
import { LoginPage } from '../../pages/LoginPage';

// Helper to create a valid JWT-like token from a payload object
function createToken(payload: object): string {
  const header = btoa(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const body = btoa(JSON.stringify(payload));
  const signature = 'fake-signature';
  return `${header}.${body}.${signature}`;
}

function renderLoginPage() {
  return render(
    <MemoryRouter initialEntries={['/login']}>
      <AuthProvider>
        <LoginPage />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe('LoginPage', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('renders the login form with token input and submit button', () => {
    renderLoginPage();

    expect(screen.getByLabelText(/jwt token/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /login/i })).toBeInTheDocument();
    expect(screen.getByText(/coffee shop/i)).toBeInTheDocument();
  });

  it('shows error when submitting empty token', () => {
    renderLoginPage();

    fireEvent.click(screen.getByRole('button', { name: /login/i }));

    expect(screen.getByRole('alert')).toHaveTextContent('Please enter a token.');
  });

  it('shows error when submitting whitespace-only token', () => {
    renderLoginPage();

    fireEvent.change(screen.getByLabelText(/jwt token/i), {
      target: { value: '   ' },
    });
    fireEvent.click(screen.getByRole('button', { name: /login/i }));

    expect(screen.getByRole('alert')).toHaveTextContent('Please enter a token.');
  });

  it('shows error when submitting malformed token', () => {
    renderLoginPage();

    fireEvent.change(screen.getByLabelText(/jwt token/i), {
      target: { value: 'not-a-valid-jwt' },
    });
    fireEvent.click(screen.getByRole('button', { name: /login/i }));

    expect(screen.getByRole('alert')).toHaveTextContent('Invalid token. Unable to decode payload.');
  });

  it('shows error when token has invalid role', () => {
    const token = createToken({ role: 'admin' }); // invalid role
    renderLoginPage();

    fireEvent.change(screen.getByLabelText(/jwt token/i), {
      target: { value: token },
    });
    fireEvent.click(screen.getByRole('button', { name: /login/i }));

    expect(screen.getByRole('alert')).toHaveTextContent('Invalid token. Unable to decode payload.');
  });

  it('logs in successfully with valid customer token', () => {
    const token = createToken({ role: 'customer', exp: 9999999999 });
    renderLoginPage();

    fireEvent.change(screen.getByLabelText(/jwt token/i), {
      target: { value: token },
    });
    fireEvent.click(screen.getByRole('button', { name: /login/i }));

    // After successful login, token should be stored
    expect(localStorage.getItem('jwt_token')).toBe(token);
  });

  it('logs in successfully with valid manager token', () => {
    const token = createToken({ role: 'manager', exp: 9999999999 });
    renderLoginPage();

    fireEvent.change(screen.getByLabelText(/jwt token/i), {
      target: { value: token },
    });
    fireEvent.click(screen.getByRole('button', { name: /login/i }));

    // After successful login, token should be stored
    expect(localStorage.getItem('jwt_token')).toBe(token);
  });

  it('clears error when user submits again', () => {
    renderLoginPage();

    // First submit with empty token
    fireEvent.click(screen.getByRole('button', { name: /login/i }));
    expect(screen.getByRole('alert')).toBeInTheDocument();

    // Enter a valid token and submit
    const token = createToken({ role: 'customer' });
    fireEvent.change(screen.getByLabelText(/jwt token/i), {
      target: { value: token },
    });
    fireEvent.click(screen.getByRole('button', { name: /login/i }));

    // Error should be cleared
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });
});
