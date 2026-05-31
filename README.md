# Two-Pass Compiler

A fully hand-coded two-pass compiler with an interactive web UI built with **React + Flask**.  
No compiler-generator tools are used (no Lex, Yacc, ANTLR, PLY, lark) — every lexer rule and grammar production is implemented from scratch in Python.

---

## What Is This?

This project implements a complete compiler front-end for a simple programming language that supports:

- Variable declarations (`int`, `float`)
- Arithmetic expressions with correct operator precedence (`+ - * /`)
- Comparison and logical operators (`== != < > <= >= && ||`)
- Control flow: `if / else`, `while`
- Output statement: `print("...")`

The compiler runs in two passes:

| Pass | Module | What it does |
|------|--------|-------------|
| **Pass 1** | `lexer.py` | Reads raw source code character-by-character and emits a stream of typed tokens. Detects lexical errors (unknown characters, malformed numbers, unclosed strings). |
| **Pass 2** | `parser.py` | Consumes the token stream with a recursive-descent parser and builds an Abstract Syntax Tree (AST). Detects syntax errors (missing semicolons, mismatched brackets, bad expressions). |
| — | `semantic.py` | Walks the AST and checks for undeclared variables, duplicate declarations, and type mismatches. |
| — | `symbol_table.py` | Scope-stacked symbol table with fake memory addresses. |
| — | `app.py` | Flask REST API that ties everything together and serves results to the React UI. |

The React frontend shows all four compiler artefacts side-by-side:
- Token stream (colour-coded by token type)
- Symbol table (name / type / scope / address)
- AST (interactive collapsible tree)
- Error console (lexical / syntax / semantic errors with line numbers)

---

## Sample Language

```c
int x;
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
}
```

---

## Project Structure

```
compiler-project/
├── backend/
│   ├── app.py           Flask REST API  (POST /compile)
│   ├── lexer.py         Pass 1 — hand-coded lexer
│   ├── parser.py        Pass 2 — recursive-descent parser + AST builder
│   ├── semantic.py      Semantic analyser (scope, type checking)
│   ├── symbol_table.py  Scope-stacked symbol table
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.jsx
│   │   └── components/
│   │       ├── CodeEditor.jsx    Code input with line numbers & error highlights
│   │       ├── TokenTable.jsx    Filtered, colour-coded token stream table
│   │       ├── SymbolTable.jsx   Symbol table with types and addresses
│   │       ├── ASTView.jsx       Collapsible AST tree view
│   │       └── ErrorPanel.jsx    Colour-coded error console
│   └── package.json
└── README.md
```

---

## How to Run

### Prerequisites

- Python 3.10+
- Node.js 18+ and npm

---

### 1 — Start the Flask backend

```bash
cd backend
pip install -r requirements.txt
python3 app.py
```

The API will be available at `http://localhost:5000`.

---

### 2 — Start the React frontend

Open a **second terminal**:

```bash
cd frontend
npm install
npm start
```

The app will open automatically at **http://localhost:3000**.  
All `/compile` requests are proxied to Flask on port 5000 (configured in `package.json`).

---

### 3 — Use the compiler

1. Type or paste source code in the left editor panel.
2. Click **▶ Compile**.
3. The token stream, symbol table, AST, and any errors appear instantly on the right.

---

## API Reference

### `POST /compile`

**Request body:**
```json
{ "code": "int x;\nx = 10;" }
```

**Response:**
```json
{
  "tokens": [
    {"line": 1, "token": "int", "type": "KEYWORD"},
    {"line": 1, "token": "x",   "type": "IDENTIFIER"},
    {"line": 1, "token": ";",   "type": "DELIMITER"},
    ...
  ],
  "symbol_table": {
    "x": {"type": "int", "scope": "global", "location": "0x0001"}
  },
  "ast": {
    "type": "Program",
    "value": null,
    "children": [ ... ],
    "line": 1
  },
  "errors": {
    "lexical":  [],
    "syntax":   [],
    "semantic": []
  }
}
```

---

## Error Detection Examples

| Category | Erroneous Input | Error Message |
|----------|----------------|---------------|
| **Lexical** | `int x@;` | Unknown character '@' |
| **Lexical** | `12.34.56` | Malformed number '12.34.56' |
| **Lexical** | `"unclosed` | Unclosed string literal |
| **Syntax** | `int x` *(no semicolon)* | Expected ';' but found '...' |
| **Syntax** | `if result > 0 {` *(no parens)* | Expected '(' but found 'result' |
| **Semantic** | `y = x + 1;` *(y not declared)* | Undeclared variable 'y' |
| **Semantic** | `int x; int x;` | Duplicate declaration of variable 'x' |
| **Semantic** | `int x; x = 3.14;` | Type mismatch: cannot assign float to int |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Compiler back-end | Pure Python (no libraries) |
| REST API | Flask + Flask-CORS |
| Frontend | React 18 |
| Styling | Inline CSS (dark theme) |
