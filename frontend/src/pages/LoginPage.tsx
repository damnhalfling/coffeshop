import { useState, useEffect, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { decodeJwtPayload } from '../utils/jwt';
import styles from './LoginPage.module.css';

export function LoginPage() {
  const [token, setToken] = useState('');
  const [error, setError] = useState('');
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  // If already authenticated, redirect to /menu
  useEffect(() => {
    if (isAuthenticated) {
      navigate('/menu', { replace: true });
    }
  }, [isAuthenticated, navigate]);

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError('');

    const trimmedToken = token.trim();

    if (!trimmedToken) {
      setError('Please enter a token.');
      return;
    }

    // Validate that the token can be decoded
    const payload = decodeJwtPayload(trimmedToken);
    if (!payload) {
      setError('Invalid token. Unable to decode payload.');
      return;
    }

    // Token is valid — call login which updates AuthContext state
    login(trimmedToken);
    // Navigation will happen via the useEffect above when isAuthenticated becomes true
  }

  return (
    <div className={styles.container}>
      <div className={styles.card}>
        <h1 className={styles.title}>Coffee Shop</h1>
        <p className={styles.subtitle}>Enter your access token to continue</p>
        <form className={styles.form} onSubmit={handleSubmit}>
          <label className={styles.label} htmlFor="token-input">
            JWT Token
          </label>
          <input
            id="token-input"
            className={`${styles.input} ${error ? styles.inputError : ''}`}
            type="text"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            placeholder="Paste your JWT token here"
            autoComplete="off"
          />
          {error && <p className={styles.error} role="alert">{error}</p>}
          <button className={styles.button} type="submit">
            Login
          </button>
        </form>
      </div>
    </div>
  );
}
