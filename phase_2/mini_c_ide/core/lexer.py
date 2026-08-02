import re
from typing import List
from core.token_type import TokenType, Token, SourceLocation

class Lexer:
    KEYWORDS = {
        "int": TokenType.INT,
        "float": TokenType.FLOAT,
        "void": TokenType.VOID,
        "if": TokenType.IF,
        "else": TokenType.ELSE,
        "while": TokenType.WHILE,
        "return": TokenType.RETURN,
    }

    TOKEN_RULES = [
        ("COMMENT_BLOCK", r"/\*[\s\S]*?\*/"),
        ("COMMENT_LINE",  r"//.*"),
        ("FLOAT_LIT",     r"\d+\.\d+"),
        ("INT_LIT",       r"\d+"),
        ("STRING_LIT",    r'"[^"\\]*(?:\\.[^"\\]*)*"'),
        ("LE",            r"<="),
        ("GE",            r">="),
        ("EQ",            r"=="),
        ("NEQ",           r"!="),
        ("ASSIGN",        r"="),
        ("LT",            r"<"),
        ("GT",            r">"),
        ("PLUS",          r"\+"),
        ("MINUS",         r"-"),
        ("STAR",          r"\*"),
        ("SLASH",         r"/"),
        ("LPAREN",        r"\("),
        ("RPAREN",        r"\)"),
        ("LBRACE",        r"\{"),
        ("RBRACE",        r"\}"),
        ("SEMICOLON",     r";"),
        ("COMMA",         r","),
        ("IDENTIFIER",    r"[a-zA-Z_][a-zA-Z0-9_]*"),
        ("WHITESPACE",    r"[ \t\n\r]+"),
    ]

    def __init__(self, source_code: str):
        self.source = source_code
        self.tokens: List[Token] = []
        self.errors: List[str] = []
        self._compile_regex()

    def _compile_regex(self):
        regex_parts = []
        for name, pattern in self.TOKEN_RULES:
            regex_parts.append(f"(?P<{name}>{pattern})")
        self.regex = re.compile("|".join(regex_parts))

    def tokenize(self) -> List[Token]:
        pos = 0
        line = 1
        line_start = 0

        while pos < len(self.source):
            match = self.regex.match(self.source, pos)
            col = pos - line_start + 1
            loc = SourceLocation(line, col)

            if match:
                type_name = match.lastgroup
                lexeme = match.group()
                
                # بروزرسانی شماره خط و ستون[cite: 1]
                newlines = lexeme.count('\n')
                if newlines > 0:
                    line += newlines
                    line_start = pos + lexeme.rfind('\n') + 1

                if type_name == "WHITESPACE":
                    pos = match.end()
                    continue
                elif type_name in ("COMMENT_BLOCK", "COMMENT_LINE"):
                    self.tokens.append(Token(TokenType.COMMENT, lexeme, loc))
                elif type_name == "IDENTIFIER":
                    tok_type = self.KEYWORDS.get(lexeme, TokenType.IDENTIFIER)
                    self.tokens.append(Token(tok_type, lexeme, loc))
                elif type_name == "INT_LIT":
                    self.tokens.append(Token(TokenType.INT_LITERAL, lexeme, loc))
                elif type_name == "FLOAT_LIT":
                    self.tokens.append(Token(TokenType.FLOAT_LITERAL, lexeme, loc))
                elif type_name == "STRING_LIT":
                    self.tokens.append(Token(TokenType.STRING_LITERAL, lexeme, loc))
                else:
                    self.tokens.append(Token(TokenType[type_name], lexeme, loc))

                pos = match.end()
            else:
                # بازیابی خطای لغوی: ثبت کاراکتر غیرمجاز و ادامه اسکن[cite: 1]
                invalid_char = self.source[pos]
                self.errors.append(f"Lexical Error at {loc}: Invalid character '{invalid_char}'")
                self.tokens.append(Token(TokenType.INVALID, invalid_char, loc))
                pos += 1

        self.tokens.append(Token(TokenType.EOF, "", SourceLocation(line, len(self.source) - line_start + 1)))
        return self.tokens