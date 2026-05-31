"""
app.py — Flask REST API for the two-pass compiler.

Single endpoint:
  POST /compile   { "code": "<source>" }
  → { "tokens": [...], "symbol_table": {...}, "ast": {...}, "errors": {...} }

CORS is enabled so the React dev server (port 3000) can call this directly.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS

from lexer  import Lexer
from parser import Parser
from semantic import SemanticAnalyzer

app = Flask(__name__)
CORS(app)


@app.route("/compile", methods=["POST"])
def compile_source():
    body = request.get_json(force=True, silent=True) or {}
    source_code = body.get("code", "")

    # ── Pass 1: Lexical analysis ───────────────────────────────────────────
    lex = Lexer(source_code)
    tokens, lex_symbol_table, lex_errors = lex.tokenize()

    # ── Pass 2: Parsing ────────────────────────────────────────────────────
    parser = Parser(tokens)
    ast, parse_errors = parser.parse()

    # ── Semantic analysis ──────────────────────────────────────────────────
    sa = SemanticAnalyzer()
    sem_errors, sem_symbol_table = sa.analyze(ast)

    # Merge symbol tables: semantic pass has authoritative scope info;
    # fall back to lexer-detected entries for identifiers not re-declared.
    merged_symbol_table = {**lex_symbol_table, **sem_symbol_table}

    return jsonify({
        "tokens":       tokens,
        "symbol_table": merged_symbol_table,
        "ast":          ast,
        "errors": {
            "lexical":  lex_errors,
            "syntax":   parse_errors,
            "semantic": sem_errors,
        },
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
