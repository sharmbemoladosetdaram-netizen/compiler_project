from enum import Enum, auto
from dataclasses import dataclass

class TokenType(Enum):
    # Keywords
    INT = auto()
    FLOAT = auto()
    VOID = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    RETURN = auto()
    
    # Literals & Identifiers
    IDENTIFIER = auto()
    INT_LITERAL = auto()
    FLOAT_LITERAL = auto()
    STRING_LITERAL = auto()
    
    # Operators
    ASSIGN = auto()       # =
    PLUS = auto()         # +
    MINUS = auto()        # -
    STAR = auto()         # *
    SLASH = auto()        # /
    EQ = auto()           # ==
    NEQ = auto()          # !=
    LT = auto()           # <
    GT = auto()           # >
    LE = auto()           # <=
    GE = auto()           # >=
    
    # Delimiters
    LPAREN = auto()       # (
    RPAREN = auto()       # )
    LBRACE = auto()       # {
    RBRACE = auto()       # }
    SEMICOLON = auto()    # ;
    COMMA = auto()        # ,
    
    # Special
    COMMENT = auto()
    INVALID = auto()
    EOF = auto()

@dataclass
class SourceLocation:
    line: int
    col: int
    
    def __str__(self):
        return f"{self.line}:{self.col}"

@dataclass
class Token:
    type: TokenType
    lexeme: str
    loc: SourceLocation