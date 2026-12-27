'use client';
import { useState, useMemo } from 'react';
import { Check, Search, X, Globe } from 'lucide-react';

export interface Translation {
  id: string;
  name: string;
  language: string;
  language_name: string;
  direction: string;
  offline: boolean;
  available?: boolean;
  verse_count?: number;
  note?: string;
  copyright?: string;
}

interface Props {
  translations: Translation[];
  selected: string[];
  maxSelect?: number;
  onClose: () => void;
  onChange: (selected: string[]) => void;
}

const LANGUAGE_ORDER = [
  'English', 'Afrikaans', 'Hebrew', 'Greek (NT only)', 'Greek (Modern)',
  'German', 'French', 'Dutch', 'Spanish', 'Chinese',
  'Haitian Creole', 'Armenian', 'Esperanto', 'Czech', 'Danish', 'Estonian',
];

export function LanguagePicker({ translations, selected, maxSelect = 4, onClose, onChange }: Props) {
  const [search, setSearch] = useState('');
  const [showUnseeded, setShowUnseeded] = useState(false);

  const grouped = useMemo(() => {
    const q = search.toLowerCase();
    const filtered = translations.filter(t => {
      if (!showUnseeded && t.available === false) return false;
      return !q || t.name.toLowerCase().includes(q) || t.language_name.toLowerCase().includes(q) || t.id.toLowerCase().includes(q);
    });
    const map = new Map<string, Translation[]>();
    filtered.forEach(t => {
      const g = t.language_name || 'Other';
      if (!map.has(g)) map.set(g, []);
      map.get(g)!.push(t);
    });
    // Sort groups by our preferred order
    const sorted = new Map<string, Translation[]>();
    LANGUAGE_ORDER.forEach(lang => { if (map.has(lang)) sorted.set(lang, map.get(lang)!); });
    map.forEach((v, k) => { if (!sorted.has(k)) sorted.set(k, v); });
    return sorted;
  }, [translations, search, showUnseeded]);

  const toggle = (id: string) => {
    if (selected.includes(id)) {
      if (selected.length > 1) onChange(selected.filter(s => s !== id));
    } else {
      if (selected.length >= maxSelect) {
        onChange([...selected.slice(1), id]);
      } else {
        onChange([...selected, id]);
      }
    }
  };

  return (
    <div style={{ padding: '14px 28px 10px', borderBottom: '1px solid var(--border)', background: 'var(--bg-2)' }}
      onClick={e => e.stopPropagation()}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 7 }}>
          <Globe size={14} style={{ color: 'var(--accent)' }} />
          <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>
            Select Translations
          </span>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', background: 'var(--bg-3)', padding: '2px 8px', borderRadius: 20 }}>
            {selected.length}/{maxSelect}
          </span>
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: 5, fontSize: '0.72rem', color: 'var(--text-muted)', cursor: 'pointer', marginLeft: 8 }}>
            <input type="checkbox" checked={showUnseeded} onChange={e => setShowUnseeded(e.target.checked)} />
            Show unseeded / external
          </label>
        </div>
        <button className="btn btn-ghost btn-icon" onClick={onClose} style={{ width: 28, height: 28 }}>
          <X size={13} />
        </button>
      </div>

      {/* Search */}
      <div style={{ position: 'relative', marginBottom: 12 }}>
        <Search size={13} style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Search languages or translations…"
          style={{
            width: '100%', background: 'var(--bg-3)', border: '1px solid var(--border)',
            borderRadius: 8, color: 'var(--text-primary)', padding: '6px 10px 6px 30px',
            fontSize: '0.82rem', outline: 'none', fontFamily: 'inherit',
          }}
        />
      </div>

      {/* Selected pills */}
      {selected.length > 0 && (
        <div style={{ display: 'flex', gap: 5, flexWrap: 'wrap', marginBottom: 10 }}>
          {selected.map(id => {
            const t = translations.find(x => x.id === id);
            return (
              <span key={id} style={{
                display: 'inline-flex', alignItems: 'center', gap: 5,
                background: 'var(--accent-glow)', border: '1px solid var(--accent)',
                color: 'var(--accent)', borderRadius: 20, padding: '3px 10px',
                fontSize: '0.75rem', fontWeight: 600,
              }}>
                {t?.direction === 'rtl' && <span style={{ fontSize: '0.65rem' }}>↔</span>}
                {id}
                <button onClick={() => toggle(id)} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'inherit', padding: 0, lineHeight: 1 }}>×</button>
              </span>
            );
          })}
        </div>
      )}

      {/* Language groups */}
      <div style={{ maxHeight: 340, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 14, paddingBottom: 4, scrollbarWidth: 'thin' }}>
        {Array.from(grouped.entries()).map(([lang, trans]) => (
          <div key={lang}>
            <div style={{ fontSize: '0.65rem', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--text-muted)', marginBottom: 6 }}>
              {lang}
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
              {trans.map(t => {
                const isSelected = selected.includes(t.id);
                return (
                  <button
                    key={t.id}
                    title={t.name + (t.note ? '\n⚠ ' + t.note : '') + (!t.offline ? '\n🌐 Requires internet' : '')}
                    onClick={() => toggle(t.id)}
                    style={{
                      display: 'inline-flex', alignItems: 'center', gap: 4,
                      padding: '4px 10px', borderRadius: 20, fontSize: '0.77rem', fontWeight: 600,
                      cursor: 'pointer', fontFamily: 'inherit', transition: 'all 0.15s',
                      background: isSelected ? 'var(--accent-glow)' : 'var(--bg-glass)',
                      border: `1.5px solid ${isSelected ? 'var(--accent)' : 'var(--border)'}`,
                      color: isSelected ? 'var(--accent)' : 'var(--text-secondary)',
                    }}
                  >
                    {isSelected && <Check size={10} />}
                    {t.direction === 'rtl' && <span style={{ fontSize: '0.6rem', opacity: 0.7 }}>RTL</span>}
                    {t.id}
                    {!t.offline && <span style={{ fontSize: '0.6rem', opacity: 0.6 }}>🌐</span>}
                    {t.note && <span style={{ fontSize: '0.6rem', opacity: 0.6 }}>⚠</span>}
                  </button>
                );
              })}
            </div>
          </div>
        ))}
        {grouped.size === 0 && (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', fontStyle: 'italic', padding: '12px 0' }}>
            No translations match &quot;{search}&quot;
          </p>
        )}
      </div>

      <p style={{ fontSize: '0.65rem', color: 'var(--text-muted)', marginTop: 10 }}>
        🌐 = requires internet &nbsp;|&nbsp; ⚠ = optional import &nbsp;|&nbsp; RTL = right-to-left script &nbsp;|&nbsp; max {maxSelect} columns
      </p>
    </div>
  );
}
