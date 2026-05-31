import React, { useState } from 'react';

const TYPE_COLORS = {
  KEYWORD:        { bg: '#312e81', fg: '#c084fc' },
  IDENTIFIER:     { bg: '#064e3b', fg: '#34d399' },
  INT_LITERAL:    { bg: '#451a03', fg: '#f59e0b' },
  FLOAT_LITERAL:  { bg: '#451a03', fg: '#f59e0b' },
  STRING_LITERAL: { bg: '#431407', fg: '#fb923c' },
  OPERATOR:       { bg: '#1e3a5f', fg: '#60a5fa' },
  DELIMITER:      { bg: '#1e293b', fg: '#94a3b8' },
};

const styles = {
  container: { display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' },
  header: {
    padding: '8px 12px',
    borderBottom: '1px solid #2d3154',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  title: { fontSize: 11, fontWeight: 600, color: '#7c83f5', textTransform: 'uppercase', letterSpacing: 1 },
  count: { fontSize: 11, color: '#64748b' },
  tableWrapper: { flex: 1, overflowY: 'auto' },
  table: { width: '100%', borderCollapse: 'collapse', fontSize: 12 },
  th: {
    padding: '6px 10px',
    textAlign: 'left',
    background: '#0d0f1a',
    color: '#64748b',
    fontWeight: 600,
    position: 'sticky',
    top: 0,
    borderBottom: '1px solid #2d3154',
    fontSize: 11,
  },
  td: { padding: '4px 10px', borderBottom: '1px solid #1a1d2e', verticalAlign: 'middle' },
  badge: (type) => ({
    display: 'inline-block',
    padding: '2px 6px',
    borderRadius: 4,
    fontSize: 10,
    fontWeight: 700,
    background: (TYPE_COLORS[type] || { bg: '#1e293b' }).bg,
    color:      (TYPE_COLORS[type] || { fg: '#94a3b8' }).fg,
  }),
  lineNum: { color: '#4b5280', fontSize: 11 },
  empty: { padding: 24, textAlign: 'center', color: '#4b5280', fontSize: 12 },
  filterRow: { display: 'flex', gap: 6, padding: '6px 12px', flexWrap: 'wrap', borderBottom: '1px solid #2d3154' },
  filterBtn: (active) => ({
    padding: '2px 8px',
    borderRadius: 4,
    border: 'none',
    cursor: 'pointer',
    fontSize: 10,
    fontWeight: 600,
    background: active ? '#6366f1' : '#1e2130',
    color: active ? '#fff' : '#94a3b8',
  }),
};

export default function TokenTable({ tokens }) {
  const [filter, setFilter] = useState('ALL');

  const types = ['ALL', ...Object.keys(TYPE_COLORS)];
  const shown = filter === 'ALL' ? tokens : tokens.filter(t => t.type === filter);

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <span style={styles.title}>Token Stream</span>
        <span style={styles.count}>{tokens.length} tokens</span>
      </div>

      <div style={styles.filterRow}>
        {types.map(t => (
          <button key={t} style={styles.filterBtn(filter === t)} onClick={() => setFilter(t)}>
            {t}
          </button>
        ))}
      </div>

      <div style={styles.tableWrapper}>
        {shown.length === 0
          ? <div style={styles.empty}>{tokens.length === 0 ? 'No tokens yet — hit Compile' : 'No matches'}</div>
          : (
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Line</th>
                  <th style={styles.th}>Token</th>
                  <th style={styles.th}>Type</th>
                </tr>
              </thead>
              <tbody>
                {shown.map((t, i) => (
                  <tr key={i} style={{ background: i % 2 === 0 ? 'transparent' : '#0d0f1a' }}>
                    <td style={{ ...styles.td, ...styles.lineNum }}>{t.line}</td>
                    <td style={{ ...styles.td, color: (TYPE_COLORS[t.type] || {}).fg || '#e2e8f0', fontWeight: 500 }}>
                      {t.token}
                    </td>
                    <td style={styles.td}>
                      <span style={styles.badge(t.type)}>{t.type}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )
        }
      </div>
    </div>
  );
}
