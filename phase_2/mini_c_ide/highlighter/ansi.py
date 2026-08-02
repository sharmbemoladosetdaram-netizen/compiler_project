# highlighter/ansi.py
from typing import List
from core.token_type import TokenType, Token

class AnsiHighlighter:
    COLORS = {
        TokenType.INT: "\033[36m",         
        TokenType.FLOAT: "\033[36m",
        TokenType.VOID: "\033[36m",
        TokenType.IF: "\033[1;34m",        
        TokenType.ELSE: "\033[1;34m",
        TokenType.WHILE: "\033[1;34m",
        TokenType.RETURN: "\033[1;34m",
        TokenType.IDENTIFIER: "\033[37m",  
        TokenType.INT_LITERAL: "\033[33m", 
        TokenType.FLOAT_LITERAL: "\033[33m",
        TokenType.STRING_LITERAL: "\033[32m", 
        TokenType.COMMENT: "\033[2;38;5;244m",
        TokenType.INVALID: "\033[4;31m", 
    }
    RESET = "\033[0m"

    @classmethod
    def highlight(cls, tokens: List[Token]) -> str:
        out = []
        for t in tokens:
            if t.type == TokenType.EOF:
                continue
            color = cls.COLORS.get(t.type, "\033[38;5;250m")
            out.append(f"{color}{t.lexeme}{cls.RESET}")
        return " ".join(out)