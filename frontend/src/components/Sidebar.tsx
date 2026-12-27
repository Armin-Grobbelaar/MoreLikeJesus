'use client';
import { usePathname, useRouter } from 'next/navigation';
import { BookOpen, Search, StickyNote, Bookmark, Sun, Moon, Coffee, Settings, Calendar, Home, Languages } from 'lucide-react';
import { useState, useEffect } from 'react';

const NAV = [
  { label: 'Home',         icon: Home,      href: '/',            section: 'main' },
  { label: 'Read',         icon: BookOpen,  href: '/read/Genesis/1', section: 'main' },
  { label: 'Search',       icon: Search,    href: '/search',      section: 'main' },
  { label: 'Notes',        icon: StickyNote,href: '/notes',       section: 'main' },
  { label: 'Bookmarks',    icon: Bookmark,  href: '/bookmarks',   section: 'main' },
  { label: 'Reading Plan', icon: Calendar,  href: '/plan',        section: 'main' },
  { label: 'Interlinear',  icon: Languages, href: '/interlinear', section: 'study' },
  { label: 'Settings',     icon: Settings,  href: '/settings',    section: 'main' },
];

const THEMES = [
  { id: 'dark',  icon: Moon,   label: 'Dark'  },
  { id: 'light', icon: Sun,    label: 'Light' },
  { id: 'sepia', icon: Coffee, label: 'Sepia' },
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const [theme, setTheme] = useState('dark');

  useEffect(() => {
    const saved = localStorage.getItem('bible-theme') || 'dark';
    setTheme(saved);
    document.documentElement.setAttribute('data-theme', saved);
  }, []);

  const applyTheme = (t: string) => {
    setTheme(t);
    document.documentElement.setAttribute('data-theme', t);
    localStorage.setItem('bible-theme', t);
  };

  const isActive = (href: string) => {
    if (href === '/') return pathname === '/';
    const base = '/' + href.split('/')[1];
    return pathname.startsWith(base);
  };

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <div className="logo-icon">✝</div>
        <h1>MoreLikeJesus</h1>
      </div>

      <nav className="sidebar-nav">
        <div className="nav-section-label">Navigate</div>
        {NAV.filter(i => i.section === 'main' && i.label !== 'Settings').map(item => {
          const Icon = item.icon;
          return (
            <button
              key={item.href}
              className={`nav-item ${isActive(item.href) ? 'active' : ''}`}
              onClick={() => router.push(item.href)}
            >
              <Icon size={15} />
              {item.label}
            </button>
          );
        })}

        <div className="nav-section-label" style={{ marginTop: 14 }}>Study Tools</div>
        {NAV.filter(i => i.section === 'study').map(item => {
          const Icon = item.icon;
          return (
            <button
              key={item.href}
              className={`nav-item ${isActive(item.href) ? 'active' : ''}`}
              onClick={() => router.push(item.href)}
            >
              <Icon size={15} />
              {item.label}
            </button>
          );
        })}

        <div className="nav-section-label" style={{ marginTop: 14 }}>System</div>
        <button
          className={`nav-item ${isActive('/settings') ? 'active' : ''}`}
          onClick={() => router.push('/settings')}
        >
          <Settings size={15} />
          Settings
        </button>

        <div className="nav-section-label" style={{ marginTop: 14 }}>Theme</div>
        {THEMES.map(t => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              className={`nav-item ${theme === t.id ? 'active' : ''}`}
              onClick={() => applyTheme(t.id)}
            >
              <Icon size={15} />
              {t.label}
            </button>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <p style={{ fontSize: '0.62rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
          ESV® Bible © 2001 Crossway.{' '}
          <a href="https://www.esv.org" target="_blank" rel="noreferrer" style={{ color: 'var(--accent)' }}>
            esv.org
          </a>
        </p>
      </div>
    </aside>
  );
}
