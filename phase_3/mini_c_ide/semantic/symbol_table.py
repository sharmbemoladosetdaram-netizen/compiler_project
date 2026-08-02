from enum import Enum, auto
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from core.token_type import SourceLocation

class SymbolKind(Enum):
    VARIABLE = auto()
    FUNCTION = auto()
    PARAMETER = auto()

@dataclass
class Symbol:
    name: str
    kind: SymbolKind
    type_name: str
    definition_loc: SourceLocation
    scope_name: str
    signature: Optional[List[str]] = None
    references: List[SourceLocation] = field(default_factory=list)
    is_initialized: bool = True
    is_used: bool = False

class Scope:
    def __init__(self, name: str, parent: Optional['Scope'] = None):
        self.name = name
        self.parent = parent
        self.symbols: Dict[str, Symbol] = {}
        self.children: List['Scope'] = []

    def define(self, symbol: Symbol) -> bool:
        if symbol.name in self.symbols:
            return False
        self.symbols[symbol.name] = symbol
        return True

    def lookup_local(self, name: str) -> Optional[Symbol]:
        return self.symbols.get(name)

    def lookup(self, name: str) -> Optional[Symbol]:
        curr = self
        while curr is not None:
            if name in curr.symbols:
                return curr.symbols[name]
            curr = curr.parent
        return None

class SymbolTable:
    def __init__(self):
        self.root_scope = Scope("Global")
        self.current_scope = self.root_scope
        self.all_scopes: List[Scope] = [self.root_scope]

    def enter_scope(self, name: str) -> Scope:
        new_scope = Scope(name, self.current_scope)
        self.current_scope.children.append(new_scope)
        self.current_scope = new_scope
        self.all_scopes.append(new_scope)
        return new_scope

    def exit_scope(self):
        if self.current_scope.parent:
            self.current_scope = self.current_scope.parent

    def define(self, symbol: Symbol) -> bool:
        return self.current_scope.define(symbol)

    def lookup(self, name: str) -> Optional[Symbol]:
        return self.current_scope.lookup(name)

    def lookup_local(self, name: str) -> Optional[Symbol]:
        return self.current_scope.lookup_local(name)