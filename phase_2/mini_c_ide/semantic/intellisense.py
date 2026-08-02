from dataclasses import dataclass
from typing import List, Optional
from semantic.symbol_table import SymbolTable, SymbolKind

@dataclass
class CompletionItem:
    label: str
    kind: str
    detail: str
    sort_order: int

class IntellisenseEngine:
    def __init__(self, symbol_table: SymbolTable):
        self.symbol_table = symbol_table

    def get_completions(self, prefix: str = "") -> List[CompletionItem]:
        items = []
        visited = set()
        curr_scope = self.symbol_table.current_scope

        while curr_scope is not None:
            for name, sym in curr_scope.symbols.items():
                if name.startswith(prefix) and name not in visited:
                    visited.add(name)
                    detail = sym.type_name
                    if sym.kind == SymbolKind.FUNCTION and sym.signature is not None:
                        params_str = ", ".join(sym.signature)
                        detail = f"({params_str}) -> {sym.type_name}"

                    order = 1 if sym.kind == SymbolKind.VARIABLE else 2
                    items.append(CompletionItem(
                        label=sym.name,
                        kind=sym.kind.name,
                        detail=detail,
                        sort_order=order
                    ))
            curr_scope = curr_scope.parent

        items.sort(key=lambda x: (x.sort_order, x.label))
        return items

    def get_hover_info(self, symbol_name: str) -> Optional[str]:
        sym = self.symbol_table.lookup(symbol_name)
        if not sym:
            return None

        if sym.kind == SymbolKind.FUNCTION:
            params_str = ", ".join(sym.signature or [])
            return f"function {sym.name}({params_str}) -> {sym.type_name} [Defined at {sym.definition_loc}]"
        else:
            return f"{sym.kind.name.lower()} {sym.name}: {sym.type_name} [Defined at {sym.definition_loc}]"