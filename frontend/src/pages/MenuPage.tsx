import { useState, useEffect } from 'react';
import type { MenuProduct } from '../types';
import { fetchMenu } from '../api/client';
import { useCart } from '../hooks/useCart';
import { useNotification } from '../hooks/useNotification';
import { LoadingSpinner } from '../components/LoadingSpinner';
import styles from './MenuPage.module.css';

function formatPrice(price: number): string {
  return `$${price.toFixed(2)}`;
}

function formatPriceChange(priceChange: number): string {
  if (priceChange >= 0) {
    return `+$${priceChange.toFixed(2)}`;
  }
  return `-$${Math.abs(priceChange).toFixed(2)}`;
}

export function MenuPage() {
  const [products, setProducts] = useState<MenuProduct[]>([]);
  const [loading, setLoading] = useState(true);
  const { addItem } = useCart();
  const { showError } = useNotification();

  useEffect(() => {
    let cancelled = false;

    async function loadMenu() {
      try {
        const data = await fetchMenu();
        if (!cancelled) {
          setProducts(data);
        }
      } catch {
        if (!cancelled) {
          showError('Failed to load menu. Please try again later.');
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadMenu();

    return () => {
      cancelled = true;
    };
  }, [showError]);

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className={styles.container}>
      <h1 className={styles.title}>Menu</h1>
      {products.length === 0 ? (
        <p className={styles.emptyMessage}>No products available.</p>
      ) : (
        <div className={styles.productGrid}>
          {products.map((product) => (
            <div key={product.product} className={styles.productCard}>
              <div className={styles.productHeader}>
                <h2 className={styles.productName}>{product.product}</h2>
                <span className={styles.basePrice}>
                  Base: {formatPrice(product.base_price)}
                </span>
              </div>
              <div className={styles.variationsList}>
                {product.variations.map((variation) => {
                  const finalPrice = product.base_price + variation.price_change;
                  return (
                    <div key={variation.name} className={styles.variationRow}>
                      <div className={styles.variationInfo}>
                        <span className={styles.variationName}>
                          {variation.name}
                        </span>
                        <div className={styles.variationPricing}>
                          <span className={styles.priceChange}>
                            {formatPriceChange(variation.price_change)}
                          </span>
                          <span className={styles.finalPrice}>
                            {formatPrice(finalPrice)}
                          </span>
                        </div>
                      </div>
                      <button
                        className={styles.addButton}
                        onClick={() =>
                          addItem({
                            product: product.product,
                            variation: variation.name,
                            price: finalPrice,
                          })
                        }
                      >
                        Add to Cart
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
