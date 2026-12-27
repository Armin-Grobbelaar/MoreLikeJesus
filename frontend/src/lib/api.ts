export interface Translation {
  id: string;
  name: string;
  language: string;
  language_name: string;
  direction: 'ltr' | 'rtl';
  offline: boolean;
  available?: boolean;
  verse_count?: number;
  note?: string;
  copyright?: string;
}

const API_BASE =
  (typeof window !== 'undefined'
    ? process.env.NEXT_PUBLIC_API_URL_BROWSER
    : process.env.NEXT_PUBLIC_API_URL) || 'http://localhost:8100';

async function apiFetch(path: string, options?: RequestInit) {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(options?.headers || {}) },
  });
  if (!res.ok) throw new Error(`API ${res.status}: ${await res.text()}`);
  return res.json();
}

export const api = {
  getBooks: () => apiFetch('/api/v1/passages/books'),
  getTranslations: () => apiFetch('/api/v1/passages/translations'),

  getChapter: (book: string, chapter: number, translation: string) =>
    apiFetch(`/api/v1/passages/${encodeURIComponent(book)}/${chapter}?translation=${translation}`),

  getParallel: (book: string, chapter: number, translations: string[]) =>
    apiFetch(`/api/v1/passages/parallel/${encodeURIComponent(book)}/${chapter}?translations=${translations.join(',')}`),

  getVerseOfTheDay: (translation = 'KJV', language = 'en') =>
    apiFetch(`/api/v1/passages/verse-of-the-day?translation=${encodeURIComponent(translation)}&language=${encodeURIComponent(language)}`),

  search: (q: string, translation: string) =>
    apiFetch(`/api/v1/passages/search?q=${encodeURIComponent(q)}&translation=${translation}`),

  getNotes: (book?: string, chapter?: number, verse?: number) => {
    const p = new URLSearchParams();
    if (book) p.set('book', book);
    if (chapter) p.set('chapter', String(chapter));
    if (verse !== undefined) p.set('verse', String(verse));
    return apiFetch(`/api/v1/notes?${p}`);
  },
  createNote: (d: { book: string; chapter: number; verse?: number; content: string; translation: string }) =>
    apiFetch('/api/v1/notes', { method: 'POST', body: JSON.stringify(d) }),
  updateNote: (id: string, content: string) =>
    apiFetch(`/api/v1/notes/${id}`, { method: 'PUT', body: JSON.stringify({ content }) }),
  deleteNote: (id: string) => apiFetch(`/api/v1/notes/${id}`, { method: 'DELETE' }),

  getHighlights: (book?: string, chapter?: number) => {
    const p = new URLSearchParams();
    if (book) p.set('book', book);
    if (chapter) p.set('chapter', String(chapter));
    return apiFetch(`/api/v1/highlights?${p}`);
  },
  createHighlight: (d: { book: string; chapter: number; verse: number; color: string }) =>
    apiFetch('/api/v1/highlights', { method: 'POST', body: JSON.stringify(d) }),
  deleteHighlight: (id: string) => apiFetch(`/api/v1/highlights/${id}`, { method: 'DELETE' }),

  getBookmarks: () => apiFetch('/api/v1/bookmarks'),
  createBookmark: (d: { book: string; chapter: number; verse?: number; label?: string }) =>
    apiFetch('/api/v1/bookmarks', { method: 'POST', body: JSON.stringify(d) }),
  deleteBookmark: (id: string) => apiFetch(`/api/v1/bookmarks/${id}`, { method: 'DELETE' }),

  getTodayReading: () => apiFetch('/api/v1/reading-plan/today'),
  markComplete: (book: string, chapter: number) =>
    apiFetch('/api/v1/reading-plan/complete', {
      method: 'POST',
      body: JSON.stringify({ book, chapter, plan_id: 'chronological' }),
    }),

  getInterlinearAvailability: () => apiFetch('/api/v1/interlinear/availability'),
  getInterlinearChapter: (book: string, chapter: number) =>
    apiFetch(`/api/v1/interlinear/${encodeURIComponent(book)}/${chapter}`),
  getInterlinearStrongs: (code: string) =>
    apiFetch(`/api/v1/interlinear/strongs/${encodeURIComponent(code)}`),
  translateOriginal: (text: string) =>
    apiFetch('/api/v1/interlinear/translate', {
      method: 'POST',
      body: JSON.stringify({ text }),
    }),
};
