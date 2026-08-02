from typing import List, Optional
from core.token_type import SourceLocation
from semantic.symbol_table import SymbolTable, Symbol

class RefactoringEngine:
    def __init__(self, symbol_table: SymbolTable):
        self.symbol_table = symbol_table

    def goto_definition(self, name: str, current_scope_name: str = "Global") -> Optional[SourceLocation]:
        scope = self._find_scope(current_scope_name)
        if scope:
            sym = scope.lookup(name)
            if sym:
                return sym.definition_loc
        return None

    def find_all_references(self, name: str, current_scope_name: str = "Global") -> List[SourceLocation]:
        scope = self._find_scope(current_scope_name)
        if scope:
            sym = scope.lookup(name)
            if sym:
                return [sym.definition_loc] + sym.references
        return []

    def safe_rename(self, target_name: str, new_name: str, target_scope_name: str = "Global") -> str:
        scope = self._find_scope(target_scope_name)
        if not scope:
            return "Error: Target scope not found."

        sym = scope.lookup_local(target_name)
        if not sym:
            return f"Error: Symbol '{target_name}' not found in scope '{target_scope_name}'."

        # بررسی تداخل: آیا این نام قبلاً در همین اسکوپ وجود دارد؟
        if scope.lookup_local(new_name):
            return f"Error: New name '{new_name}' already exists in scope '{target_scope_name}'."

        # بررسی Shadowing: آیا در اسکوپ والد متغیری با همین نام هست؟
        if scope.parent and scope.parent.lookup(new_name):
            return f"Warning/Error: Renaming to '{new_name}' shadows an outer declaration."

        # اعمال تغییر روی تمامی ارجاعات (Atomic Rename)
        old_name = sym.name
        sym.name = new_name
        scope.symbols[new_name] = sym
        del scope.symbols[old_name]
        
        return f"Success: Renamed symbol '{old_name}' to '{new_name}' across {len(sym.references) + 1} occurrences."

    def _find_scope(self, scope_name: str):
        for s in self.symbol_table.all_scopes:
            if s.name == scope_name:
                return s
        return None