import { useState, useEffect, useCallback } from 'react';
import { getOrder, advanceOrderStatus } from '../api/client';
import { useNotification } from '../hooks/useNotification';
import { LoadingSpinner } from '../components/LoadingSpinner';
import type { AxiosError } from 'axios';
import type { ApiError, OrderResponse } from '../types';
import styles from './ManagerPage.module.css';

interface StoredOrderSummary {
  id: string;
  status: OrderResponse['status'];
  total_price: number;
  created_at: string;
}

const ORDERS_STORAGE_KEY = 'coffee_shop_orders';

const STATUS_SEQUENCE: OrderResponse['status'][] = [
  'waiting',
  'preparation',
  'ready',
  'delivered',
];

function getStoredOrders(): StoredOrderSummary[] {
  try {
    const raw = localStorage.getItem(ORDERS_STORAGE_KEY);
    if (!raw) return [];
    return JSON.parse(raw) as StoredOrderSummary[];
  } catch {
    return [];
  }
}

function updateStoredOrderStatus(id: string, status: OrderResponse['status']): void {
  const orders = getStoredOrders();
  const index = orders.findIndex((o) => o.id === id);
  if (index !== -1) {
    orders[index].status = status;
    localStorage.setItem(ORDERS_STORAGE_KEY, JSON.stringify(orders));
  }
}

function formatPrice(price: number): string {
  return `$${price.toFixed(2)}`;
}

function formatDate(dateStr: string): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function getStatusStepClass(step: OrderResponse['status']): string {
  switch (step) {
    case 'waiting':
      return styles.statusStepWaiting;
    case 'preparation':
      return styles.statusStepPreparation;
    case 'ready':
      return styles.statusStepReady;
    case 'delivered':
      return styles.statusStepDelivered;
    default:
      return '';
  }
}

function StatusProgression({ currentStatus }: { currentStatus: OrderResponse['status'] }) {
  const currentIndex = STATUS_SEQUENCE.indexOf(currentStatus);

  return (
    <div className={styles.statusProgression} aria-label="Order status progression">
      {STATUS_SEQUENCE.map((step, index) => {
        const isActive = index === currentIndex;
        const isCompleted = index < currentIndex;

        const classNames = [
          styles.statusStep,
          getStatusStepClass(step),
          isActive ? styles.statusStepActive : '',
          isCompleted ? styles.statusStepCompleted : '',
        ]
          .filter(Boolean)
          .join(' ');

        return (
          <span key={step} style={{ display: 'contents' }}>
            {index > 0 && <span className={styles.statusArrow}>→</span>}
            <span
              className={classNames}
              aria-current={isActive ? 'step' : undefined}
            >
              {step}
            </span>
          </span>
        );
      })}
    </div>
  );
}

export function ManagerPage() {
  const { showError } = useNotification();
  const [orders, setOrders] = useState<StoredOrderSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [advancingIds, setAdvancingIds] = useState<Set<string>>(new Set());

  const fetchAllOrders = useCallback(async () => {
    const stored = getStoredOrders();
    if (stored.length === 0) {
      setOrders([]);
      setLoading(false);
      return;
    }

    try {
      const results = await Promise.allSettled(
        stored.map((o) => getOrder(o.id))
      );

      const updatedOrders: StoredOrderSummary[] = [];
      for (let i = 0; i < results.length; i++) {
        const result = results[i];
        if (result.status === 'fulfilled') {
          const order = result.value;
          updatedOrders.push({
            id: order.id,
            status: order.status,
            total_price: order.total_price,
            created_at: order.created_at,
          });
        } else {
          // Keep the stored version if fetch fails (e.g., 404)
          updatedOrders.push(stored[i]);
        }
      }

      // Update localStorage with fresh data
      localStorage.setItem(ORDERS_STORAGE_KEY, JSON.stringify(updatedOrders));
      setOrders(updatedOrders);
    } catch {
      // Fallback to stored orders if something unexpected happens
      setOrders(stored);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAllOrders();
  }, [fetchAllOrders]);

  const handleAdvanceStatus = useCallback(
    async (orderId: string) => {
      setAdvancingIds((prev) => new Set(prev).add(orderId));

      try {
        const updated = await advanceOrderStatus(orderId);
        // Update local state
        setOrders((prev) =>
          prev.map((o) =>
            o.id === orderId ? { ...o, status: updated.status } : o
          )
        );
        // Update localStorage
        updateStoredOrderStatus(orderId, updated.status);
      } catch (err: unknown) {
        const axiosError = err as AxiosError<ApiError>;
        const message =
          axiosError.response?.data?.error || 'Failed to advance order status.';
        showError(message);
      } finally {
        setAdvancingIds((prev) => {
          const next = new Set(prev);
          next.delete(orderId);
          return next;
        });
      }
    },
    [showError]
  );

  if (loading) {
    return (
      <div className={styles.container}>
        <h1 className={styles.title}>Manager Panel</h1>
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <h1 className={styles.title}>Manager Panel</h1>

      {orders.length === 0 ? (
        <p className={styles.emptyMessage}>No orders to manage.</p>
      ) : (
        <div className={styles.ordersList}>
          {orders.map((order) => (
            <div key={order.id} className={styles.orderCard}>
              <div className={styles.orderHeader}>
                <div className={styles.orderInfo}>
                  <span className={styles.orderId}>Order #{order.id}</span>
                  <span className={styles.orderDate}>
                    {formatDate(order.created_at)}
                  </span>
                </div>
                <span className={styles.orderPrice}>
                  {formatPrice(order.total_price)}
                </span>
              </div>

              <StatusProgression currentStatus={order.status} />

              {order.status !== 'delivered' && (
                <div className={styles.orderActions}>
                  <button
                    className={styles.advanceButton}
                    onClick={() => handleAdvanceStatus(order.id)}
                    disabled={advancingIds.has(order.id)}
                    aria-label={`Advance status for order ${order.id}`}
                  >
                    {advancingIds.has(order.id)
                      ? 'Advancing...'
                      : 'Advance Status'}
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
