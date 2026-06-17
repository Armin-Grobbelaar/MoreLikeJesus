'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { Flame, CheckCircle, ArrowRight, Calendar, TrendingUp } from 'lucide-react';
import { api } from '@/lib/api';

export default function PlanPage() {
  const router  = useRouter();
  const [plan,    setPlan]    = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [marking, setMarking] = useState(false);

  const loadPlan = () => {
    api.getTodayReading()
      .then((p: any) => { setPlan(p); setLoading(false); })
      .catch(() => setLoading(false));
  };

  useEffect(loadPlan, []);

  const markDone = async () => {
    if (!plan?.next_reading) return;
    setMarking(true);
    try {
      await api.markComplete(plan.next_reading.book, plan.next_reading.chapter);
      loadPlan();
    } finally { setMarking(false); }
  };

  const pct = plan ? Math.min(plan.percent_complete ?? 0, 100) : 0;

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="main-content">
        <div className="page-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Calendar size={18} style={{ color: 'var(--accent)' }} />
            <h1 className="page-title">Reading Plan</h1>
          </div>
          {plan?.streak_days > 0 && (
            <div className="streak-badge"><Flame size={13} /> {plan.streak_days} day streak!</div>
          )}
        </div>

        <div className="page-body">
          {/* Stats */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 14, marginBottom: 28 }}>
            <div className="stat-card">
              <Calendar size={18} style={{ color: 'var(--accent)' }} />
              <div className="stat-value">{loading ? '—' : plan?.total_chapters_read ?? 0}</div>
              <div className="stat-label">Chapters Read</div>
            </div>
            <div className="stat-card">
              <Flame size={18} style={{ color: '#fb923c' }} />
              <div className="stat-value">{loading ? '—' : plan?.streak_days ?? 0}</div>
              <div className="stat-label">Day Streak</div>
            </div>
            <div className="stat-card">
              <TrendingUp size={18} style={{ color: '#4ade80' }} />
              <div className="stat-value">{loading ? '—' : `${pct}%`}</div>
              <div className="stat-label">Complete</div>
            </div>
          </div>

          {/* Progress bar */}
          {!loading && (
            <div className="glass-card" style={{ padding: 20, marginBottom: 24 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
                <span style={{ fontWeight: 600, fontSize: '0.88rem' }}>Bible Completion</span>
                <span style={{ color: 'var(--accent)', fontWeight: 700, fontSize: '0.88rem' }}>{pct}%</span>
              </div>
              <div className="progress-bar" style={{ height: 8 }}>
                <div className="progress-fill" style={{ width: `${pct}%` }} />
              </div>
              <p style={{ fontSize: '0.74rem', color: 'var(--text-muted)', marginTop: 8 }}>
                {plan?.total_chapters_read ?? 0} of {plan?.total_chapters ?? 1189} chapters — Chronological plan
              </p>
            </div>
          )}

          {/* Today's reading card */}
          {!loading && plan?.next_reading && (
            <div className="glass-card" style={{ padding: 26, marginBottom: 24 }}>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', textTransform: 'uppercase',
                letterSpacing: '0.09em', fontWeight: 700, marginBottom: 8 }}>Today&apos;s Reading</p>
              <h2 style={{ fontFamily: 'Lora, serif', fontSize: '1.9rem', marginBottom: 18 }}>
                {plan.next_reading.book} {plan.next_reading.chapter}
              </h2>
              <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                <button className="btn btn-primary"
                  onClick={() => router.push(`/read/${encodeURIComponent(plan.next_reading.book)}/${plan.next_reading.chapter}`)}>
                  Read now <ArrowRight size={13} />
                </button>
                <button className="btn btn-ghost" onClick={markDone} disabled={marking}>
                  <CheckCircle size={13} /> {marking ? 'Marking…' : 'Mark complete'}
                </button>
              </div>
            </div>
          )}

          {!loading && !plan?.next_reading && (
            <div className="glass-card" style={{ padding: 36, textAlign: 'center' }}>
              <CheckCircle size={52} style={{ color: '#4ade80', margin: '0 auto 14px' }} />
              <h2 style={{ fontFamily: 'Lora, serif', fontSize: '1.5rem', marginBottom: 8 }}>
                All caught up! 🎉
              </h2>
              <p style={{ color: 'var(--text-muted)' }}>You&apos;ve completed the entire reading plan. Incredible work!</p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
