'use client';
import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { LanguagePicker } from '@/components/LanguagePicker';
import { api, Translation } from '@/lib/api';
import { ChevronLeft, ChevronRight, ChevronDown, Bookmark, StickyNote, X, Check, Globe, BookOpen, Columns, Rows } from 'lucide-react';

const COLORS = ['yellow', 'green', 'blue', 'pink', 'purple', 'orange'];

interface Verse    { verse: number; text: string; }
interface ColData  { translation: string; direction: string; language_name: string; verses: Verse[]; error?: string; }
interface VerseCtx { x: number; y: number; verse: number; }
interface NoteModal { verse: number; existing?: any; }

export default function ReaderPage() {
  const { book, chapter } = useParams<{ book: string; chapter: string }>();
  const router = useRouter();
  const bookName   = decodeURIComponent(book);
  const chapterNum = parseInt(chapter, 10);

  const [selectedTrans, setSelectedTrans] = useState<string[]>(['KJV', 'HebModern']);
  const [allTranslations, setAllTranslations] = useState<Translation[]>([]);
  const [columns,     setColumns]     = useState<ColData[]>([]);
  const [highlights,  setHighlights]  = useState<Record<number, string>>({});
  const [notes,       setNotes]       = useState<Record<number, any>>({});
  const [books,       setBooks]       = useState<any[]>([]);
  const [loading,     setLoading]     = useState(false);
  const [showPicker,  setShowPicker]  = useState(false);
  const [showBookNav, setShowBookNav] = useState(false);
  const [bookSearch,  setBookSearch]  = useState('');
  const [navBook,     setNavBook]     = useState<string>(bookName);
  const [compareAligned, setCompareAligned] = useState(false);
  const [verseCtx,    setVerseCtx]    = useState<VerseCtx | null>(null);
  const [noteModal,   setNoteModal]   = useState<NoteModal | null>(null);
  const [noteContent, setNoteContent] = useState('');
  const [saved,       setSaved]       = useState(false);

  // Load metadata once
  useEffect(() => {
    const savedDefault = typeof window !== 'undefined' ? localStorage.getItem('bible-default-trans') : null;
    if (savedDefault && !selectedTrans.includes(savedDefault)) {
      setSelectedTrans(prev => [savedDefault, ...prev.slice(1)]);
    }
    api.getBooks().then(setBooks).catch(() => {});
    api.getTranslations().then(setAllTranslations).catch(() => {});
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Load passage + annotations when nav or translation selection changes
  useEffect(() => {
    if (!bookName || !chapterNum) return;
    setLoading(true);
    setColumns([]);
    Promise.all([
      api.getParallel(bookName, chapterNum, selectedTrans),
      api.getHighlights(bookName, chapterNum).catch(() => []),
      api.getNotes(bookName, chapterNum).catch(() => []),
    ]).then(([pData, hlData, nData]: any[]) => {
      const cols: ColData[] = (pData.translations ?? []).map((t: any) => ({
        translation:   t.translation,
        direction:     t.direction ?? 'ltr',
        language_name: t.language_name ?? '',
        verses:        t.verses ?? [],
        error:         t.error,
      }));
      setColumns(cols);

      const hlMap: Record<number, string> = {};
      (hlData as any[]).forEach((h: any) => { hlMap[h.verse] = h.color; });
      setHighlights(hlMap);

      const nMap: Record<number, any> = {};
      (nData as any[]).forEach((n: any) => { if (n.verse) nMap[n.verse] = n; });
      setNotes(nMap);
    }).catch(console.error)
      .finally(() => setLoading(false));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [bookName, chapterNum, selectedTrans.join(',')]);

  const currentBookIdx = books.findIndex(b => b.name === bookName);
  const maxChapters = books[currentBookIdx]?.chapters ?? 150;
  const navigate = (dir: number) => {
    const next = chapterNum + dir;
    if (next >= 1 && next <= maxChapters) {
      router.push(`/read/${encodeURIComponent(bookName)}/${next}`);
      return;
    }
    if (dir > 0 && currentBookIdx >= 0 && currentBookIdx < books.length - 1) {
      const nextBook = books[currentBookIdx + 1];
      router.push(`/read/${encodeURIComponent(nextBook.name)}/1`);
    } else if (dir < 0 && currentBookIdx > 0) {
      const prevBook = books[currentBookIdx - 1];
      router.push(`/read/${encodeURIComponent(prevBook.name)}/${prevBook.chapters}`);
    }
  };

  const handleVerseClick = (e: React.MouseEvent, verse: number) => {
    e.stopPropagation();
    const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
    setVerseCtx({ x: rect.left, y: rect.bottom + 6, verse });
  };

  const applyHighlight = async (color: string) => {
    if (!verseCtx) return;
    await api.createHighlight({ book: bookName, chapter: chapterNum, verse: verseCtx.verse, color });
    setHighlights(prev => ({ ...prev, [verseCtx.verse]: color }));
    setVerseCtx(null);
  };

  const removeHighlight = () => {
    if (!verseCtx) return;
    setHighlights(prev => { const n = { ...prev }; delete n[verseCtx.verse]; return n; });
    setVerseCtx(null);
  };

  const openNote = () => {
    if (!verseCtx) return;
    const existing = notes[verseCtx.verse];
    setNoteModal({ verse: verseCtx.verse, existing });
    setNoteContent(existing?.content ?? '');
    setVerseCtx(null);
  };

  const saveNote = async () => {
    if (!noteModal) return;
    if (noteModal.existing) {
      await api.updateNote(noteModal.existing.id, noteContent);
      setNotes(prev => ({ ...prev, [noteModal.verse]: { ...prev[noteModal.verse], content: noteContent } }));
    } else {
      const created = await api.createNote({
        book: bookName, chapter: chapterNum, verse: noteModal.verse,
        content: noteContent, translation: selectedTrans[0],
      }) as any;
      setNotes(prev => ({ ...prev, [noteModal.verse]: { id: created.id, content: noteContent } }));
    }
    setSaved(true);
    setTimeout(() => { setSaved(false); setNoteModal(null); }, 800);
  };

  const colCount = Math.min(selectedTrans.length, 4);

  return (
    <div className="app-shell" onClick={() => { setVerseCtx(null); setShowPicker(false); setShowBookNav(false); }}>
      <Sidebar />
      <main className="main-content">

        {/* ── Header ─────────────────────────────────────────────────── */}
        <div className="page-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <button
              className="btn btn-ghost btn-icon"
              onClick={() => navigate(-1)}
              disabled={currentBookIdx <= 0 && chapterNum <= 1}
              title="Previous chapter"
            >
              <ChevronLeft size={15} />
            </button>
            <button
              className="btn btn-ghost"
              onClick={e => {
                e.stopPropagation();
                setNavBook(bookName);
                setShowPicker(false);
                setShowBookNav(v => !v);
              }}
              style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '6px 12px' }}
              title="Choose book & chapter"
            >
              <BookOpen size={15} style={{ color: 'var(--accent)' }} />
              <span className="page-title" style={{ margin: 0 }}>{bookName} {chapterNum}</span>
              <ChevronDown size={14} style={{ color: 'var(--text-muted)' }} />
            </button>
            <button
              className="btn btn-ghost btn-icon"
              onClick={() => navigate(1)}
              disabled={currentBookIdx === books.length - 1 && chapterNum >= maxChapters}
              title="Next chapter"
            >
              <ChevronRight size={15} />
            </button>
          </div>

          <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            {selectedTrans.length > 1 && (
              <button
                className="btn btn-ghost"
                style={{ display: 'flex', alignItems: 'center', gap: 5, fontSize: '0.78rem' }}
                onClick={e => { e.stopPropagation(); setCompareAligned(v => !v); }}
                title="Switch between side-by-side columns and verse-aligned comparison"
              >
                {compareAligned ? <Columns size={13} /> : <Rows size={13} />}
                {compareAligned ? 'Columns' : 'Verse Compare'}
              </button>
            )}
            <button
              className="btn btn-ghost"
              style={{ display: 'flex', alignItems: 'center', gap: 6 }}
              onClick={e => { e.stopPropagation(); setShowBookNav(false); setShowPicker(v => !v); }}
            >
              <Globe size={13} />
              Translations&nbsp;
              <span style={{ background: 'var(--accent-glow)', border: '1px solid var(--accent)', color: 'var(--accent)', borderRadius: 20, padding: '0 7px', fontSize: '0.72rem', fontWeight: 700 }}>
                {selectedTrans.length}
              </span>
            </button>
            <button className="btn btn-ghost btn-icon" title="Bookmark chapter"
              onClick={() => api.createBookmark({ book: bookName, chapter: chapterNum, label: `${bookName} ${chapterNum}` })}>
              <Bookmark size={14} />
            </button>
          </div>
        </div>

        {/* ── Book & Chapter Navigator ───────────────────────────────── */}
        {showBookNav && books.length > 0 && (
          <div
            style={{ padding: '14px 28px 16px', borderBottom: '1px solid var(--border)', background: 'var(--bg-2)' }}
            onClick={e => e.stopPropagation()}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <BookOpen size={14} style={{ color: 'var(--accent)' }} />
                <span style={{ fontWeight: 600, fontSize: '0.88rem' }}>Jump to Book &amp; Chapter</span>
                <input
                  value={bookSearch}
                  onChange={e => setBookSearch(e.target.value)}
                  placeholder="Filter books (e.g. Psalms, John, Romans)…"
                  style={{
                    background: 'var(--bg-3)', border: '1px solid var(--border)',
                    borderRadius: 8, color: 'var(--text-primary)', padding: '5px 10px',
                    fontSize: '0.8rem', outline: 'none', width: 240, fontFamily: 'inherit',
                  }}
                />
              </div>
              <button className="btn btn-ghost btn-icon" onClick={() => setShowBookNav(false)} style={{ width: 28, height: 28 }}>
                <X size={13} />
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16, maxHeight: 340 }}>
              {/* Books list */}
              <div style={{ overflowY: 'auto', paddingRight: 6, display: 'flex', flexDirection: 'column', gap: 12 }}>
                {(['OT', 'NT'] as const).map(testament => {
                  const list = books.filter(b =>
                    b.testament === testament &&
                    (!bookSearch.trim() || b.name.toLowerCase().includes(bookSearch.toLowerCase()) || b.abbrev.toLowerCase().includes(bookSearch.toLowerCase()))
                  );
                  if (list.length === 0) return null;
                  return (
                    <div key={testament}>
                      <div style={{ fontSize: '0.68rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 6 }}>
                        {testament === 'OT' ? 'Old Testament (39)' : 'New Testament (27)'}
                      </div>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
                        {list.map(b => (
                          <button
                            key={b.id}
                            className={`trans-tag ${navBook === b.name ? 'selected' : ''}`}
                            onClick={() => setNavBook(b.name)}
                          >
                            {b.name}
                          </button>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* Chapters grid for selected book */}
              <div style={{ borderLeft: '1px solid var(--border)', paddingLeft: 14, overflowY: 'auto' }}>
                <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--accent)', marginBottom: 8 }}>
                  {navBook} — Chapters
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(38px, 1fr))', gap: 5 }}>
                  {Array.from({ length: books.find(b => b.name === navBook)?.chapters ?? 1 }, (_, i) => i + 1).map(ch => (
                    <button
                      key={ch}
                      className={`trans-tag ${navBook === bookName && ch === chapterNum ? 'selected' : ''}`}
                      style={{ textAlign: 'center', padding: '5px 0' }}
                      onClick={() => {
                        setShowBookNav(false);
                        router.push(`/read/${encodeURIComponent(navBook)}/${ch}`);
                      }}
                    >
                      {ch}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ── Language / Translation Picker ──────────────────────────── */}
        {showPicker && allTranslations.length > 0 && (
          <LanguagePicker
            translations={allTranslations}
            selected={selectedTrans}
            maxSelect={4}
            onClose={() => setShowPicker(false)}
            onChange={setSelectedTrans}
          />
        )}

        {/* ── Reader body ─────────────────────────────────────────────── */}
        <div className="page-body">
          {loading ? (
            <div className={`reader-grid cols-${colCount}`}>
              {selectedTrans.map(t => (
                <div key={t} className="translation-panel">
                  <div className="translation-header">
                    <span className="translation-badge">{t}</span>
                  </div>
                  <div className="translation-body">
                    {Array.from({ length: 14 }).map((_, i) => (
                      <div key={i} className="shimmer" style={{ height: 16, marginBottom: 14, width: `${55 + (i * 13) % 45}%` }} />
                    ))}
                  </div>
                </div>
              ))}
            </div>
          ) : compareAligned && columns.length > 1 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {(() => {
                const verseNums = Array.from(
                  new Set(columns.flatMap(c => c.verses.map(v => v.verse)))
                ).sort((a, b) => a - b);
                return verseNums.map(vNum => (
                  <div
                    key={vNum}
                    className="card"
                    style={{ padding: '14px 18px' }}
                    onClick={e => handleVerseClick(e, vNum)}
                  >
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--accent)', marginBottom: 8 }}>
                      {bookName} {chapterNum}:{vNum}
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                      {columns.map(col => {
                        const v = col.verses.find(x => x.verse === vNum);
                        const isRtl = col.direction === 'rtl';
                        return (
                          <div
                            key={col.translation}
                            style={{
                              display: 'grid',
                              gridTemplateColumns: '110px 1fr',
                              gap: 12,
                              alignItems: 'baseline',
                              paddingBottom: 6,
                              borderBottom: '1px solid var(--border)',
                            }}
                          >
                            <div>
                              <span className="translation-badge">{col.translation}</span>
                              {col.language_name && (
                                <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)', marginTop: 2 }}>
                                  {col.language_name}
                                </div>
                              )}
                            </div>
                            <div
                              dir={isRtl ? 'rtl' : 'ltr'}
                              style={{
                                textAlign: isRtl ? 'right' : 'left',
                                fontFamily: isRtl ? '"Noto Serif Hebrew", "SBL Hebrew", serif' : 'Lora, serif',
                                lineHeight: 1.7,
                              }}
                            >
                              {v ? v.text : <span style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>—</span>}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ));
              })()}
            </div>
          ) : (
            <div className={`reader-grid cols-${colCount}`}>
              {columns.map(col => {
                const isRtl = col.direction === 'rtl';
                const meta  = allTranslations.find(t => t.id === col.translation);
                return (
                  <div key={col.translation} className="translation-panel">
                    <div className="translation-header">
                      <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                        <span className="translation-badge">{col.translation}</span>
                        {col.language_name && (
                          <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>
                            {col.language_name}
                            {isRtl && <span style={{ marginLeft: 4, opacity: 0.6 }}>↔ RTL</span>}
                          </span>
                        )}
                      </div>
                      <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                        {bookName} {chapterNum}
                      </span>
                    </div>

                    <div
                      className="translation-body"
                      dir={isRtl ? 'rtl' : 'ltr'}
                      style={{
                        textAlign:  isRtl ? 'right' : 'left',
                        fontFamily: isRtl ? '"Noto Serif Hebrew", "SBL Hebrew", serif' : 'inherit',
                        fontSize:   isRtl ? '1.05rem' : undefined,
                        lineHeight: isRtl ? 2 : undefined,
                      }}
                    >
                      {col.error ? (
                        <p style={{ color: 'var(--text-muted)', fontStyle: 'italic', fontSize: '0.85rem', padding: '12px 0' }}>
                          ⚠ {col.error}
                        </p>
                      ) : col.verses.length === 0 ? (
                        <p style={{ color: 'var(--text-muted)', fontStyle: 'italic', fontSize: '0.9rem' }}>
                          Translation not available for this passage.
                          {meta?.note && (
                            <span style={{ display: 'block', marginTop: 8, fontSize: '0.78rem', color: 'var(--accent)' }}>
                              💡 {meta.note}
                            </span>
                          )}
                        </p>
                      ) : (
                        col.verses.map(v => (
                          <span
                            key={v.verse}
                            className={[
                              'verse-block',
                              highlights[v.verse] ? `hl-${highlights[v.verse]}` : '',
                              notes[v.verse] ? 'has-note' : '',
                            ].join(' ')}
                            onClick={e => handleVerseClick(e, v.verse)}
                          >
                            <sup className="verse-num">{v.verse}</sup>
                            {v.text}{' '}
                          </span>
                        ))
                      )}

                      {/* ESV copyright notice */}
                      {col.translation === 'ESV' && col.verses.length > 0 && (
                        <p style={{ fontSize: '0.67rem', color: 'var(--text-muted)', marginTop: 18, borderTop: '1px solid var(--border)', paddingTop: 12 }}>
                          Scripture from ESV® Bible © 2001 Crossway.{' '}
                          <a href="https://www.esv.org" target="_blank" rel="noreferrer" style={{ color: 'var(--accent)' }}>esv.org</a>
                        </p>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* ── Verse context menu ──────────────────────────────────────── */}
        {verseCtx && (
          <div
            className="verse-menu"
            style={{ top: verseCtx.y, left: Math.min(verseCtx.x, (typeof window !== 'undefined' ? window.innerWidth : 800) - 210) }}
            onClick={e => e.stopPropagation()}
          >
            <div style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--text-muted)', padding: '4px 8px 2px' }}>
              Verse {verseCtx.verse}
            </div>
            <div className="color-swatches">
              {COLORS.map(c => (
                <button key={c} className={`color-swatch swatch-${c}`} title={`Highlight ${c}`}
                  onClick={() => applyHighlight(c)} />
              ))}
            </div>
            <button className="nav-item" style={{ fontSize: '0.8rem' }} onClick={openNote}>
              <StickyNote size={13} /> {notes[verseCtx.verse] ? 'Edit note' : 'Add note'}
            </button>
            {highlights[verseCtx.verse] && (
              <button className="nav-item" style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }} onClick={removeHighlight}>
                <X size={13} /> Remove highlight
              </button>
            )}
          </div>
        )}

        {/* ── Note modal ──────────────────────────────────────────────── */}
        {noteModal && (
          <div className="modal-overlay" onClick={() => setNoteModal(null)}>
            <div className="modal" onClick={e => e.stopPropagation()}>
              <h2 className="modal-title">📝 {bookName} {chapterNum}:{noteModal.verse}</h2>
              <textarea
                className="note-textarea"
                value={noteContent}
                onChange={e => setNoteContent(e.target.value)}
                placeholder="Write your note here…"
                autoFocus
              />
              <div style={{ display: 'flex', gap: 8, marginTop: 12, justifyContent: 'flex-end' }}>
                <button className="btn btn-ghost" onClick={() => setNoteModal(null)}>Cancel</button>
                <button className="btn btn-primary" onClick={saveNote}>
                  {saved ? <><Check size={13} /> Saved!</> : <><Check size={13} /> Save</>}
                </button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
