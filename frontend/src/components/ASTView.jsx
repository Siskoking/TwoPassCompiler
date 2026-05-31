import React, { useState } from 'react';

const NODE_COLORS = {
  Program:        '#7c83f5',
  Declaration:    '#c084fc',
  Assignment:     '#60a5fa',
  BinaryOp:       '#34d399',
  Condition:      '#34d399',
  LogicalOp:      '#34d399',
  IfStatement:    '#f59e0b',
  WhileStatement: '#f59e0b',
  PrintStatement: '#fb923c',
  ThenBlock:      '#fcd34d',
  ElseBlock:      '#fcd34d',
  Body:           '#fcd34d',
  Identifier:     '#94a3b8',
  IntLiteral:     '#f59e0b',
  FloatLiteral:   '#f59e0b',
  StringLiteral:  '#fb923c',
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
  treeWrapper: { flex: 1, overflowY: 'auto', padding: '8px 4px', fontFamily: "'Fira Code', monospace", fontSize: 12 },
  empty: { padding: 24, textAlign: 'center', color: '#4b5280', fontSize: 12 },
};

function TreeNode({ node, prefix = '', isLast = true, depth = 0 }) {
  const [collapsed, setCollapsed] = useState(false);
  if (!node) return null;

  const color  = NODE_COLORS[node.type] || '#e2e8f0';
  const hasKids = node.children && node.children.length > 0;
  const connector = isLast ? '└── ' : '├── ';
  const childPfx  = prefix + (isLast ? '    ' : '│   ');

  const label = node.value
    ? `${node.type}: ${node.value}`
    : node.type;

  return (
    <div style={{ whiteSpace: 'pre', lineHeight: '1.7' }}>
      <span style={{ color: '#2d3154' }}>{prefix}{connector}</span>
      <span
        style={{ color, cursor: hasKids ? 'pointer' : 'default', userSelect: 'none' }}
        onClick={() => hasKids && setCollapsed(c => !c)}
        title={node.line ? `Line ${node.line}` : undefined}
      >
        {hasKids ? (collapsed ? '▶ ' : '▼ ') : '  '}{label}
        {node.line ? <span style={{ color: '#4b5280', fontSize: 10 }}> :{node.line}</span> : null}
      </span>

      {hasKids && !collapsed && node.children.map((child, i) => (
        <TreeNode
          key={i}
          node={child}
          prefix={childPfx}
          isLast={i === node.children.length - 1}
          depth={depth + 1}
        />
      ))}
    </div>
  );
}

export default function ASTView({ ast }) {
  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <span style={styles.title}>AST</span>
        {ast && <span style={{ fontSize: 11, color: '#64748b' }}>click nodes to collapse</span>}
      </div>

      <div style={styles.treeWrapper}>
        {!ast
          ? <div style={styles.empty}>No AST yet</div>
          : <TreeNode node={ast} prefix='' isLast={true} />
        }
      </div>
    </div>
  );
}
