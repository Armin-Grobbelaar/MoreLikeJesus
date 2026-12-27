'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { BookOpen, ChevronRight, Languages } from 'lucide-react';
import { api } from '@/lib/api';

const FEATURED = [
  { book: 'Genesis', chapter: 1, label: 'Gen 1 — Die Skepping (Hebreeus)', testament: 'OT' },
  { book: 'Psalms',  chapter: 23, label: 'Ps 23 — Die Here is my Herder (Hebreeus)', testament: 'OT' },
  { book: 'Isaiah',  chapter: 53, label: 'Jes 53 — Lydende Kneg (Hebreeus)', testament: 'OT' },
  { book: 'John',    chapter: 1,  label: 'Joh 1 — Die Woord was God (Grieks)', testament: 'NT' },
  { book: 'John',    chapter: 3,  label: 'Joh 3 — Want so lief het God (Grieks)', testament: 'NT' },
  { book: 'Romans',  chapter: 8,  label: 'Rom 8 — Geen veroordeling (Grieks)', testament: 'NT' },
  { book: 'Matthew', chapter: 5,  label: 'Mat 5 — Bergpredikasie (Grieks)', testament: 'NT' },
];

export default function InterlinearLanding() {
  const router = useRouter();
  const [books, setBooks] = useState<any[]>([]);
  const [selectedBook, setSelectedBook] = useState('Genesis');
  const [selectedChapter, setSelectedChapter] = useState(1);
  const [availability, setAvailability] = useState<any>(null);
  const [translateInput, setTranslateInput] = useState('');
  const [translateResult, setTranslateResult] = useState<any>(null);
  const [translating, setTranslating] = useState(false);
  const [translateError, setTranslateError] = useState<string | null>(null);

  useEffect(() => {
    api.getBooks().then(setBooks).catch(() => {});
    fetch(`${process.env.NEXT_PUBLIC_API_URL_BROWSER ?? 'http://localhost:8100'}/api/v1/interlinear/availability`)
      .then(r => r.json())
      .then(setAvailability)
      .catch(() => {});
  }, []);

  const bookData = books.find((b: any) => b.name === selectedBook);
  const maxChapters = bookData?.chapters ?? 1;

  const go = () => router.push(`/interlinear/${encodeURIComponent(selectedBook)}/${selectedChapter}`);

  const runTranslate = async (sample?: string) => {
    const query = (sample ?? translateInput).trim();
    if (!query) return;
    if (sample) setTranslateInput(sample);
    setTranslating(true);
    setTranslateError(null);
    try {
      const res = await api.translateOriginal(query);
      setTranslateResult(res);
    } catch (e: any) {
      setTranslateError(e.message ?? 'Translation failed');
    } finally {
      setTranslating(false);
    }
  };

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="main-content">
        <div className="page-header">
          <div>
            <h1 className="page-title" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <Languages size={20} style={{ color: 'var(--accent)' }} />
              Interlineêre Bybel
            </h1>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: 3 }}>
              Woord-vir-woord Hebreeus & Grieks — met Afrikaans, Engels, Duits, Frans, Nederlands
            </p>
          </div>
        </div>

        <div className="page-body" style={{ maxWidth: 900 }}>

          {/* Status banner */}
          {availability && (
            <div style={{
              background: availability.seeded
                ? 'rgba(74,222,128,0.08)'
                : 'rgba(251,146,60,0.08)',
              border: `1px solid ${availability.seeded ? 'rgba(74,222,128,0.3)' : 'rgba(251,146,60,0.3)'}`,
              borderRadius: 12, padding: '14px 20px', marginBottom: 28,
              display: 'flex', alignItems: 'center', gap: 14,
            }}>
              <span style={{ fontSize: '1.5rem' }}>
                {availability.seeded ? '✅' : '⏳'}
              </span>
              <div>
                <p style={{ fontWeight: 600, fontSize: '0.9rem', marginBottom: 4 }}>
                  {availability.seeded
                    ? `Interlineêre data gereed — ${availability.total_words.toLocaleString()} woorde gelaai`
                    : 'Interlineêre data word gelaai op agtergrond…'}
                </p>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  📖 Hebreeus OT: {(availability.hebrew_ot_words || 0).toLocaleString()} woorde ·
                  🏛️ Grieks NT: {(availability.greek_nt_words || 0).toLocaleString()} woorde
                </p>
                {!availability.seeded && (
                  <code style={{ fontSize: '0.75rem', color: 'var(--accent)', marginTop: 6, display: 'block' }}>
                    docker exec morelikejesus-backend python -m app.scripts.seed_interlinear
                  </code>
                )}
              </div>
            </div>
          )}

          {/* Navigator */}
          <div className="card" style={{ marginBottom: 28 }}>
            <h2 style={{ fontFamily: '"Lora", serif', fontSize: '1.05rem', marginBottom: 16, color: 'var(--text-primary)' }}>
              Kies &apos;n Boek &amp; Hoofstuk
            </h2>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'flex-end' }}>
              <div style={{ flex: 2, minWidth: 180 }}>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'block', marginBottom: 6 }}>
                  BOEK / BOOK
                </label>
                <select
                  className="nav-select"
                  value={selectedBook}
                  onChange={e => { setSelectedBook(e.target.value); setSelectedChapter(1); }}
                  style={{ width: '100%' }}
                >
                  <optgroup label="── Ou Testament (Hebreeus) ──">
                    {books.filter((b: any) => b.testament === 'OT').map((b: any) => (
                      <option key={b.id} value={b.name}>{b.name}</option>
                    ))}
                  </optgroup>
                  <optgroup label="── Nuwe Testament (Grieks) ──">
                    {books.filter((b: any) => b.testament === 'NT').map((b: any) => (
                      <option key={b.id} value={b.name}>{b.name}</option>
                    ))}
                  </optgroup>
                </select>
              </div>
              <div style={{ flex: 1, minWidth: 100 }}>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'block', marginBottom: 6 }}>
                  HOOFSTUK / CHAPTER
                </label>
                <select
                  className="nav-select"
                  value={selectedChapter}
                  onChange={e => setSelectedChapter(parseInt(e.target.value))}
                  style={{ width: '100%' }}
                >
                  {Array.from({ length: maxChapters }, (_, i) => i + 1).map(n => (
                    <option key={n} value={n}>{n}</option>
                  ))}
                </select>
              </div>
              <button className="btn btn-primary" onClick={go} style={{ height: 38, gap: 6 }}>
                <BookOpen size={14} /> Open Interlineêr
              </button>
            </div>
          </div>

          {/* Greek / Hebrew -> English Translator */}
          <div className="card" style={{ marginBottom: 28 }}>
            <h2 style={{ fontFamily: '"Lora", serif', fontSize: '1.05rem', marginBottom: 6, color: 'var(--text-primary)' }}>
              Greek / Hebrew → English Translator
            </h2>
            <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: 12 }}>
              Paste Greek, Hebrew, or Strong&apos;s numbers (e.g. <code>H7225 H1254 H430</code> or <code>ἐν ἀρχῇ ἦν ὁ λόγος</code>) for word-by-word English translation.
            </p>
            <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 10 }}>
              <input
                type="text"
                className="nav-select"
                value={translateInput}
                onChange={e => setTranslateInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && runTranslate()}
                placeholder="בְּרֵאשִׁית בָּרָא אֱלֹהִים  or  ἐν ἀρχῇ ἦν ὁ λόγος"
                style={{ flex: 1, minWidth: 240 }}
              />
              <button
                className="btn btn-primary"
                onClick={() => runTranslate()}
                disabled={translating || !translateInput.trim()}
                style={{ height: 38 }}
              >
                {translating ? 'Translating…' : 'Translate to English'}
              </button>
            </div>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: translateResult || translateError ? 14 : 0 }}>
              <button
                className="trans-tag"
                onClick={() => runTranslate('בְּרֵאשִׁית בָּרָא אֱלֹהִים')}
              >
                Try Hebrew (Gen 1:1)
              </button>
              <button
                className="trans-tag"
                onClick={() => runTranslate('ἐν ἀρχῇ ἦν ὁ λόγος')}
              >
                Try Greek (John 1:1)
              </button>
              <button
                className="trans-tag"
                onClick={() => runTranslate('G26 G2316 G5547')}
              >
                Try Strong&apos;s (G26 G2316 G5547)
              </button>
            </div>
            {translateError && (
              <p style={{ color: '#ef4444', fontSize: '0.8rem' }}>{translateError}</p>
            )}
            {translateResult && (
              <div style={{ marginTop: 8 }}>
                {translateResult.literal_en && (
                  <div style={{
                    padding: '10px 14px', borderRadius: 8, marginBottom: 12,
                    background: 'rgba(167,139,250,0.08)', border: '1px solid rgba(167,139,250,0.25)',
                    fontSize: '0.9rem',
                  }}>
                    <strong style={{ color: 'var(--accent)', marginRight: 8 }}>English:</strong>
                    {translateResult.literal_en}
                  </div>
                )}
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                  {(translateResult.tokens ?? []).map((t: any, idx: number) => (
                    <div key={idx} style={{
                      background: 'var(--bg-glass)', border: '1px solid var(--border)',
                      borderRadius: 8, padding: '8px 12px', minWidth: 110,
                    }}>
                      <div style={{ fontSize: '1.05rem', fontWeight: 600, direction: t.direction === 'rtl' ? 'rtl' : 'ltr' }}>
                        {t.original}
                      </div>
                      {t.translit && (
                        <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>/{t.translit}/</div>
                      )}
                      <div style={{ fontSize: '0.82rem', color: 'var(--text-primary)', marginTop: 3 }}>
                        {t.gloss_en ?? '—'}
                      </div>
                      {(t.strongs || t.grammar_en) && (
                        <div style={{ fontSize: '0.68rem', color: 'var(--accent)', marginTop: 2 }}>
                          {[t.strongs, t.grammar_en].filter(Boolean).join(' · ')}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Featured passages */}
          <h2 style={{ fontFamily: '"Lora", serif', fontSize: '1rem', marginBottom: 14, color: 'var(--text-secondary)' }}>
            Gewilde gedeeltes / Featured Passages
          </h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))', gap: 10 }}>
            {FEATURED.map(f => (
              <button
                key={`${f.book}-${f.chapter}`}
                onClick={() => router.push(`/interlinear/${encodeURIComponent(f.book)}/${f.chapter}`)}
                style={{
                  display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                  gap: 10, padding: '14px 16px',
                  background: 'var(--bg-glass)', border: '1px solid var(--border)',
                  borderRadius: 10, cursor: 'pointer', textAlign: 'left',
                  transition: 'all 0.15s', fontFamily: 'inherit',
                  color: 'var(--text-primary)',
                }}
                onMouseEnter={e => {
                  (e.currentTarget as HTMLElement).style.borderColor = 'var(--accent)';
                  (e.currentTarget as HTMLElement).style.background = 'var(--bg-2)';
                }}
                onMouseLeave={e => {
                  (e.currentTarget as HTMLElement).style.borderColor = 'var(--border)';
                  (e.currentTarget as HTMLElement).style.background = 'var(--bg-glass)';
                }}
              >
                <div>
                  <span style={{
                    display: 'inline-block', marginBottom: 5,
                    fontSize: '0.65rem', fontWeight: 700,
                    background: f.testament === 'OT' ? 'rgba(250,204,21,0.15)' : 'rgba(96,165,250,0.15)',
                    border: `1px solid ${f.testament === 'OT' ? 'rgba(250,204,21,0.4)' : 'rgba(96,165,250,0.4)'}`,
                    color: f.testament === 'OT' ? '#facc15' : '#60a5fa',
                    padding: '1px 8px', borderRadius: 20,
                  }}>
                    {f.testament === 'OT' ? 'Hebreeus' : 'Grieks'}
                  </span>
                  <p style={{ fontSize: '0.85rem', fontWeight: 500 }}>{f.label}</p>
                </div>
                <ChevronRight size={14} style={{ color: 'var(--text-muted)', flexShrink: 0 }} />
              </button>
            ))}
          </div>

          {/* Info box */}
          <div className="card" style={{ marginTop: 28, borderColor: 'rgba(167,139,250,0.2)' }}>
            <h3 style={{ fontFamily: '"Lora", serif', fontSize: '0.95rem', marginBottom: 12, color: 'var(--accent)' }}>
              ℹ️ Hoe werk die interlineêr?
            </h3>
            <div style={{ fontSize: '0.83rem', color: 'var(--text-secondary)', lineHeight: 1.7 }}>
              <p>Elke woord word as &apos;n kaartjie gewys met:</p>
              <ul style={{ marginLeft: 20, marginTop: 8, display: 'flex', flexDirection: 'column', gap: 4 }}>
                <li><strong style={{ color: 'var(--text-primary)' }}>Oorspronklike teks</strong> — Hebreeus (OT) of Grieks (NT)</li>
                <li><strong style={{ color: 'var(--text-primary)' }}>Transliterasie</strong> — hoe om dit uit te spreek</li>
                <li><strong style={{ color: 'var(--text-primary)' }}>Strong&apos;s nommer</strong> — klik om alle voorkoms te sien</li>
                <li><strong style={{ color: 'var(--text-primary)' }}>Vertaling</strong> — Afrikaans, Engels, Duits, Frans, Nederlands</li>
                <li><strong style={{ color: 'var(--text-primary)' }}>Morfologie</strong> — werkwoord, naamwoord, geslag, getal, tyd, ens.</li>
              </ul>
            </div>
            <p style={{ fontSize: '0.68rem', color: 'var(--text-muted)', marginTop: 14, paddingTop: 12, borderTop: '1px solid var(--border)' }}>
              Data: STEPBible-Data CC BY 4.0 — Tyndale House Cambridge / STEPBible.org
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
