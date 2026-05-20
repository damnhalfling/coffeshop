import { useNotification } from '../hooks/useNotification';
import styles from './Notification.module.css';

export function NotificationContainer() {
  const { notifications, dismiss } = useNotification();

  if (notifications.length === 0) {
    return null;
  }

  return (
    <div className={styles.container} aria-live="polite" aria-atomic="false">
      {notifications.map((notification) => (
        <div
          key={notification.id}
          className={`${styles.toast} ${styles[notification.type]}`}
          role="alert"
        >
          <span className={styles.message}>{notification.message}</span>
          {notification.type === 'error' && (
            <button
              className={styles.dismissButton}
              onClick={() => dismiss(notification.id)}
              aria-label="Dismiss notification"
            >
              ×
            </button>
          )}
        </div>
      ))}
    </div>
  );
}
