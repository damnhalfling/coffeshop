import { renderHook, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import type { ReactNode } from 'react';
import { NotificationProvider } from '../../contexts/NotificationContext';
import { useNotification } from '../../hooks/useNotification';

function wrapper({ children }: { children: ReactNode }) {
  return <NotificationProvider>{children}</NotificationProvider>;
}

describe('NotificationContext', () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('starts with no notifications', () => {
    const { result } = renderHook(() => useNotification(), { wrapper });

    expect(result.current.notifications).toEqual([]);
  });

  it('showSuccess adds a success notification', () => {
    const { result } = renderHook(() => useNotification(), { wrapper });

    act(() => {
      result.current.showSuccess('Order placed!');
    });

    expect(result.current.notifications).toHaveLength(1);
    expect(result.current.notifications[0].message).toBe('Order placed!');
    expect(result.current.notifications[0].type).toBe('success');
  });

  it('showError adds an error notification', () => {
    const { result } = renderHook(() => useNotification(), { wrapper });

    act(() => {
      result.current.showError('Something went wrong');
    });

    expect(result.current.notifications).toHaveLength(1);
    expect(result.current.notifications[0].message).toBe('Something went wrong');
    expect(result.current.notifications[0].type).toBe('error');
  });

  it('success notifications auto-dismiss after 3 seconds', () => {
    const { result } = renderHook(() => useNotification(), { wrapper });

    act(() => {
      result.current.showSuccess('Temporary message');
    });

    expect(result.current.notifications).toHaveLength(1);

    act(() => {
      vi.advanceTimersByTime(3000);
    });

    expect(result.current.notifications).toHaveLength(0);
  });

  it('error notifications persist until manually dismissed', () => {
    const { result } = renderHook(() => useNotification(), { wrapper });

    act(() => {
      result.current.showError('Persistent error');
    });

    act(() => {
      vi.advanceTimersByTime(10000);
    });

    expect(result.current.notifications).toHaveLength(1);
    expect(result.current.notifications[0].message).toBe('Persistent error');
  });

  it('dismiss removes a specific notification by id', () => {
    const { result } = renderHook(() => useNotification(), { wrapper });

    act(() => {
      result.current.showError('Error 1');
      result.current.showError('Error 2');
    });

    expect(result.current.notifications).toHaveLength(2);

    const firstId = result.current.notifications[0].id;

    act(() => {
      result.current.dismiss(firstId);
    });

    expect(result.current.notifications).toHaveLength(1);
    expect(result.current.notifications[0].message).toBe('Error 2');
  });

  it('supports multiple notifications at once', () => {
    const { result } = renderHook(() => useNotification(), { wrapper });

    act(() => {
      result.current.showSuccess('Success 1');
      result.current.showError('Error 1');
      result.current.showSuccess('Success 2');
    });

    expect(result.current.notifications).toHaveLength(3);
  });

  it('throws error when useNotification is used outside NotificationProvider', () => {
    expect(() => {
      renderHook(() => useNotification());
    }).toThrow('useNotification must be used within a NotificationProvider');
  });
});
