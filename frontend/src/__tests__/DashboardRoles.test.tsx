import { describe, it, expect } from 'vitest';
import { RoleProvider } from '../context/RoleContext';

// Smoke test - just verify components can be imported
describe('RoleContext', () => {
  it('exports RoleProvider', () => {
    expect(RoleProvider).toBeDefined();
  });
});
