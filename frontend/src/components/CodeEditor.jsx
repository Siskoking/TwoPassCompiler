import React, { useRef, useEffect } from 'react';

const TOKEN_COLORS = {
  KEYWORD:        '#c084fc',
  IDENTIFIER:     '#34d399',
  INT_LITERAL:    '#f59e0b',
  FLOAT_LITERAL:  '#f59e0b',
  STRING_LITERAL: '#fb923c',
  OPERATOR:       '#60a5fa',
  DELIMITER:      '#94a3b8',
};

const styles = {
  container: {
    display: 'flex',
    flexDirection: 'column',
    height: '100%',
    padding: 12,
    gap: 8,
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 4,
  },
  sectionTitle: { fontSize: 11, fontWeight: 600, color: '#7c83f5', textTransform: 'uppercase', letterSpacing: 1 },
  editorWrapper: {
    flex: 1,
    position: 'relative',
    borderRadius: 6,
    border: '1px solid #2d3154',
    overflow: 'hidden',
    display: 'flex',
  },
  lineNumbers: {
    background: '#0d0f1a',
    color: '#4b5280',
    padding: '12px 8px',
    textAlign: 'right',
    fontSize: 13,
    lineHeight: '1.6',
    userSelect: 'none',
    minWidth: 38,
    borderRight: '1px solid #2d3154',
    whiteSpace: 'pre',
    overflowY: 'hidden',
  },
  textarea: {
    flex: 1,
    background: '#0d0f1a',
    color: '#e2e8f0',
    border: 'none',
    outline: 'none',
    resize: 'none',
    fontFamily: "'Fira Code', 'Consolas', monospace",
    fontSize: 13,
    lineHeight: '1.6',
    padding: '12px',
    tabSize: 4,
    whiteSpace: 'pre',
    overflowWrap: 'normal',
    overflowX: 'auto',
  },
  compileBtn: {
    background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
    color: '#fff',
    border: 'none',
    borderRadius: 6,
    padding: '8px 20px',
    fontSize: 13,
    fontWeight: 600,
    cursor: 'pointer',
    letterSpacing: 0.5,
  },
  legend: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '6px 12px',
    fontSize: 10,
    marginTop: 4,
  },
  legendItem: (color) => ({
    display: 'flex',
    alignItems: 'center',
    gap: 4,
    color: '#94a3b8',
  }),
  legendDot: (color) => ({
    width: 8,
    height: 8,
    borderRadius: '50%',
    background: color,
    display: 'inline-block',
  }),
};

export default function CodeEditor({ code, onChange, onCompile, loading, errorLines }) {
  const textareaRef = useRef(null);
  const lineNumRef  = useRef(null);

  const lineCount = (code.match(/\n/g) || []).length + 1;
  const lineNums  = Array.from({ length: lineCount }, (_, i) => i + 1).join('\n');

  // Keep line-numbers scrolled in sync with textarea
  const syncScroll = () => {
    if (lineNumRef.current && textareaRef.current) {
      lineNumRef.current.scrollTop = textareaRef.current.scrollTop;
    }
  };

  // Highlight error lines in textarea via a background trick (CSS linear-gradient)
  const buildBackground = () => {
    if (!errorLines || errorLines.size === 0) return undefined;
    const lineH = 1.6; // em  (matches lineHeight)
    const gradStops = [];
    [...errorLines].forEach(ln => {
      const top    = `${(ln - 1) * lineH}em`;
      const bottom = `${ln * lineH}em`;
      gradStops.push(`rgba(239,68,68,0.15) ${top}`, `rgba(239,68,68,0.15) ${bottom}`);
    });
    if (gradStops.length === 0) return undefined;
    return `repeating-linear-gradient(to bottom, transparent, transparent, ${gradStops.join(', ')}, transparent)`;
  };

  const handleKeyDown = (e) => {
    // Allow tab insertion instead of focus change
    if (e.key === 'Tab') {
      e.preventDefault();
      const ta  = e.target;
      const s   = ta.selectionStart;
      const end = ta.selectionEnd;
      const newVal = code.slice(0, s) + '    ' + code.slice(end);
      onChange(newVal);
      requestAnimationFrame(() => { ta.selectionStart = ta.selectionEnd = s + 4; });
    }
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <span style={styles.sectionTitle}>Source Code</span>
        <button
          style={{ ...styles.compileBtn, opacity: loading ? 0.6 : 1 }}
          onClick={onCompile}
          disabled={loading}
        >
          {loading ? 'Compiling…' : '▶  Compile'}
        </button>
      </div>

      <div style={styles.editorWrapper}>
        <div ref={lineNumRef} style={styles.lineNumbers}>{lineNums}</div>
        <textarea
          ref={textareaRef}
          style={{ ...styles.textarea, backgroundImage: buildBackground() }}
          value={code}
          onChange={e => onChange(e.target.value)}
          onScroll={syncScroll}
          onKeyDown={handleKeyDown}
          spellCheck={false}
          autoComplete="off"
          autoCorrect="off"
        />
      </div>

      <div style={styles.legend}>
        {Object.entries(TOKEN_COLORS).map(([type, color]) => (
          <span key={type} style={styles.legendItem(color)}>
            <span style={styles.legendDot(color)} />
            {type}
          </span>
        ))}
      </div>
    </div>
  );
}
