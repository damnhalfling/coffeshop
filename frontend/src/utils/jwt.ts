import type { JwtPayload } from '../types';

/**
 * Decodes the payload segment of a JWT token without verification.
 * Returns null if the token is malformed (wrong structure, invalid base64, or invalid JSON).
 */
export function decodeJwtPayload(token: string): JwtPayload | null {
  try {
    const parts = token.split('.');
    if (parts.length !== 3) {
      return null;
    }

    const payload = parts[1];
    if (!payload) {
      return null;
    }

    // Convert base64url to standard base64
    const base64 = payload.replace(/-/g, '+').replace(/_/g, '/');

    // Decode base64 to string
    const jsonString = atob(base64);

    // Parse JSON
    const decoded = JSON.parse(jsonString);

    // Validate that the decoded payload has the expected role field
    if (decoded.role !== 'customer' && decoded.role !== 'manager') {
      return null;
    }

    return decoded as JwtPayload;
  } catch {
    return null;
  }
}
