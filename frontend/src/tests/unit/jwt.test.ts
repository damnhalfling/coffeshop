import { describe, it, expect } from 'vitest';
import { decodeJwtPayload } from '../../utils/jwt';

// Helper to create a valid JWT-like token from a payload object
function createToken(payload: object): string {
  const header = btoa(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const body = btoa(JSON.stringify(payload));
  const signature = 'fake-signature';
  return `${header}.${body}.${signature}`;
}

describe('decodeJwtPayload', () => {
  it('decodes a valid customer token', () => {
    const token = createToken({ role: 'customer', exp: 9999999999 });
    const result = decodeJwtPayload(token);
    expect(result).not.toBeNull();
    expect(result!.role).toBe('customer');
    expect(result!.exp).toBe(9999999999);
  });

  it('decodes a valid manager token', () => {
    const token = createToken({ role: 'manager', sub: 'user123' });
    const result = decodeJwtPayload(token);
    expect(result).not.toBeNull();
    expect(result!.role).toBe('manager');
    expect(result!.sub).toBe('user123');
  });

  it('returns null for token with wrong number of segments (too few)', () => {
    expect(decodeJwtPayload('only-one-part')).toBeNull();
    expect(decodeJwtPayload('two.parts')).toBeNull();
  });

  it('returns null for token with wrong number of segments (too many)', () => {
    expect(decodeJwtPayload('a.b.c.d')).toBeNull();
  });

  it('returns null for empty string', () => {
    expect(decodeJwtPayload('')).toBeNull();
  });

  it('returns null for invalid base64 in payload', () => {
    expect(decodeJwtPayload('header.!!!invalid-base64!!!.signature')).toBeNull();
  });

  it('returns null for valid base64 but invalid JSON', () => {
    const notJson = btoa('this is not json');
    expect(decodeJwtPayload(`header.${notJson}.signature`)).toBeNull();
  });

  it('returns null when role field is missing', () => {
    const token = createToken({ sub: 'user123', exp: 9999999999 });
    expect(decodeJwtPayload(token)).toBeNull();
  });

  it('returns null when role is not customer or manager', () => {
    const token = createToken({ role: 'admin', exp: 9999999999 });
    expect(decodeJwtPayload(token)).toBeNull();
  });

  it('handles base64url encoding (with - and _ characters)', () => {
    // Create a payload that would produce + and / in standard base64
    const payload = { role: 'customer', data: '>>>???<<<' };
    const jsonStr = JSON.stringify(payload);
    // Convert to base64url
    const base64url = btoa(jsonStr).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    const header = btoa(JSON.stringify({ alg: 'HS256' }));
    const token = `${header}.${base64url}.signature`;
    const result = decodeJwtPayload(token);
    expect(result).not.toBeNull();
    expect(result!.role).toBe('customer');
  });

  it('preserves additional fields in the payload', () => {
    const token = createToken({ role: 'manager', exp: 1234567890, iat: 1234567800, name: 'Admin' });
    const result = decodeJwtPayload(token);
    expect(result).not.toBeNull();
    expect(result!.exp).toBe(1234567890);
    expect(result!.iat).toBe(1234567800);
    expect(result!.name).toBe('Admin');
  });
});
