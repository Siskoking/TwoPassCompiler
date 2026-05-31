import React, { useState } from 'react';

const ERROR_STYLES = {
  lexical:  { color: '#fb923c', label: 'LEXICAL',  badge: '#7c2d12' },
  syntax:   { color: '#f87171', label: 'SYNTAX',   badge: '#7f1d1d' },
  semantic: { color: '#fbbf24', label: 'SEMANTIC', badge: '#78350f' },
};

const styles = {
  container: { display: 'flex', flexDirection: 'column', maxHeight: 180 },
  header: {
    padding: '6px 12px',
    borderBottom: '1px solid #2d3154',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  title: { fontSize: 11, fontWeight: 600, color: '#7c83f5', textTransform: 'uppercase', letterSpacing: 1 },
  errorCount: (n) => ({ fontSize: 11, color: n > 0 ? '#f87171' : '#34d399', fontWeight: 600 }),
  scrollArea: { overflowY: 'auto', flex: 1, padding: '4px 0' },
  row: {
    display: 'flex',
    alignItems: 'flex-start',
    gap: 8,
    padding: '3px 12px',
    fontSize: 12,
    fontFamily: "'Fira Code', monospace",
    borderBottom: '1px solid #1a1d2e',
  },
  badge: (type) => ({
    display: 'inline-block',
    padding: '0px 6px',
    borderRadius: 3,
    fontSize: 10,
    fontWeight: 700,
    background: (ERROR_STYLES[type] || {}).badge || '#1e293b',
    color: (ERROR_STYLES[type] || {}).color || '#94a3b8',
    whiteSpace: 'nowrap',
    marginTop: 1,
  }),
  lineTag: { color: '#64748b', whiteSpace: 'nowrap' },
  msg: (type) => ({ color: (ERROR_STYLES[type] || {}).color || '#e2e8f0', flex: 1 }),
  ok: { padding: '8px 12px', fontSize: 12, color: '#34d399' },
  filterRow: { display: 'flex', gap: 6, padding: '4px 12px', borderBottom: '1px solid #1a1d2e' },
  filterBtn: (active, color) => ({
    padding: '1px 8px',
    borderRadius: 4,
    border: 'none',
    cursor: 'pointer',
    fontSize: 10,
    fontWeight: 600,
    background: active ? color : '#1e2130',
    color: active ? '#fff' : '#94a3b8',
  }),
};

export default function ErrorPanel({ errors, networkError }) {
  const [filter, setFilter] = useState('ALL');

  if (networkError) {
    return (
      <div style={styles.container}>
        <div style={styles.header}><span style={styles.title}>Error Console</span></div>
        <div style={{ ...styles.ok, color: '#f87171' }}>
          Network error: {networkError} — is the Flask server running on port 5000?
        </div>
      </div>
    );
  }

  const counts = {
    lexical:  errors.filter(e => e.type === 'lexical').length,
    syntax:   errors.filter(e => e.type === 'syntax').length,
    semantic: errors.filter(e => e.type === 'semantic').length,
  };
  const shown = filter === 'ALL' ? errors : errors.filter(e => e.type === filter);

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <span style={styles.title}>Error Console</span>
        <span style={styles.errorCount(errors.length)}>
          {errors.length === 0 ? '✓ No errors' : `${errors.length} error${errors.length > 1 ? 's' : ''}`}
        </span>
      </div>

      <div style={styles.filterRow}>
        {['ALL', 'syntax', 'lexical', 'semantic'].map(f => (
          <button
            key={f}
            style={styles.filterBtn(filter === f, (ERROR_STYLES[f] || {}).badge || '#6366f1')}
            onClick={() => setFilter(f)}
          >
            {f.toUpperCase()} {f !== 'ALL' && counts[f] !== undefined ? `(${counts[f]})` : ''}
          </button>
        ))}
      </div>

      <div style={styles.scrollArea}>
        {errors.length === 0
          ? <div style={styles.ok}>Compilation successful — no errors detected.</div>
          : shown.map((e, i) => (
            <div key={i} style={styles.row}>
              <span style={styles.badge(e.type)}>{(ERROR_STYLES[e.type] || {}).label || e.type.toUpperCase()}</span>
              {e.line ? <span style={styles.lineTag}>Line {e.line}</span> : null}
              <span style={styles.msg(e.type)}>{e.message}</span>
            </div>
          ))
        }
      </div>
    </div>
  );
}
