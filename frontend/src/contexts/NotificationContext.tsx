import { createContext, useState, useCallback, type ReactNode } from 'react';

export type NotificationType = 'success' | 'error';

export interface Notification {
  id: number;
  message: string;
  type: NotificationType;
}

export interface NotificationContextValue {
  notifications: Notification[];
  showSuccess: (message: string) => void;
  showError: (message: string) => void;
  dismiss: (id: number) => void;
}

export const NotificationContext = createContext<NotificationContextValue | null>(null);

interface NotificationProviderProps {
  children: ReactNode;
}

let nextId = 0;

export function NotificationProvider({ children }: NotificationProviderProps) {
  const [notifications, setNotifications] = useState<Notification[]>([]);

  const dismiss = useCallback((id: number) => {
    setNotifications((prev) => prev.filter((n) => n.id !== id));
  }, []);

  const showSuccess = useCallback((message: string) => {
    const id = nextId++;
    setNotifications((prev) => [...prev, { id, message, type: 'success' }]);
    // Auto-dismiss after 3 seconds
    setTimeout(() => {
      setNotifications((prev) => prev.filter((n) => n.id !== id));
    }, 3000);
  }, []);

  const showError = useCallback((message: string) => {
    const id = nextId++;
    setNotifications((prev) => [...prev, { id, message, type: 'error' }]);
    // Error notifications persist until manually dismissed
  }, []);

  const contextValue: NotificationContextValue = {
    notifications,
    showSuccess,
    showError,
    dismiss,
  };

  return (
    <NotificationContext.Provider value={contextValue}>
      {children}
    </NotificationContext.Provider>
  );
}
