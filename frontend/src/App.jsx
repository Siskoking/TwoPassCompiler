import React, { useState } from 'react';
import CodeEditor   from './components/CodeEditor';
import TokenTable   from './components/TokenTable';
import SymbolTableView from './components/SymbolTable';
import ASTView      from './components/ASTView';
import ErrorPanel   from './components/ErrorPanel';

const SAMPLE = `int x;
int y;
float result;
x = 10;
y = 3;
result = x + y * 2;
if (result > 15) {
    print("Result is large");
} else {
    print("Result is small");
}
while (x > 0) {
    x = x - 1;
}`;

const styles = {
  app: {
    fontFamily: "'Fira Code', 'Consolas', monospace",
    background: '#0f1117',
    color: '#e2e8f0',
    minHeight: '100vh',
    display: 'flex',
    flexDirection: 'column',
  },
  header: {
    padding: '12px 24px',
    background: '#1a1d2e',
    borderBottom: '1px solid #2d3154',
    display: 'flex',
    alignItems: 'center',
    gap: 12,
  },
  title: { margin: 0, fontSize: 18, fontWeight: 700, color: '#7c83f5' },
  subtitle: { fontSize: 12, color: '#64748b' },
  main: {
    flex: 1,
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gridTemplateRows: 'auto auto',
    gap: 1,
    background: '#1e2130',
    padding: 1,
  },
  cell: {
    background: '#13151f',
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden',
  },
  leftPanel: { gridRow: '1 / 3' },
  errorBar: {
    background: '#13151f',
    borderTop: '1px solid #2d3154',
  },
};

export default function App() {
  const [code, setCode]             = useState(SAMPLE);
  const [result, setResult]         = useState(null);
  const [loading, setLoading]       = useState(false);
  const [errorLines, setErrorLines] = useState(new Set());

  const compile = async () => {
    setLoading(true);
    try {
      const resp = await fetch('/compile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code }),
      });
      const data = await resp.json();
      setResult(data);

      // Collect lines that have any error for red highlighting in editor
      const lines = new Set();
      Object.values(data.errors || {}).forEach(arr =>
        arr.forEach(e => { if (e.line) lines.add(e.line); })
      );
      setErrorLines(lines);
    } catch (err) {
      setResult({ _networkError: err.message });
    }
    setLoading(false);
  };

  const allErrors = result
    ? [
        ...(result.errors?.lexical  || []),
        ...(result.errors?.syntax   || []),
        ...(result.errors?.semantic || []),
      ]
    : [];

  return (
    <div style={styles.app}>
      <header style={styles.header}>
        <span style={styles.title}>Two-Pass Compiler</span>
        <span style={styles.subtitle}>Lexer → Parser → Semantic Analysis</span>
      </header>

      <div style={styles.main}>
        {/* LEFT — editor spans both rows */}
        <div style={{ ...styles.cell, ...styles.leftPanel }}>
          <CodeEditor
            code={code}
            onChange={setCode}
            onCompile={compile}
            loading={loading}
            errorLines={errorLines}
          />
        </div>

        {/* TOP RIGHT — token table */}
        <div style={styles.cell}>
          <TokenTable tokens={result?.tokens || []} />
        </div>

        {/* BOTTOM RIGHT — symbol table + AST side-by-side */}
        <div style={{ ...styles.cell, display: 'grid', gridTemplateColumns: '1fr 1fr' }}>
          <SymbolTableView table={result?.symbol_table || {}} />
          <ASTView ast={result?.ast || null} />
        </div>
      </div>

      {/* BOTTOM — error console */}
      <div style={styles.errorBar}>
        <ErrorPanel errors={allErrors} networkError={result?._networkError} />
      </div>
    </div>
  );
}
