import { renderHook, act } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import type { ReactNode } from 'react';
import { CartProvider } from '../../contexts/CartContext';
import { useCart } from '../../hooks/useCart';
import type { CartItem } from '../../types';

function wrapper({ children }: { children: ReactNode }) {
  return <CartProvider>{children}</CartProvider>;
}

const espresso: CartItem = { product: 'Espresso', variation: 'Single', price: 3.5 };
const latte: CartItem = { product: 'Latte', variation: 'Large', price: 5.0 };
const cappuccino: CartItem = { product: 'Cappuccino', variation: 'Medium', price: 4.25 };

describe('CartContext', () => {
  it('starts with empty cart', () => {
    const { result } = renderHook(() => useCart(), { wrapper });

    expect(result.current.items).toEqual([]);
    expect(result.current.totalPrice).toBe(0);
    expect(result.current.itemCount).toBe(0);
  });

  it('addItem appends item and recalculates total', () => {
    const { result } = renderHook(() => useCart(), { wrapper });

    act(() => {
      result.current.addItem(espresso);
    });

    expect(result.current.items).toEqual([espresso]);
    expect(result.current.totalPrice).toBe(3.5);
    expect(result.current.itemCount).toBe(1);
  });

  it('addItem supports multiple items', () => {
    const { result } = renderHook(() => useCart(), { wrapper });

    act(() => {
      result.current.addItem(espresso);
      result.current.addItem(latte);
      result.current.addItem(cappuccino);
    });

    expect(result.current.items).toHaveLength(3);
    expect(result.current.totalPrice).toBe(3.5 + 5.0 + 4.25);
    expect(result.current.itemCount).toBe(3);
  });

  it('removeItem removes by index and recalculates total', () => {
    const { result } = renderHook(() => useCart(), { wrapper });

    act(() => {
      result.current.addItem(espresso);
      result.current.addItem(latte);
      result.current.addItem(cappuccino);
    });

    act(() => {
      result.current.removeItem(1); // remove latte
    });

    expect(result.current.items).toEqual([espresso, cappuccino]);
    expect(result.current.totalPrice).toBe(3.5 + 4.25);
    expect(result.current.itemCount).toBe(2);
  });

  it('clearCart empties items and resets total to 0', () => {
    const { result } = renderHook(() => useCart(), { wrapper });

    act(() => {
      result.current.addItem(espresso);
      result.current.addItem(latte);
    });

    act(() => {
      result.current.clearCart();
    });

    expect(result.current.items).toEqual([]);
    expect(result.current.totalPrice).toBe(0);
    expect(result.current.itemCount).toBe(0);
  });

  it('totalPrice always equals sum of item prices', () => {
    const { result } = renderHook(() => useCart(), { wrapper });

    act(() => {
      result.current.addItem(espresso);
      result.current.addItem(latte);
    });

    const expectedTotal = result.current.items.reduce((sum, item) => sum + item.price, 0);
    expect(result.current.totalPrice).toBe(expectedTotal);

    act(() => {
      result.current.removeItem(0);
    });

    const expectedAfterRemove = result.current.items.reduce((sum, item) => sum + item.price, 0);
    expect(result.current.totalPrice).toBe(expectedAfterRemove);
  });

  it('throws error when useCart is used outside CartProvider', () => {
    expect(() => {
      renderHook(() => useCart());
    }).toThrow('useCart must be used within a CartProvider');
  });
});
