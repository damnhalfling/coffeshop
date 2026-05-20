import { NavLink } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useCart } from '../hooks/useCart';
import styles from './Navbar.module.css';

export function Navbar() {
  const { role, logout } = useAuth();
  const { itemCount } = useCart();

  return (
    <nav className={styles.nav}>
      <span className={styles.brand}>☕ Coffee Shop</span>

      <ul className={styles.links}>
        <li>
          <NavLink
            to="/menu"
            className={({ isActive }) =>
              `${styles.link} ${isActive ? styles.linkActive : ''}`
            }
          >
            Cardápio
          </NavLink>
        </li>
        <li>
          <NavLink
            to="/cart"
            className={({ isActive }) =>
              `${styles.link} ${isActive ? styles.linkActive : ''}`
            }
          >
            Carrinho
            {itemCount > 0 && (
              <span className={styles.cartBadge} aria-label={`${itemCount} itens no carrinho`}>
                {itemCount}
              </span>
            )}
          </NavLink>
        </li>
        <li>
          <NavLink
            to="/orders"
            className={({ isActive }) =>
              `${styles.link} ${isActive ? styles.linkActive : ''}`
            }
          >
            Pedidos
          </NavLink>
        </li>
        {role === 'manager' && (
          <li>
            <NavLink
              to="/manager"
              className={({ isActive }) =>
                `${styles.link} ${isActive ? styles.linkActive : ''}`
              }
            >
              Manager
            </NavLink>
          </li>
        )}
        <li>
          <button className={styles.logoutButton} onClick={logout}>
            Sair
          </button>
        </li>
      </ul>
    </nav>
  );
}
