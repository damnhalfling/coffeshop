import { useState, useEffect, useCallback } from 'react';
import { getOrder } from '../api/client';
import { useNotification } from '../hooks/useNotification';
import { LoadingSpinner } from '../components/LoadingSpinner';
import type { AxiosError } from 'axios';
import type { ApiError, OrderResponse } from '../types';
import styles from './OrdersPage.module.css';

interface StoredOrderSummary {
  id: string;
  status: OrderResponse['status'];
  total_price: number;
  created_at: string;
}

const ORDERS_STORAGE_KEY = 'coffee_shop_orders';

function getStoredOrders(): StoredOrderSummary[] {
  try {
    const raw = localStorage.getItem(ORDERS_STORAGE_KEY);
    if (!raw) return [];
    return JSON.parse(raw) as StoredOrderSummary[];
  } catch {
    return [];
  }
}

export function saveOrderToStorage(order: OrderResponse): void {
  const orders = getStoredOrders();
  const exists = orders.some((o) => o.id === order.id);
  if (!exists) {
    orders.unshift({
      id: order.id,
      status: order.status,
      total_price: order.total_price,
      created_at: order.created_at,
    });
    localStorage.setItem(ORDERS_STORAGE_KEY, JSON.stringify(orders));
  }
}

function updateStoredOrder(order: OrderResponse): void {
  const orders = getStoredOrders();
  const index = orders.findIndex((o) => o.id === order.id);
  if (index !== -1) {
    orders[index] = {
      id: order.id,
      status: order.status,
      total_price: order.total_price,
      created_at: order.created_at,
    };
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

function getStatusClass(status: OrderResponse['status']): string {
  switch (status) {
    case 'waiting':
      return styles.statusWaiting;
    case 'preparation':
      return styles.statusPreparation;
    case 'ready':
      return styles.statusReady;
    case 'delivered':
      return styles.statusDelivered;
    default:
      return '';
  }
}

export function OrdersPage() {
  const { showError } = useNotification();
  const [orders, setOrders] = useState<StoredOrderSummary[]>([]);
  const [selectedOrderId, setSelectedOrderId] = useState<string | null>(null);
  const [orderDetail, setOrderDetail] = useState<OrderResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [notFound, setNotFound] = useState(false);

  useEffect(() => {
    setOrders(getStoredOrders());
  }, []);

  const fetchOrderDetail = useCallback(
    async (id: string) => {
      setLoading(true);
      setNotFound(false);
      setOrderDetail(null);
      setSelectedOrderId(id);

      try {
        const detail = await getOrder(id);
        setOrderDetail(detail);
        updateStoredOrder(detail);
        setOrders(getStoredOrders());
      } catch (err: unknown) {
        const axiosError = err as AxiosError<ApiError>;
        if (axiosError.response?.status === 404) {
          setNotFound(true);
        } else {
          const message =
            axiosError.response?.data?.error || 'Failed to fetch order details.';
          showError(message);
        }
      } finally {
        setLoading(false);
      }
    },
    [showError]
  );

  function handleCloseDetail() {
    setSelectedOrderId(null);
    setOrderDetail(null);
    setNotFound(false);
  }

  return (
    <div className={styles.container}>
      <h1 className={styles.title}>Orders</h1>

      {orders.length === 0 ? (
        <p className={styles.emptyMessage}>No orders yet. Place an order from the menu!</p>
      ) : (
        <div className={styles.ordersList}>
          {orders.map((order) => (
            <div
              key={order.id}
              className={`${styles.orderCard} ${selectedOrderId === order.id ? styles.orderCardActive : ''}`}
              onClick={() => fetchOrderDetail(order.id)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault();
                  fetchOrderDetail(order.id);
                }
              }}
              role="button"
              tabIndex={0}
              aria-label={`View order ${order.id}`}
            >
              <div className={styles.orderInfo}>
                <span className={styles.orderId}>Order #{order.id}</span>
                <span className={styles.orderDate}>{formatDate(order.created_at)}</span>
              </div>
              <div className={styles.orderMeta}>
                <span className={styles.orderPrice}>{formatPrice(order.total_price)}</span>
                <span className={`${styles.statusBadge} ${getStatusClass(order.status)}`}>
                  <span className={styles.statusDot} />
                  {order.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {loading && <LoadingSpinner />}

      {notFound && (
        <p className={styles.notFoundMessage}>Order not found. It may have been removed.</p>
      )}

      {orderDetail && !loading && (
        <div className={styles.detailSection}>
          <div className={styles.detailHeader}>
            <h2 className={styles.detailTitle}>Order #{orderDetail.id}</h2>
            <span className={`${styles.statusBadge} ${getStatusClass(orderDetail.status)}`}>
              <span className={styles.statusDot} />
              {orderDetail.status}
            </span>
            <button
              className={styles.closeButton}
              onClick={handleCloseDetail}
              aria-label="Close order details"
            >
              Close
            </button>
          </div>
          <div className={styles.detailItems}>
            {orderDetail.items.map((item, index) => (
              <div key={index} className={styles.detailItem}>
                <div>
                  <span className={styles.detailItemName}>{item.product}</span>
                  <span className={styles.detailItemVariation}>({item.variation})</span>
                </div>
                <span className={styles.detailItemPrice}>{formatPrice(item.price)}</span>
              </div>
            ))}
          </div>
          <div className={styles.detailFooter}>
            <span className={styles.detailTotal}>Total: {formatPrice(orderDetail.total_price)}</span>
            <span className={styles.orderDate}>{formatDate(orderDetail.created_at)}</span>
          </div>
        </div>
      )}
    </div>
  );
}
