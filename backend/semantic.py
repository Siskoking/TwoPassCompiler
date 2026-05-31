"""
semantic.py — Semantic analyser for the two-pass compiler.

Walks the AST produced by the parser and checks:
  1. Undeclared variable usage
  2. Duplicate variable declaration
  3. Type mismatch on assignment (float expression → int variable)

Errors are collected (not raised) so that all issues are reported at once.
"""

from symbol_table import SymbolTable


class SemanticAnalyzer:
    """
    AST-walking semantic analyser.

    Usage:
        sa = SemanticAnalyzer()
        errors, symbol_table_dict = sa.analyze(ast_node)
    """

    def __init__(self):
        self.errors: list[dict] = []
        self.sym = SymbolTable()

    # ── Public entry point ─────────────────────────────────────────────────

    def analyze(self, ast: dict):
        """
        Walk the AST, fill the symbol table, and collect semantic errors.

        Returns (errors_list, symbol_table_dict).
        """
        self._visit(ast)
        return self.errors, self.sym.to_dict()

    # ── Error helper ───────────────────────────────────────────────────────

    def _error(self, msg: str, line: int):
        self.errors.append({"type": "semantic", "message": msg, "line": line})

    # ── AST visitor dispatcher ─────────────────────────────────────────────

    def _visit(self, node: dict) -> str | None:
        """
        Dispatch to a typed visitor.  Returns an inferred type string
        ("int", "float", "string", or None) for expressions.
        """
        ntype = node.get("type", "")
        method = getattr(self, f"_visit_{ntype}", self._visit_generic)
        return method(node)

    def _visit_generic(self, node: dict) -> None:
        for child in node.get("children", []):
            self._visit(child)
        return None

    # ── Node-specific visitors ─────────────────────────────────────────────

    def _visit_Program(self, node: dict) -> None:
        for child in node["children"]:
            self._visit(child)

    def _visit_Declaration(self, node: dict) -> None:
        var_type = node["value"]            # "int" or "float"
        line     = node["line"]
        id_node  = node["children"][0]
        name     = id_node["value"]

        if self.sym.exists_in_current_scope(name):
            self._error(f"Duplicate declaration of variable '{name}'", line)
        else:
            self.sym.declare(name, var_type)

    def _visit_Assignment(self, node: dict) -> None:
        id_node  = node["children"][0]
        expr     = node["children"][1]
        name     = id_node["value"]
        line     = node["line"]

        entry = self.sym.lookup(name)
        if entry is None:
            self._error(f"Undeclared variable '{name}'", line)
            # Still infer the RHS type for further checks
            self._visit(expr)
            return

        rhs_type = self._visit(expr)

        # Type-mismatch check: assigning float value to int variable
        if entry["type"] == "int" and rhs_type == "float":
            self._error(
                f"Type mismatch: cannot assign float expression to int variable '{name}'",
                line,
            )

    def _visit_IfStatement(self, node: dict) -> None:
        # children: [condition, then_block, (optional) else_block]
        for child in node["children"]:
            self._visit(child)

    def _visit_WhileStatement(self, node: dict) -> None:
        for child in node["children"]:
            self._visit(child)

    def _visit_ThenBlock(self, node: dict) -> None:
        self.sym.enter_scope("if-then")
        for child in node["children"]:
            self._visit(child)
        self.sym.exit_scope()

    def _visit_ElseBlock(self, node: dict) -> None:
        self.sym.enter_scope("if-else")
        for child in node["children"]:
            self._visit(child)
        self.sym.exit_scope()

    def _visit_Body(self, node: dict) -> None:
        self.sym.enter_scope("while-body")
        for child in node["children"]:
            self._visit(child)
        self.sym.exit_scope()

    def _visit_PrintStatement(self, node: dict) -> None:
        # Nothing semantic to check for a bare print("literal")
        pass

    # ── Expression type inference ──────────────────────────────────────────

    def _visit_BinaryOp(self, node: dict) -> str:
        left_type  = self._visit(node["children"][0])
        right_type = self._visit(node["children"][1])
        # If either operand is float the result is float
        if left_type == "float" or right_type == "float":
            return "float"
        return "int"

    def _visit_Condition(self, node: dict) -> str:
        self._visit(node["children"][0])
        self._visit(node["children"][1])
        return "int"   # boolean result treated as int

    def _visit_LogicalOp(self, node: dict) -> str:
        self._visit(node["children"][0])
        self._visit(node["children"][1])
        return "int"

    def _visit_Identifier(self, node: dict) -> str | None:
        name = node["value"]
        line = node["line"]
        entry = self.sym.lookup(name)
        if entry is None:
            self._error(f"Undeclared variable '{name}'", line)
            return None
        return entry["type"]

    def _visit_IntLiteral(self, node: dict) -> str:
        return "int"

    def _visit_FloatLiteral(self, node: dict) -> str:
        return "float"

    def _visit_StringLiteral(self, node: dict) -> str:
        return "string"
