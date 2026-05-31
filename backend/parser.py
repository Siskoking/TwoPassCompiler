"""
parser.py — Pass 2 of the two-pass compiler.

Implements a hand-coded recursive-descent parser that consumes the token
stream produced by the lexer and builds an Abstract Syntax Tree (AST)
represented as nested Python dicts.

BNF summary (see README for the full grammar):
  program     ::= statement*
  statement   ::= declaration | assignment | if_stmt | while_stmt | print_stmt
  declaration ::= ("int"|"float") IDENTIFIER ";"
  assignment  ::= IDENTIFIER "=" expression ";"
  if_stmt     ::= "if" "(" condition ")" "{" statement* "}" ["else" "{" statement* "}"]
  while_stmt  ::= "while" "(" condition ")" "{" statement* "}"
  print_stmt  ::= "print" "(" STRING_LITERAL ")" ";"
  condition   ::= expression comp_op expression (logic_op condition)*
  expression  ::= term (("+"|"-") term)*
  term        ::= factor (("*"|"/") factor)*
  factor      ::= NUMBER | IDENTIFIER | "(" expression ")"
"""


class ParseError(Exception):
    """Raised for syntax errors; carries the source line number."""
    def __init__(self, message: str, line: int):
        super().__init__(message)
        self.line = line
        self.message = message


def _node(ntype: str, value=None, children=None, line: int = 0) -> dict:
    """Convenience constructor for AST nodes."""
    return {
        "type": ntype,
        "value": value,
        "children": children or [],
        "line": line,
    }


class Parser:
    """
    Recursive-descent parser.

    Usage:
        p = Parser(tokens)
        ast, errors = p.parse()
    """

    COMP_OPS  = {"==", "!=", "<", ">", "<=", ">="}
    LOGIC_OPS = {"&&", "||"}

    def __init__(self, tokens: list[dict]):
        # Filter out any token types we never want to parse (shouldn't exist
        # after the lexer, but be defensive).
        self.tokens = [t for t in tokens if t["type"] not in ("WHITESPACE", "COMMENT")]
        self.pos = 0
        self.errors: list[dict] = []

    # ── Public entry point ─────────────────────────────────────────────────

    def parse(self):
        """Parse the full token stream and return (ast_dict, errors_list)."""
        program_node = _node("Program", line=1)
        while not self._at_end():
            try:
                stmt = self._statement()
                if stmt:
                    program_node["children"].append(stmt)
            except ParseError as e:
                self._record_error(e.message, e.line)
                self._synchronize()
        return program_node, self.errors

    # ── Token stream helpers ───────────────────────────────────────────────

    def _peek(self) -> dict | None:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def _peek_value(self) -> str:
        t = self._peek()
        return t["token"] if t else ""

    def _peek_type(self) -> str:
        t = self._peek()
        return t["type"] if t else ""

    def _peek_line(self) -> int:
        t = self._peek()
        return t["line"] if t else 0

    def _advance(self) -> dict:
        t = self.tokens[self.pos]
        self.pos += 1
        return t

    def _at_end(self) -> bool:
        return self.pos >= len(self.tokens)

    def _expect(self, value: str) -> dict:
        """Consume and return a token that must have the given value."""
        t = self._peek()
        if t and t["token"] == value:
            return self._advance()
        line = t["line"] if t else 0
        found = t["token"] if t else "end of input"
        raise ParseError(f"Expected '{value}' but found '{found}'", line)

    def _expect_type(self, ttype: str, description: str = "") -> dict:
        """Consume and return a token that must have the given type."""
        t = self._peek()
        if t and t["type"] == ttype:
            return self._advance()
        line = t["line"] if t else 0
        found = t["token"] if t else "end of input"
        label = description or ttype
        raise ParseError(f"Expected {label} but found '{found}'", line)

    def _record_error(self, msg: str, line: int):
        self.errors.append({"type": "syntax", "message": msg, "line": line})

    def _synchronize(self):
        """Panic-mode recovery: skip tokens until we find a statement boundary."""
        while not self._at_end():
            if self._peek_value() in (";", "}", "{"):
                self._advance()
                return
            if self._peek_type() == "KEYWORD" and self._peek_value() in (
                "int", "float", "if", "while", "print"
            ):
                return
            self._advance()

    # ── Grammar rules ──────────────────────────────────────────────────────

    def _statement(self) -> dict | None:
        t = self._peek()
        if t is None:
            return None

        val = t["token"]
        ttype = t["type"]

        if ttype == "KEYWORD" and val in ("int", "float"):
            return self._declaration()
        if ttype == "KEYWORD" and val == "if":
            return self._if_stmt()
        if ttype == "KEYWORD" and val == "while":
            return self._while_stmt()
        if ttype == "KEYWORD" and val == "print":
            return self._print_stmt()
        if ttype == "IDENTIFIER":
            return self._assignment()

        raise ParseError(f"Unexpected token '{val}'", t["line"])

    # ── Declaration ────────────────────────────────────────────────────────

    def _declaration(self) -> dict:
        type_tok = self._advance()           # "int" or "float"
        id_tok   = self._expect_type("IDENTIFIER", "variable name")
        self._expect(";")

        node = _node("Declaration", value=type_tok["token"], line=type_tok["line"])
        node["children"].append(_node("Identifier", value=id_tok["token"], line=id_tok["line"]))
        return node

    # ── Assignment ─────────────────────────────────────────────────────────

    def _assignment(self) -> dict:
        id_tok = self._advance()             # IDENTIFIER
        self._expect("=")
        expr   = self._expression()
        self._expect(";")

        node = _node("Assignment", line=id_tok["line"])
        node["children"].append(_node("Identifier", value=id_tok["token"], line=id_tok["line"]))
        node["children"].append(expr)
        return node

    # ── If / else ──────────────────────────────────────────────────────────

    def _if_stmt(self) -> dict:
        if_tok = self._advance()             # "if"
        self._expect("(")
        cond = self._condition()
        self._expect(")")
        self._expect("{")
        then_body = self._block()
        self._expect("}")

        node = _node("IfStatement", line=if_tok["line"])
        node["children"].append(cond)
        then_node = _node("ThenBlock", line=if_tok["line"])
        then_node["children"] = then_body
        node["children"].append(then_node)

        # Optional else
        if not self._at_end() and self._peek_value() == "else":
            self._advance()                  # "else"
            self._expect("{")
            else_body = self._block()
            self._expect("}")
            else_node = _node("ElseBlock", line=if_tok["line"])
            else_node["children"] = else_body
            node["children"].append(else_node)

        return node

    # ── While ──────────────────────────────────────────────────────────────

    def _while_stmt(self) -> dict:
        while_tok = self._advance()          # "while"
        self._expect("(")
        cond = self._condition()
        self._expect(")")
        self._expect("{")
        body = self._block()
        self._expect("}")

        node = _node("WhileStatement", line=while_tok["line"])
        node["children"].append(cond)
        body_node = _node("Body", line=while_tok["line"])
        body_node["children"] = body
        node["children"].append(body_node)
        return node

    # ── Print ──────────────────────────────────────────────────────────────

    def _print_stmt(self) -> dict:
        print_tok = self._advance()          # "print"
        self._expect("(")
        str_tok = self._expect_type("STRING_LITERAL", "string literal")
        self._expect(")")
        self._expect(";")

        node = _node("PrintStatement", line=print_tok["line"])
        node["children"].append(_node("StringLiteral", value=str_tok["token"], line=str_tok["line"]))
        return node

    # ── Block (list of statements) ─────────────────────────────────────────

    def _block(self) -> list:
        stmts = []
        while not self._at_end() and self._peek_value() != "}":
            try:
                s = self._statement()
                if s:
                    stmts.append(s)
            except ParseError as e:
                self._record_error(e.message, e.line)
                self._synchronize()
        return stmts

    # ── Condition ──────────────────────────────────────────────────────────

    def _condition(self) -> dict:
        left = self._expression()

        if self._peek_value() not in self.COMP_OPS:
            line = self._peek_line()
            found = self._peek_value() or "end of input"
            raise ParseError(f"Expected comparison operator but found '{found}'", line)

        op_tok = self._advance()
        right = self._expression()

        node = _node("Condition", value=op_tok["token"], line=op_tok["line"])
        node["children"] = [left, right]

        # Chain logical operators  (cond && cond || cond …)
        while not self._at_end() and self._peek_value() in self.LOGIC_OPS:
            logic_tok = self._advance()
            next_cond = self._condition()
            wrapper = _node("LogicalOp", value=logic_tok["token"], line=logic_tok["line"])
            wrapper["children"] = [node, next_cond]
            node = wrapper

        return node

    # ── Expression  (left-associative + and -) ─────────────────────────────

    def _expression(self) -> dict:
        node = self._term()

        while not self._at_end() and self._peek_value() in ("+", "-"):
            op_tok = self._advance()
            right  = self._term()
            parent = _node("BinaryOp", value=op_tok["token"], line=op_tok["line"])
            parent["children"] = [node, right]
            node = parent

        return node

    # ── Term  (left-associative * and /) ──────────────────────────────────

    def _term(self) -> dict:
        node = self._factor()

        while not self._at_end() and self._peek_value() in ("*", "/"):
            op_tok = self._advance()
            right  = self._factor()
            parent = _node("BinaryOp", value=op_tok["token"], line=op_tok["line"])
            parent["children"] = [node, right]
            node = parent

        return node

    # ── Factor ─────────────────────────────────────────────────────────────

    def _factor(self) -> dict:
        t = self._peek()
        if t is None:
            raise ParseError("Unexpected end of input in expression", 0)

        ttype = t["type"]
        val   = t["token"]

        if ttype == "INT_LITERAL":
            self._advance()
            return _node("IntLiteral", value=val, line=t["line"])

        if ttype == "FLOAT_LITERAL":
            self._advance()
            return _node("FloatLiteral", value=val, line=t["line"])

        if ttype == "IDENTIFIER":
            self._advance()
            return _node("Identifier", value=val, line=t["line"])

        if val == "(":
            self._advance()
            expr = self._expression()
            self._expect(")")
            return expr

        raise ParseError(f"Unexpected token '{val}' in expression", t["line"])
