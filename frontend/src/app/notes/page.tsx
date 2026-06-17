'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { Trash2, ExternalLink, StickyNote } from 'lucide-react';
import { api } from '@/lib/api';

export default function NotesPage() {
  const router  = useRouter();
  const [notes,   setNotes]   = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter,  setFilter]  = useState('');

  useEffect(() => {
    api.getNotes()
      .then((n: any) => { setNotes(n); setLoading(false); })
      .catch(() => setLoading(false));
  }, []);

  const deleteNote = async (id: string) => {
    await api.deleteNote(id);
    setNotes(prev => prev.filter(n => n.id !== id));
  };

  const filtered = filter
    ? notes.filter(n =>
        n.content.toLowerCase().includes(filter.toLowerCase()) ||
        n.book.toLowerCase().includes(filter.toLowerCase())
      )
    : notes;

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="main-content">
        <div className="page-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <StickyNote size={18} style={{ color: 'var(--accent)' }} />
            <h1 className="page-title">My Notes</h1>
          </div>
          <span style={{ color: 'var(--text-muted)', fontSize: '0.82rem' }}>
            {notes.length} note{notes.length !== 1 ? 's' : ''}
          </span>
        </div>

        <div className="page-body">
          {notes.length > 3 && (
            <div style={{ position: 'relative', marginBottom: 18 }}>
              <input
                className="search-input"
                style={{ paddingLeft: 16 }}
                value={filter}
                onChange={e => setFilter(e.target.value)}
                placeholder="Filter notes…"
              />
            </div>
          )}

          {loading && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {[1,2,3].map(i => <div key={i} className="shimmer" style={{ height: 90 }} />)}
            </div>
          )}

          {!loading && filtered.length === 0 && (
            <div style={{ textAlign: 'center', paddingTop: 60 }}>
              <StickyNote size={40} style={{ color: 'var(--text-muted)', margin: '0 auto 12px' }} />
              <p style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>
                {filter ? 'No notes match your filter.' : 'No notes yet. Tap a verse while reading to add one.'}
              </p>
            </div>
          )}

          <div style={{ display: 'flex', flexDirection: 'column', gap: 11 }}>
            {filtered.map(n => (
              <div key={n.id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
                  <div>
                    <span style={{ fontWeight: 700, color: 'var(--accent)', fontSize: '0.82rem' }}>
                      {n.book} {n.chapter}{n.verse ? `:${n.verse}` : ''}
                    </span>
                    <span style={{ color: 'var(--text-muted)', fontSize: '0.72rem', marginLeft: 8 }}>({n.translation})</span>
                  </div>
                  <div style={{ display: 'flex', gap: 5 }}>
                    <button className="btn btn-ghost btn-icon" title="Open passage"
                      onClick={() => router.push(`/read/${encodeURIComponent(n.book)}/${n.chapter}`)}>
                      <ExternalLink size={13} />
                    </button>
                    <button className="btn btn-ghost btn-icon" title="Delete note"
                      onClick={() => deleteNote(n.id)}>
                      <Trash2 size={13} />
                    </button>
                  </div>
                </div>
                <p style={{ fontFamily: 'Lora, serif', lineHeight: 1.75, fontSize: '0.94rem', color: 'var(--text-secondary)' }}>
                  {n.content}
                </p>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                  {n.created_at ? new Date(n.created_at).toLocaleDateString('en-ZA', { year: 'numeric', month: 'short', day: 'numeric' }) : ''}
                </span>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}
