'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { Trash2, BookOpen, Bookmark } from 'lucide-react';
import { api } from '@/lib/api';

export default function BookmarksPage() {
  const router = useRouter();
  const [bookmarks, setBookmarks] = useState<any[]>([]);
  const [loading,   setLoading]   = useState(true);

  useEffect(() => {
    api.getBookmarks()
      .then((b: any) => { setBookmarks(b); setLoading(false); })
      .catch(() => setLoading(false));
  }, []);

  const remove = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    await api.deleteBookmark(id);
    setBookmarks(prev => prev.filter(b => b.id !== id));
  };

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="main-content">
        <div className="page-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Bookmark size={18} style={{ color: 'var(--gold)' }} />
            <h1 className="page-title">Bookmarks</h1>
          </div>
          <span style={{ color: 'var(--text-muted)', fontSize: '0.82rem' }}>
            {bookmarks.length} saved
          </span>
        </div>

        <div className="page-body">
          {loading && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(240px,1fr))', gap: 12 }}>
              {[1,2,3,4].map(i => <div key={i} className="shimmer" style={{ height: 90, borderRadius: 'var(--radius)' }} />)}
            </div>
          )}

          {!loading && bookmarks.length === 0 && (
            <div style={{ textAlign: 'center', paddingTop: 60 }}>
              <Bookmark size={40} style={{ color: 'var(--text-muted)', margin: '0 auto 12px' }} />
              <p style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>
                No bookmarks yet. Tap the bookmark icon while reading to save a place.
              </p>
            </div>
          )}

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))', gap: 12 }}>
            {bookmarks.map(bm => (
              <div key={bm.id} className="card" style={{ cursor: 'pointer', transition: 'all 0.18s' }}
                onClick={() => router.push(`/read/${encodeURIComponent(bm.book)}/${bm.chapter}`)}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <div style={{ fontWeight: 700, fontSize: '1rem', fontFamily: 'Lora, serif' }}>
                      {bm.book} {bm.chapter}{bm.verse ? `:${bm.verse}` : ''}
                    </div>
                    {bm.label && (
                      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: 3 }}>{bm.label}</div>
                    )}
                  </div>
                  <button className="btn btn-ghost btn-icon" onClick={e => remove(bm.id, e)}>
                    <Trash2 size={13} />
                  </button>
                </div>
                <div style={{ marginTop: 12, display: 'flex', alignItems: 'center', gap: 5,
                  color: 'var(--accent)', fontSize: '0.78rem', fontWeight: 600 }}>
                  <BookOpen size={12} /> Read chapter
                </div>
                {bm.created_at && (
                  <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)', marginTop: 6 }}>
                    {new Date(bm.created_at).toLocaleDateString('en-ZA', { month: 'short', day: 'numeric' })}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}
