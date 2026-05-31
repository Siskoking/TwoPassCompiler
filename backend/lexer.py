"""
lexer.py — Pass 1 of the two-pass compiler.

Reads raw source code and produces a flat list of tokens plus a symbol table.
No third-party lexer libraries are used; every rule is coded by hand.
"""

import re

# ── Token type constants ────────────────────────────────────────────────────

KEYWORDS = {"int", "float", "if", "else", "while", "print"}

# Operator patterns ordered longest-match first so '==' is found before '='.
OPERATOR_PATTERNS = [
    ("==", "OPERATOR"),
    ("!=", "OPERATOR"),
    ("<=", "OPERATOR"),
    (">=", "OPERATOR"),
    ("&&", "OPERATOR"),
    ("||", "OPERATOR"),
    ("+",  "OPERATOR"),
    ("-",  "OPERATOR"),
    ("*",  "OPERATOR"),
    ("/",  "OPERATOR"),
    ("=",  "OPERATOR"),
    ("<",  "OPERATOR"),
    (">",  "OPERATOR"),
]

DELIMITERS = set(";,(){}[]")


class LexerError(Exception):
    """Raised for lexical errors; carries the source line number."""
    def __init__(self, message: str, line: int):
        super().__init__(message)
        self.line = line
        self.message = message


class Lexer:
    """
    Hand-coded lexical analyser.

    Usage:
        lex = Lexer(source_code)
        tokens, symbol_table, errors = lex.tokenize()
    """

    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.tokens: list[dict] = []
        self.errors: list[dict] = []
        # symbol_table maps identifier name → {type, scope, location}
        self.symbol_table: dict[str, dict] = {}
        self._mem_counter = 1          # fake memory address counter
        self._last_keyword: str | None = None  # tracks "int"/"float" for typing

    # ── Public entry point ─────────────────────────────────────────────────

    def tokenize(self):
        """
        Drive the lexer over the entire source string.

        Returns (tokens, symbol_table, errors).
        """
        while self.pos < len(self.source):
            self._next_token()

        return self.tokens, self.symbol_table, self.errors

    # ── Internal helpers ───────────────────────────────────────────────────

    def _peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        return self.source[idx] if idx < len(self.source) else ""

    def _advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
        return ch

    def _emit(self, token: str, ttype: str):
        self.tokens.append({"line": self.line, "token": token, "type": ttype})

    def _error(self, msg: str):
        self.errors.append({"type": "lexical", "message": msg, "line": self.line})

    # ── Token dispatch ─────────────────────────────────────────────────────

    def _next_token(self):
        ch = self._peek()

        # Whitespace
        if ch in " \t\r\n":
            self._advance()
            return

        # Line comment  //
        if ch == "/" and self._peek(1) == "/":
            while self.pos < len(self.source) and self._peek() != "\n":
                self._advance()
            return

        # String literal
        if ch == '"':
            self._read_string()
            return

        # Float or integer literal
        if ch.isdigit():
            self._read_number()
            return

        # Identifier or keyword
        if ch.isalpha() or ch == "_":
            self._read_word()
            return

        # Multi-char / single-char operators (longest match)
        for op, ttype in OPERATOR_PATTERNS:
            if self.source[self.pos: self.pos + len(op)] == op:
                for _ in op:
                    self._advance()
                self._emit(op, ttype)
                return

        # Delimiter
        if ch in DELIMITERS:
            self._advance()
            self._emit(ch, "DELIMITER")
            return

        # Unknown character → lexical error
        self._error(f"Unknown character '{ch}'")
        self._advance()

    # ── Specific token readers ─────────────────────────────────────────────

    def _read_string(self):
        start_line = self.line
        self._advance()  # consume opening "
        buf = []
        while self.pos < len(self.source):
            ch = self._peek()
            if ch == '"':
                self._advance()  # consume closing "
                self._emit('"' + "".join(buf) + '"', "STRING_LITERAL")
                return
            if ch == "\n":
                # newline inside string → unclosed
                break
            buf.append(self._advance())
        # Reached end of source / newline without closing quote
        self._error(f"Unclosed string literal starting at line {start_line}")

    def _read_number(self):
        buf = []
        dot_count = 0
        while self.pos < len(self.source) and (self._peek().isdigit() or self._peek() == "."):
            ch = self._advance()
            if ch == ".":
                dot_count += 1
            buf.append(ch)

        lexeme = "".join(buf)

        if dot_count > 1:
            self._error(f"Malformed number '{lexeme}'")
            return

        ttype = "FLOAT_LITERAL" if dot_count == 1 else "INT_LITERAL"
        self._emit(lexeme, ttype)

    def _read_word(self):
        buf = []
        while self.pos < len(self.source) and (self._peek().isalnum() or self._peek() == "_"):
            buf.append(self._advance())
        word = "".join(buf)

        if word in KEYWORDS:
            self._emit(word, "KEYWORD")
            # Remember the last type-keyword so we can annotate the symbol table
            if word in ("int", "float"):
                self._last_keyword = word
            else:
                self._last_keyword = None
        else:
            self._emit(word, "IDENTIFIER")
            # Register in the symbol table the first time we see the identifier
            # right after a type keyword (i.e., this is a declaration).
            if self._last_keyword and word not in self.symbol_table:
                addr = f"0x{self._mem_counter:04X}"
                self.symbol_table[word] = {
                    "type": self._last_keyword,
                    "scope": "global",
                    "location": addr,
                }
                self._mem_counter += 1
            self._last_keyword = None
