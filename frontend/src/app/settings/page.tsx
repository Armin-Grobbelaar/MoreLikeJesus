'use client';
import { useState, useEffect } from 'react';
import { Sidebar } from '@/components/Sidebar';
import { Check, Monitor, BookOpen, Type } from 'lucide-react';
import { api, Translation } from '@/lib/api';

const FONT_SIZES   = ['small', 'medium', 'large', 'xlarge'] as const;
const FONT_SIZE_PX = { small: '0.9rem', medium: '1.05rem', large: '1.2rem', xlarge: '1.35rem' } as const;
const READER_FONTS = ['Lora', 'Georgia', 'Inter', 'serif'];
const FALLBACK_TRANS = ['KJV', 'ASV', 'BBE', 'BSB', 'Darby', 'YLT'];
const PARA_COLS    = ['1', '2', '3', '4'];

export default function SettingsPage() {
  const [fontSize,      setFontSize]      = useState<typeof FONT_SIZES[number]>('medium');
  const [readerFont,    setReaderFont]    = useState('Lora');
  const [defaultTrans,  setDefaultTrans]  = useState('KJV');
  const [defaultCols,   setDefaultCols]   = useState('2');
  const [availTrans,    setAvailTrans]    = useState<string[]>(FALLBACK_TRANS);
  const [saved,         setSaved]         = useState(false);

  useEffect(() => {
    setFontSize((localStorage.getItem('bible-font-size') as any) || 'medium');
    setReaderFont(localStorage.getItem('bible-reader-font') || 'Lora');
    setDefaultTrans(localStorage.getItem('bible-default-trans') || 'KJV');
    setDefaultCols(localStorage.getItem('bible-default-cols') || '2');
    api.getTranslations()
      .then((list: Translation[]) => {
        const ids = list.filter(t => t.available !== false).map(t => t.id);
        if (ids.length > 0) setAvailTrans(ids);
      })
      .catch(() => {});
  }, []);

  const save = () => {
    localStorage.setItem('bible-font-size',    fontSize);
    localStorage.setItem('bible-reader-font',  readerFont);
    localStorage.setItem('bible-default-trans', defaultTrans);
    localStorage.setItem('bible-default-cols',  defaultCols);
    document.documentElement.style.setProperty('--reader-font-size', FONT_SIZE_PX[fontSize]);
    setSaved(true);
    setTimeout(() => setSaved(false), 2200);
  };

  const Section = ({ title, icon, children }: { title: string; icon: React.ReactNode; children: React.ReactNode }) => (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 14 }}>
        {icon}
        <h3 style={{ fontWeight: 600, fontSize: '0.95rem' }}>{title}</h3>
      </div>
      {children}
    </div>
  );

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="main-content">
        <div className="page-header">
          <h1 className="page-title">Settings</h1>
        </div>
        <div className="page-body">
          <div style={{ maxWidth: 580, display: 'flex', flexDirection: 'column', gap: 18 }}>

            <Section title="Font Size" icon={<Type size={16} style={{ color: 'var(--accent)' }} />}>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                {FONT_SIZES.map(s => (
                  <button key={s} className={`trans-tag ${fontSize === s ? 'selected' : ''}`}
                    onClick={() => setFontSize(s)} style={{ fontSize: FONT_SIZE_PX[s] }}>{s}</button>
                ))}
              </div>
            </Section>

            <Section title="Reader Font" icon={<BookOpen size={16} style={{ color: 'var(--accent-2)' }} />}>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                {READER_FONTS.map(f => (
                  <button key={f} className={`trans-tag ${readerFont === f ? 'selected' : ''}`}
                    onClick={() => setReaderFont(f)} style={{ fontFamily: f }}>{f}</button>
                ))}
              </div>
            </Section>

            <Section title="Default Columns" icon={<Monitor size={16} style={{ color: 'var(--gold)' }} />}>
              <div style={{ display: 'flex', gap: 8 }}>
                {PARA_COLS.map(c => (
                  <button key={c} className={`trans-tag ${defaultCols === c ? 'selected' : ''}`}
                    onClick={() => setDefaultCols(c)}>{c} col{c !== '1' ? 's' : ''}</button>
                ))}
              </div>
              <p style={{ fontSize: '0.74rem', color: 'var(--text-muted)', marginTop: 10 }}>
                Number of translation columns in the parallel reader.
              </p>
            </Section>

            <Section title="Default Translation" icon={<BookOpen size={16} style={{ color: '#4ade80' }} />}>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                {availTrans.map(t => (
                  <button key={t} className={`trans-tag ${defaultTrans === t ? 'selected' : ''}`}
                    onClick={() => setDefaultTrans(t)}>{t}</button>
                ))}
              </div>
            </Section>

            {/* ESV Notice */}
            <div className="card" style={{ background: 'var(--bg-3)', borderColor: 'rgba(167,139,250,0.2)' }}>
              <h3 style={{ fontWeight: 600, fontSize: '0.9rem', marginBottom: 8 }}>ESV Copyright Notice</h3>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: 1.72 }}>
                Scripture quotations are from the ESV® Bible (The Holy Bible, English Standard Version®),
                © 2001 by Crossway, a publishing ministry of Good News Publishers.
                Used by permission. All rights reserved.{' '}
                <a href="https://www.esv.org" target="_blank" rel="noreferrer"
                  style={{ color: 'var(--accent)' }}>esv.org</a>
              </p>
            </div>

            <button className="btn btn-primary" style={{ alignSelf: 'flex-start', minWidth: 130 }} onClick={save}>
              {saved ? <><Check size={14} /> Saved!</> : 'Save Settings'}
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}
