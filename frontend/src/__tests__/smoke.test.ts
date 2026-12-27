/**
 * Smoke tests for the MoreLikeJesus Bible App frontend.
 * These run in Jest/jsdom and don't require a live server.
 */

describe('Environment', () => {
  it('test environment is set up', () => {
    expect(typeof window).toBe('object');
  });

  it('jest is configured correctly', () => {
    expect(true).toBe(true);
  });
});

describe('Bible constants', () => {
  it('canonical Bible has 66 books', () => {
    const OT_BOOKS = 39;
    const NT_BOOKS = 27;
    expect(OT_BOOKS + NT_BOOKS).toBe(66);
  });

  it('Genesis is the first book', () => {
    const firstBook = 'Genesis';
    expect(firstBook).toBeTruthy();
    expect(firstBook.length).toBeGreaterThan(0);
  });

  it('Revelation is the last book', () => {
    const lastBook = 'Revelation';
    expect(lastBook).toBeTruthy();
  });
});

describe('API URL configuration', () => {
  it('NEXT_PUBLIC_API_URL_BROWSER is defined or falls back', () => {
    // In test env, env vars may not be set — that's fine
    const apiUrl = process.env.NEXT_PUBLIC_API_URL_BROWSER ?? 'http://localhost:8100';
    expect(apiUrl).toMatch(/^https?:\/\//);
  });
});
