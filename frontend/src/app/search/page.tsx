'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { Search } from 'lucide-react';
import { api, Translation } from '@/lib/api';

const FALLBACK_TRANSLATIONS = ['KJV', 'ASV', 'BBE', 'BSB', 'Darby', 'YLT'];

export default function SearchPage() {
  const router = useRouter();
  const [query,        setQuery]        = useState('');
  const [translation,  setTranslation]  = useState('KJV');
  const [translations, setTranslations] = useState<Translation[]>([]);
  const [results,      setResults]      = useState<any[]>([]);
  const [loading,      setLoading]      = useState(false);
  const [searched,     setSearched]     = useState(false);

  useEffect(() => {
    api.getTranslations()
      .then((list: Translation[]) => {
        const avail = list.filter(t => t.available !== false);
        if (avail.length > 0) setTranslations(avail);
      })
      .catch(() => {});
  }, []);

  const doSearch = async () => {
    if (query.trim().length < 2) return;
    setLoading(true);
    setSearched(true);
    try {
      const data = await api.search(query.trim(), translation) as any;
      setResults(data.results ?? []);
    } catch { setResults([]); }
    finally { setLoading(false); }
  };

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="main-content">
        <div className="page-header">
          <h1 className="page-title">Search the Bible</h1>
          <select className="nav-select" value={translation} onChange={e => setTranslation(e.target.value)}>
            {translations.length > 0
              ? translations.map(t => (
                  <option key={t.id} value={t.id}>{t.id} — {t.language_name}</option>
                ))
              : FALLBACK_TRANSLATIONS.map(t => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>

        <div className="page-body">
          <div style={{ position: 'relative', marginBottom: 16 }}>
            <Search size={17} style={{ position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)', pointerEvents: 'none' }} />
            <input
              id="bible-search"
              className="search-input"
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && doSearch()}
              placeholder="Search for words, phrases, or a reference…"
              autoFocus
            />
          </div>

          <button className="btn btn-primary" onClick={doSearch} disabled={loading || query.trim().length < 2}>
            {loading ? 'Searching…' : <><Search size={13} /> Search</>}
          </button>

          {searched && (
            <div style={{ marginTop: 24 }}>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginBottom: 14 }}>
                {loading ? 'Searching…' : `${results.length} result${results.length !== 1 ? 's' : ''} in ${translation}`}
              </p>

              <div style={{ display: 'flex', flexDirection: 'column', gap: 9 }}>
                {results.map((r, i) => (
                  <div key={i} className="search-result"
                    onClick={() => router.push(`/read/${encodeURIComponent(r.book)}/${r.chapter}`)}>
                    <div style={{ fontWeight: 600, fontSize: '0.82rem', color: 'var(--accent)', marginBottom: 5 }}>
                      {r.book} {r.chapter}:{r.verse}
                      <span style={{ fontWeight: 400, color: 'var(--text-muted)', marginLeft: 6, fontSize: '0.72rem' }}>({r.translation})</span>
                    </div>
                    <div style={{ fontFamily: 'Lora, serif', fontSize: '0.94rem', lineHeight: 1.7 }}>{r.text}</div>
                  </div>
                ))}
                {!loading && searched && results.length === 0 && (
                  <p style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>
                    No results found. Try different keywords or another translation.
                  </p>
                )}
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
