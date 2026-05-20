import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '../hooks/useCart';
import { useNotification } from '../hooks/useNotification';
import { createOrder } from '../api/client';
import { LoadingSpinner } from '../components/LoadingSpinner';
import { saveOrderToStorage } from './OrdersPage';
import type { AxiosError } from 'axios';
import type { ApiError } from '../types';
import styles from './CartPage.module.css';

function formatPrice(price: number): string {
  return `$${price.toFixed(2)}`;
}

export function CartPage() {
  const { items, totalPrice, removeItem, clearCart } = useCart();
  const { showSuccess, showError } = useNotification();
  const navigate = useNavigate();
  const [submitting, setSubmitting] = useState(false);

  async function handlePlaceOrder() {
    if (items.length === 0 || submitting) return;

    setSubmitting(true);
    try {
      const orderItems = items.map((item) => ({
        product: item.product,
        variation: item.variation,
      }));
      const order = await createOrder(orderItems);
      saveOrderToStorage(order);
      showSuccess(`Order #${order.id} placed successfully!`);
      clearCart();
      navigate('/orders');
    } catch (err: unknown) {
      const axiosError = err as AxiosError<ApiError>;
      const message =
        axiosError.response?.data?.error || 'Failed to place order. Please try again.';
      showError(message);
    } finally {
      setSubmitting(false);
    }
  }

  if (submitting) {
    return <LoadingSpinner />;
  }

  return (
    <div className={styles.container}>
      <h1 className={styles.title}>Cart</h1>
      {items.length === 0 ? (
        <p className={styles.emptyMessage}>Your cart is empty.</p>
      ) : (
        <div className={styles.itemsList}>
          {items.map((item, index) => (
            <div key={index} className={styles.itemRow}>
              <div className={styles.itemInfo}>
                <span className={styles.itemProduct}>{item.product}</span>
                <span className={styles.itemVariation}>{item.variation}</span>
              </div>
              <div className={styles.itemActions}>
                <span className={styles.itemPrice}>{formatPrice(item.price)}</span>
                <button
                  className={styles.removeButton}
                  onClick={() => removeItem(index)}
                  aria-label={`Remove ${item.product} ${item.variation} from cart`}
                >
                  Remove
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
      <div className={styles.footer}>
        <div>
          <span className={styles.totalLabel}>Total: </span>
          <span className={styles.totalPrice}>{formatPrice(totalPrice)}</span>
        </div>
        <button
          className={styles.placeOrderButton}
          onClick={handlePlaceOrder}
          disabled={items.length === 0 || submitting}
        >
          Place Order
        </button>
      </div>
    </div>
  );
}
