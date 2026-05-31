"""
symbol_table.py — Symbol table manager used by the semantic analyser.

Provides scope-aware lookup and insertion so that future extensions (nested
functions, block scopes) can be added without changing the semantic pass.
"""


class SymbolTable:
    """
    A simple scope-stacked symbol table.

    Each scope is a dict mapping name → entry dict:
        {"type": "int"|"float", "scope": str, "location": str}

    The stack grows on enter_scope() and shrinks on exit_scope().
    """

    def __init__(self):
        # Start with a single global scope.
        self._scopes: list[dict] = [{}]
        self._scope_names: list[str] = ["global"]
        self._mem_counter = 1

    # ── Scope management ───────────────────────────────────────────────────

    def enter_scope(self, name: str = "local"):
        self._scopes.append({})
        self._scope_names.append(name)

    def exit_scope(self):
        if len(self._scopes) > 1:
            self._scopes.pop()
            self._scope_names.pop()

    @property
    def current_scope_name(self) -> str:
        return self._scope_names[-1]

    # ── Symbol operations ──────────────────────────────────────────────────

    def declare(self, name: str, var_type: str) -> dict:
        """
        Add a new symbol in the current (innermost) scope.

        Returns the newly created entry.
        Raises KeyError if the name already exists in this scope (duplicate).
        """
        current = self._scopes[-1]
        if name in current:
            raise KeyError(f"'{name}' is already declared in this scope")
        addr = f"0x{self._mem_counter:04X}"
        self._mem_counter += 1
        entry = {
            "type": var_type,
            "scope": self.current_scope_name,
            "location": addr,
        }
        current[name] = entry
        return entry

    def lookup(self, name: str) -> dict | None:
        """
        Search from the innermost scope outward.

        Returns the entry dict or None if not found.
        """
        for scope in reversed(self._scopes):
            if name in scope:
                return scope[name]
        return None

    def exists_in_current_scope(self, name: str) -> bool:
        return name in self._scopes[-1]

    # ── Serialisation for API response ─────────────────────────────────────

    def to_dict(self) -> dict:
        """
        Flatten all scopes into a single dict for the JSON response.
        Inner-scope entries shadow outer ones (consistent with lookup).
        """
        result = {}
        for scope in self._scopes:
            result.update(scope)
        return result
