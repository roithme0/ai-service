import { describe, expect, it } from 'vitest';
import { formatTokens } from './token-format';

describe('formatTokens', () => {
  it('formats large token counts compactly', () => {
    expect(formatTokens(1500)).toBe('1.5K');
  });
});
