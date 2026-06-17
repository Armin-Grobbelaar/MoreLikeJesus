'use client';
import { useState } from 'react';

export interface Word {
  id: number;
  word_num: number;
  book_number: number;
  chapter: number;
  verse: number;
  original: string;
  translit: string | null;
  strongs: string | null;
  grammar_code: string | null;
  grammar_en: string | null;
  gloss_en: string | null;
  gloss_af: string | null;
  gloss_de: string | null;
  gloss_fr: string | null;
  gloss_nl: string | null;
  lemma: string | null;
  direction: string;
}

interface Props {
  word: Word;
  isHebrew: boolean;
  activeGlossLang: string;
  onStrongsClick?: (strongs: string) => void;
}

const LANG_FLAGS: Record<string, string> = {
  af: '🇿🇦', de: '🇩🇪', fr: '🇫🇷', nl: '🇳🇱', en: '🇬🇧',
};
const LANG_NAMES: Record<string, string> = {
  af: 'Afrikaans', de: 'Duits', fr: 'Frans', nl: 'Nederlands', en: 'Engels',
};

function getGloss(word: Word, lang: string): string | null {
  if (lang === 'af') return word.gloss_af;
  if (lang === 'de') return word.gloss_de;
  if (lang === 'fr') return word.gloss_fr;
  if (lang === 'nl') return word.gloss_nl;
  return word.gloss_en;
}

export function WordCard({ word, isHebrew, activeGlossLang, onStrongsClick }: Props) {
  const [open, setOpen] = useState(false);

  const primaryGloss = getGloss(word, activeGlossLang) ?? word.gloss_en ?? '—';
  const hasStrongs = !!word.strongs;
  const isParticle = !word.gloss_en || word.gloss_en === '~';

  return (
    <div
      className={`word-card ${open ? 'word-card--open' : ''} ${isParticle ? 'word-card--particle' : ''}`}
      onClick={() => setOpen(o => !o)}
      title={`Click for morphology — ${word.strongs ?? ''}`}
    >
      {/* Original script */}
      <div
        className="word-card__original"
        style={{
          direction:  isHebrew ? 'rtl' : 'ltr',
          fontFamily: isHebrew
            ? '"Noto Serif Hebrew", "SBL Hebrew", serif'
            : '"Noto Serif", "GFS Didot", serif',
          fontSize: isHebrew ? '1.35rem' : '1.2rem',
        }}
      >
        {word.original}
      </div>

      {/* Transliteration */}
      {word.translit && (
        <div className="word-card__translit">{word.translit}</div>
      )}

      {/* Primary gloss */}
      <div className="word-card__gloss">{primaryGloss}</div>

      {/* Strong's badge */}
      {hasStrongs && (
        <button
          className="word-card__strongs"
          onClick={e => {
            e.stopPropagation();
            onStrongsClick?.(word.strongs!);
          }}
          title={`Look up all occurrences of ${word.strongs}`}
        >
          {word.strongs}
        </button>
      )}

      {/* Expanded popup */}
      {open && (
        <div className="word-card__popup" onClick={e => e.stopPropagation()}>
          <div className="word-card__popup-title">
            <span style={{
              fontFamily: isHebrew ? '"Noto Serif Hebrew", serif' : '"Noto Serif", serif',
              fontSize: '1.1rem',
              direction: isHebrew ? 'rtl' : 'ltr',
            }}>
              {word.original}
            </span>
            {word.strongs && (
              <span className="word-card__strongs word-card__strongs--lg">
                {word.strongs}
              </span>
            )}
          </div>

          {word.translit && (
            <p className="word-card__popup-translit">/{word.translit}/</p>
          )}

          {/* Morphology */}
          {word.grammar_en && (
            <div className="word-card__popup-section">
              <span className="word-card__popup-label">Morfologie / Morphology</span>
              <span className="word-card__popup-value">{word.grammar_en}</span>
            </div>
          )}

          {/* All glosses */}
          <div className="word-card__popup-section">
            <span className="word-card__popup-label">Vertalings / Translations</span>
            <div className="word-card__glosses">
              {(['en', 'af', 'de', 'fr', 'nl'] as const).map(lang => {
                const gloss = getGloss(word, lang);
                if (!gloss || gloss === '~') return null;
                return (
                  <div key={lang} className={`word-card__gloss-row ${activeGlossLang === lang ? 'word-card__gloss-row--active' : ''}`}>
                    <span className="word-card__gloss-flag">{LANG_FLAGS[lang]}</span>
                    <span className="word-card__gloss-lang">{LANG_NAMES[lang]}</span>
                    <span className="word-card__gloss-text">{gloss}</span>
                  </div>
                );
              })}
            </div>
          </div>

          {word.lemma && (
            <div className="word-card__popup-section">
              <span className="word-card__popup-label">Lemma</span>
              <span className="word-card__popup-value" style={{
                fontFamily: isHebrew ? '"Noto Serif Hebrew", serif' : '"Noto Serif", serif',
                direction: isHebrew ? 'rtl' : 'ltr',
              }}>{word.lemma}</span>
            </div>
          )}

          <button
            className="word-card__popup-close"
            onClick={() => setOpen(false)}
          >
            ✕
          </button>
        </div>
      )}
    </div>
  );
}
