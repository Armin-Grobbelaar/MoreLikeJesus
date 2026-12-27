'use client';
import { useEffect, useState, useCallback } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { WordCard, Word } from '@/components/WordCard';
import { ChevronLeft, ChevronRight, BookOpen, Languages, Info, ExternalLink } from 'lucide-react';
import { api } from '@/lib/api';

const GLOSS_LANGS = [
  { code: 'en', label: 'English',    flag: '🇬🇧' },
  { code: 'af', label: 'Afrikaans',  flag: '🇿🇦' },
  { code: 'de', label: 'Duits',      flag: '🇩🇪' },
  { code: 'fr', label: 'Frans',      flag: '🇫🇷' },
  { code: 'nl', label: 'Nederlands', flag: '🇳🇱' },
];

interface Verse {
  verse: number;
  literal_en?: string;
  words: Word[];
}

interface ChapterData {
  book: string;
  chapter: number;
  testament: string;
  direction: string;
  script: string;
  verses: Verse[];
  attribution: string;
}

interface StrongsPanel {
  code: string;
  occurrences: Word[];
  count: number;
}

export default function InterlinearPage() {
  const { book, chapter } = useParams<{ book: string; chapter: string }>();
  const router = useRouter();
  const bookName   = decodeURIComponent(book);
  const chapterNum = parseInt(chapter, 10);

  const [data,         setData]         = useState<ChapterData | null>(null);
  const [loading,      setLoading]      = useState(true);
  const [error,        setError]        = useState<string | null>(null);
  const [glossLang,    setGlossLang]    = useState('en');
  const [books,        setBooks]        = useState<any[]>([]);
  const [strPanel,     setStrPanel]     = useState<StrongsPanel | null>(null);
  const [strLoading,   setStrLoading]   = useState(false);
  const [verseFilter,  setVerseFilter]  = useState<number | null>(null);

  // Load books metadata
  useEffect(() => { api.getBooks().then(setBooks).catch(() => {}); }, []);

  // Load chapter interlinear
  useEffect(() => {
    if (!bookName || !chapterNum) return;
    setLoading(true);
    setError(null);
    setData(null);
    setVerseFilter(null);

    fetch(`${process.env.NEXT_PUBLIC_API_URL_BROWSER ?? 'http://localhost:8100'}/api/v1/interlinear/${encodeURIComponent(bookName)}/${chapterNum}`)
      .then(r => {
        if (!r.ok) throw new Error(`${r.status}: ${r.statusText}`);
        return r.json();
      })
      .then(setData)
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, [bookName, chapterNum]);

  const maxChapters = books.find((b: any) => b.name === bookName)?.chapters ?? 150;
  const isHebrew    = data?.testament === 'OT';

  const navigate = (dir: number) => {
    const next = chapterNum + dir;
    if (next < 1 || next > maxChapters) return;
    router.push(`/interlinear/${encodeURIComponent(bookName)}/${next}`);
  };

  const handleStrongsClick = useCallback(async (code: string) => {
    if (strPanel?.code === code) { setStrPanel(null); return; }
    setStrLoading(true);
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL_BROWSER ?? 'http://localhost:8100'}/api/v1/interlinear/strongs/${code}`);
      const json = await res.json();
      setStrPanel({ code, occurrences: json.occurrences ?? [], count: json.count ?? 0 });
    } catch { /**/ }
    setStrLoading(false);
  }, [strPanel]);

  const displayedVerses = verseFilter
    ? data?.verses.filter(v => v.verse === verseFilter)
    : data?.verses;

  return (
    <div className="app-shell" style={{ gridTemplateColumns: '252px 1fr' }}>
      <Sidebar />
      <main className="main-content" style={{ display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>

        {/* ── Header ─────────────────────────────────────────── */}
        <div className="page-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <button className="btn btn-ghost btn-icon" onClick={() => navigate(-1)} disabled={chapterNum <= 1}>
              <ChevronLeft size={15} />
            </button>
            <div>
              <h1 className="page-title" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <BookOpen size={18} style={{ color: 'var(--accent)' }} />
                {bookName} {chapterNum}
                {data && (
                  <span style={{
                    fontSize: '0.72rem', fontWeight: 600,
                    background: isHebrew ? 'rgba(250,204,21,0.2)' : 'rgba(96,165,250,0.2)',
                    border: `1px solid ${isHebrew ? 'rgba(250,204,21,0.5)' : 'rgba(96,165,250,0.5)'}`,
                    color: isHebrew ? '#facc15' : '#60a5fa',
                    padding: '2px 10px', borderRadius: 20,
                  }}>
                    {data.script}
                  </span>
                )}
              </h1>
              <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: 2 }}>
                Woord-vir-Woord Interlineêr / Word-for-Word Interlinear
              </p>
            </div>
            <button className="btn btn-ghost btn-icon" onClick={() => navigate(1)} disabled={chapterNum >= maxChapters}>
              <ChevronRight size={15} />
            </button>
          </div>

          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            {/* Gloss language switcher */}
            <div style={{ display: 'flex', gap: 4, background: 'var(--bg-3)', borderRadius: 8, padding: 3 }}>
              {GLOSS_LANGS.map(l => (
                <button
                  key={l.code}
                  onClick={() => setGlossLang(l.code)}
                  title={l.label}
                  style={{
                    padding: '4px 10px', borderRadius: 6, border: 'none', cursor: 'pointer',
                    fontSize: '0.78rem', fontWeight: 600, fontFamily: 'inherit',
                    background: glossLang === l.code ? 'var(--accent)' : 'transparent',
                    color:      glossLang === l.code ? '#0f0f13' : 'var(--text-secondary)',
                    transition: 'all 0.15s',
                  }}
                >
                  {l.flag} {l.label}
                </button>
              ))}
            </div>

            {/* Jump to reader */}
            <button
              className="btn btn-ghost"
              style={{ fontSize: '0.8rem', gap: 5 }}
              onClick={() => router.push(`/read/${encodeURIComponent(bookName)}/${chapterNum}`)}
            >
              <ExternalLink size={12} /> Leser
            </button>
          </div>
        </div>

        {/* ── Main layout ────────────────────────────────────── */}
        <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>

          {/* ── Interlinear Body ─────────────────────────────── */}
          <div style={{ flex: 1, overflowY: 'auto', padding: '20px 28px' }}>

            {loading && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
                {Array.from({ length: 5 }).map((_, i) => (
                  <div key={i}>
                    <div className="shimmer" style={{ height: 14, width: 80, marginBottom: 12, borderRadius: 6 }} />
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                      {Array.from({ length: 7 + (i % 3) * 2 }).map((_, j) => (
                        <div key={j} className="shimmer" style={{ height: 88, width: 72, borderRadius: 10 }} />
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}

            {error && (
              <div style={{
                background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)',
                borderRadius: 12, padding: 24, maxWidth: 560,
              }}>
                <h3 style={{ color: '#ef4444', marginBottom: 10, fontFamily: '"Lora", serif' }}>
                  ⚠ Interlineêre data nie beskikbaar nie
                </h3>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: 16 }}>
                  {error.includes('404')
                    ? 'Die interlineêre data is nog nie gelaai nie. Voer die volgende opdrag uit:'
                    : error}
                </p>
                <code style={{
                  display: 'block', background: 'var(--bg-3)', padding: '10px 14px',
                  borderRadius: 8, fontSize: '0.8rem', color: 'var(--accent)',
                }}>
                  docker exec morelikejesus-backend python -m app.scripts.seed_interlinear
                </code>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: 12 }}>
                  Data: STEPBible-Data CC BY 4.0 — Tyndale House Cambridge
                </p>
              </div>
            )}

            {data && !loading && (
              <>
                {/* Verse filter strip */}
                <div style={{ display: 'flex', gap: 5, flexWrap: 'wrap', marginBottom: 20 }}>
                  <button
                    className={`trans-tag ${!verseFilter ? 'selected' : ''}`}
                    onClick={() => setVerseFilter(null)}
                  >
                    Alles / All
                  </button>
                  {data.verses.map(v => (
                    <button
                      key={v.verse}
                      className={`trans-tag ${verseFilter === v.verse ? 'selected' : ''}`}
                      onClick={() => setVerseFilter(verseFilter === v.verse ? null : v.verse)}
                    >
                      {v.verse}
                    </button>
                  ))}
                </div>

                {/* Verses */}
                {(displayedVerses ?? []).map(v => (
                  <div key={v.verse} className="interlinear-verse">
                    <div className="interlinear-verse__num">
                      <span>{v.verse}</span>
                    </div>
                    <div
                      className="interlinear-verse__words"
                      style={{
                        flexDirection: isHebrew ? 'row-reverse' : 'row',
                      }}
                    >
                      {v.words.map(w => (
                        <WordCard
                          key={w.id}
                          word={w}
                          isHebrew={isHebrew}
                          activeGlossLang={glossLang}
                          onStrongsClick={handleStrongsClick}
                        />
                      ))}
                    </div>
                    {v.literal_en && (
                      <div style={{
                        marginTop: 10,
                        padding: '8px 12px',
                        borderRadius: 8,
                        background: 'var(--bg-glass)',
                        border: '1px solid var(--border)',
                        fontSize: '0.84rem',
                        color: 'var(--text-secondary)',
                        lineHeight: 1.5,
                      }}>
                        <span style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--accent)', marginRight: 8, textTransform: 'uppercase' }}>
                          Literal EN:
                        </span>
                        {v.literal_en}
                      </div>
                    )}
                  </div>
                ))}

                {/* Attribution */}
                <p style={{
                  fontSize: '0.67rem', color: 'var(--text-muted)',
                  marginTop: 32, paddingTop: 16, borderTop: '1px solid var(--border)',
                }}>
                  📚 {data.attribution} —{' '}
                  <a href="https://www.STEPBible.org" target="_blank" rel="noreferrer"
                    style={{ color: 'var(--accent)' }}>STEPBible.org</a>
                </p>
              </>
            )}
          </div>

          {/* ── Strong's Side Panel ───────────────────────────── */}
          {strPanel && (
            <div style={{
              width: 300, borderLeft: '1px solid var(--border)',
              background: 'var(--bg-2)', overflowY: 'auto',
              padding: '16px 18px', display: 'flex', flexDirection: 'column', gap: 12,
            }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div>
                  <span style={{
                    fontWeight: 700, fontSize: '1rem',
                    color: 'var(--accent)',
                  }}>{strPanel.code}</span>
                  <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginLeft: 8 }}>
                    {strPanel.count} voorkoms / occurrences
                  </span>
                </div>
                <button className="btn btn-ghost btn-icon" onClick={() => setStrPanel(null)} style={{ width: 26, height: 26 }}>
                  ✕
                </button>
              </div>

              {strLoading ? (
                <div className="shimmer" style={{ height: 80, borderRadius: 8 }} />
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {strPanel.occurrences.slice(0, 50).map((w, i) => (
                    <div key={i} style={{
                      background: 'var(--bg-glass)', border: '1px solid var(--border)',
                      borderRadius: 8, padding: '8px 12px', fontSize: '0.8rem',
                    }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                        <span style={{ color: 'var(--accent)', fontWeight: 600, fontSize: '0.72rem' }}>
                          Boek {w.book_number} {w.chapter}:{w.verse}
                        </span>
                        <span style={{ color: 'var(--text-muted)', fontSize: '0.68rem' }}>
                          #{w.word_num}
                        </span>
                      </div>
                      <div style={{
                        fontFamily: isHebrew ? '"Noto Serif Hebrew", serif' : '"Noto Serif", serif',
                        fontSize: '1.05rem', direction: isHebrew ? 'rtl' : 'ltr',
                        color: 'var(--text-primary)',
                      }}>
                        {w.original}
                      </div>
                      <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem', marginTop: 2 }}>
                        {w.gloss_en}
                        {w.gloss_af && w.gloss_af !== w.gloss_en && (
                          <span style={{ color: 'var(--gold)', marginLeft: 8 }}>· {w.gloss_af}</span>
                        )}
                      </div>
                    </div>
                  ))}
                  {strPanel.count > 50 && (
                    <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textAlign: 'center' }}>
                      +{strPanel.count - 50} meer voorkoms…
                    </p>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
