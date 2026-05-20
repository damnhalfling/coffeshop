import { createContext, useState, useCallback, type ReactNode } from 'react';
import { decodeJwtPayload } from '../utils/jwt';

const STORAGE_KEY = 'jwt_token';

interface AuthState {
  token: string | null;
  role: 'customer' | 'manager' | null;
  isAuthenticated: boolean;
}

export interface AuthContextValue extends AuthState {
  login: (token: string) => void;
  logout: () => void;
}

export const AuthContext = createContext<AuthContextValue | null>(null);

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [authState, setAuthState] = useState<AuthState>(() => {
    // On mount: check localStorage for existing token and restore session
    const storedToken = localStorage.getItem(STORAGE_KEY);
    if (storedToken) {
      const payload = decodeJwtPayload(storedToken);
      if (payload) {
        return {
          token: storedToken,
          role: payload.role,
          isAuthenticated: true,
        };
      }
      // Token exists but is invalid — clean up
      localStorage.removeItem(STORAGE_KEY);
    }
    return { token: null, role: null, isAuthenticated: false };
  });

  const login = useCallback((token: string) => {
    const payload = decodeJwtPayload(token);
    if (payload) {
      localStorage.setItem(STORAGE_KEY, token);
      setAuthState({
        token,
        role: payload.role,
        isAuthenticated: true,
      });
    }
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem(STORAGE_KEY);
    setAuthState({ token: null, role: null, isAuthenticated: false });
  }, []);

  const contextValue: AuthContextValue = {
    ...authState,
    login,
    logout,
  };

  return (
    <AuthContext.Provider value={contextValue}>
      {children}
    </AuthContext.Provider>
  );
}
