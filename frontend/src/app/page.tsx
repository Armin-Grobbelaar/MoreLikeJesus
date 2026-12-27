'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { BookOpen, StickyNote, Bookmark, Flame, ArrowRight, Calendar } from 'lucide-react';
import { api } from '@/lib/api';

export default function HomePage() {
  const router = useRouter();
  const [plan, setPlan]           = useState<any>(null);
  const [votd, setVotd]           = useState<any>(null);
  const [bookmarks, setBookmarks] = useState<any[]>([]);
  const [notes, setNotes]         = useState<any[]>([]);
  const [loading, setLoading]     = useState(true);

  useEffect(() => {
    Promise.all([
      api.getTodayReading().catch(() => null),
      api.getVerseOfTheDay('KJV', 'en').catch(() => null),
      api.getBookmarks().catch(() => []),
      api.getNotes().catch(() => []),
    ]).then(([p, v, b, n]) => {
      setPlan(p);
      setVotd(v);
      setBookmarks((b as any[])?.slice(0, 4) ?? []);
      setNotes((n as any[])?.slice(0, 4) ?? []);
      setLoading(false);
    });
  }, []);

  const pct = plan ? Math.round((plan.total_chapters_read / 1189) * 100) : 0;

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="main-content">
        <div className="page-header">
          <div>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
              {new Date().toLocaleDateString('en-ZA', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
            </p>
            <h1 className="page-title">Welcome back ✝</h1>
          </div>
          {plan?.streak_days > 0 && (
            <div className="streak-badge"><Flame size={13} /> {plan.streak_days} day streak</div>
          )}
        </div>

        <div className="page-body">
          {/* Stats */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: 14, marginBottom: 28 }}>
            {[
              { icon: BookOpen, val: plan?.total_chapters_read ?? 0, label: 'Chapters Read',  color: 'var(--accent)' },
              { icon: StickyNote, val: notes.length,                  label: 'Notes',          color: 'var(--accent-2)' },
              { icon: Bookmark, val: bookmarks.length,                label: 'Bookmarks',      color: 'var(--gold)' },
              { icon: Flame, val: plan?.streak_days ?? 0,             label: 'Day Streak',     color: '#fb923c' },
            ].map(({ icon: Icon, val, label, color }) => (
              <div key={label} className="stat-card">
                <Icon size={18} style={{ color }} />
                <div className="stat-value">{loading ? '—' : val}</div>
                <div className="stat-label">{label}</div>
              </div>
            ))}
          </div>

          {/* Progress */}
          <div className="glass-card" style={{ padding: 20, marginBottom: 22 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
              <span style={{ fontWeight: 600, fontSize: '0.88rem' }}>Bible Completion</span>
              <span style={{ color: 'var(--accent)', fontWeight: 700, fontSize: '0.88rem' }}>{pct}%</span>
            </div>
            <div className="progress-bar">
              <div className="progress-fill" style={{ width: `${pct}%` }} />
            </div>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: 8 }}>
              {plan?.total_chapters_read ?? 0} of 1,189 chapters read
            </p>
          </div>

          {/* Verse of the Day */}
          {votd && (
            <div className="glass-card" style={{ padding: 22, marginBottom: 22, borderColor: 'rgba(167,139,250,0.28)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                <span style={{ fontWeight: 700, fontSize: '0.75rem', color: 'var(--accent)', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
                  Verse of the Day · {votd.reference} ({votd.translation})
                </span>
                <button
                  className="btn btn-ghost"
                  style={{ fontSize: '0.75rem', padding: '3px 10px' }}
                  onClick={() => router.push(`/read/${encodeURIComponent(votd.book)}/${votd.chapter}`)}
                >
                  Read chapter <ArrowRight size={12} />
                </button>
              </div>
              <p style={{ fontFamily: 'Lora, serif', fontSize: '1.08rem', lineHeight: 1.7, color: 'var(--text-primary)' }}>
                &ldquo;{votd.text}&rdquo;
              </p>
            </div>
          )}

          {/* Today's reading */}
          {plan?.next_reading && (
            <div className="glass-card" style={{ padding: 22, marginBottom: 22 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 7, marginBottom: 8 }}>
                <Calendar size={15} style={{ color: 'var(--accent)' }} />
                <span style={{ fontWeight: 600, fontSize: '0.85rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.07em' }}>
                  Continue Reading
                </span>
              </div>
              <h2 style={{ fontFamily: 'Lora, serif', fontSize: '1.55rem', marginBottom: 14 }}>
                {plan.next_reading.book} {plan.next_reading.chapter}
              </h2>
              <button
                className="btn btn-primary"
                onClick={() => router.push(`/read/${encodeURIComponent(plan.next_reading.book)}/${plan.next_reading.chapter}`)}
              >
                Open chapter <ArrowRight size={13} />
              </button>
            </div>
          )}

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 18 }}>
            {/* Bookmarks */}
            <div className="glass-card" style={{ padding: 18 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                <span style={{ fontWeight: 600, fontSize: '0.88rem', display: 'flex', alignItems: 'center', gap: 6 }}>
                  <Bookmark size={14} style={{ color: 'var(--gold)' }} /> Bookmarks
                </span>
                <button className="btn btn-ghost" style={{ fontSize: '0.72rem', padding: '3px 9px' }}
                  onClick={() => router.push('/bookmarks')}>All</button>
              </div>
              {bookmarks.length === 0
                ? <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', fontStyle: 'italic' }}>No bookmarks yet.</p>
                : bookmarks.map((bm: any) => (
                  <div key={bm.id} className="search-result" style={{ marginBottom: 7 }}
                    onClick={() => router.push(`/read/${encodeURIComponent(bm.book)}/${bm.chapter}`)}>
                    <div style={{ fontWeight: 500, fontSize: '0.88rem' }}>{bm.book} {bm.chapter}{bm.verse ? `:${bm.verse}` : ''}</div>
                    {bm.label && <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>{bm.label}</div>}
                  </div>
                ))}
            </div>

            {/* Recent notes */}
            <div className="glass-card" style={{ padding: 18 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                <span style={{ fontWeight: 600, fontSize: '0.88rem', display: 'flex', alignItems: 'center', gap: 6 }}>
                  <StickyNote size={14} style={{ color: 'var(--accent)' }} /> Notes
                </span>
                <button className="btn btn-ghost" style={{ fontSize: '0.72rem', padding: '3px 9px' }}
                  onClick={() => router.push('/notes')}>All</button>
              </div>
              {notes.length === 0
                ? <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', fontStyle: 'italic' }}>No notes yet.</p>
                : notes.map((n: any) => (
                  <div key={n.id} className="search-result" style={{ marginBottom: 7 }}
                    onClick={() => router.push(`/read/${encodeURIComponent(n.book)}/${n.chapter}`)}>
                    <div style={{ fontWeight: 600, fontSize: '0.78rem', color: 'var(--accent)' }}>
                      {n.book} {n.chapter}{n.verse ? `:${n.verse}` : ''}
                    </div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: 2 }}>
                      {n.content.length > 70 ? n.content.slice(0, 70) + '…' : n.content}
                    </div>
                  </div>
                ))}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
