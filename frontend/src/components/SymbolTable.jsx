import React from 'react';

const TYPE_COLOR = { int: '#60a5fa', float: '#fb923c' };

const styles = {
  container: { display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden', borderRight: '1px solid #2d3154' },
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
  td: { padding: '5px 10px', borderBottom: '1px solid #1a1d2e' },
  typeBadge: (t) => ({
    display: 'inline-block',
    padding: '1px 6px',
    borderRadius: 3,
    fontSize: 10,
    fontWeight: 700,
    color: TYPE_COLOR[t] || '#94a3b8',
    border: `1px solid ${TYPE_COLOR[t] || '#2d3154'}`,
  }),
  location: { fontFamily: 'monospace', color: '#94a3b8', fontSize: 11 },
  scope: { color: '#64748b', fontSize: 11 },
  empty: { padding: 24, textAlign: 'center', color: '#4b5280', fontSize: 12 },
};

export default function SymbolTableView({ table }) {
  const entries = Object.entries(table);

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <span style={styles.title}>Symbol Table</span>
        <span style={styles.count}>{entries.length} symbols</span>
      </div>

      <div style={styles.tableWrapper}>
        {entries.length === 0
          ? <div style={styles.empty}>No symbols yet</div>
          : (
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Name</th>
                  <th style={styles.th}>Type</th>
                  <th style={styles.th}>Scope</th>
                  <th style={styles.th}>Addr</th>
                </tr>
              </thead>
              <tbody>
                {entries.map(([name, info], i) => (
                  <tr key={name} style={{ background: i % 2 === 0 ? 'transparent' : '#0d0f1a' }}>
                    <td style={{ ...styles.td, color: '#34d399', fontWeight: 600 }}>{name}</td>
                    <td style={styles.td}>
                      <span style={styles.typeBadge(info.type)}>{info.type}</span>
                    </td>
                    <td style={{ ...styles.td, ...styles.scope }}>{info.scope}</td>
                    <td style={{ ...styles.td, ...styles.location }}>{info.location}</td>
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
