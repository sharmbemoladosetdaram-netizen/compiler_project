# highlighter/html.py
import html
from typing import List
from core.token_type import TokenType, Token

class HtmlHighlighter:
    CSS_MAP = {
        TokenType.INT: "type", TokenType.FLOAT: "type", TokenType.VOID: "type",
        TokenType.IF: "kw", TokenType.ELSE: "kw", TokenType.WHILE: "kw", TokenType.RETURN: "kw",
        TokenType.IDENTIFIER: "ident",
        TokenType.INT_LITERAL: "num", TokenType.FLOAT_LITERAL: "num",
        TokenType.STRING_LITERAL: "str",
        TokenType.COMMENT: "com",
        TokenType.INVALID: "err",
    }

    @classmethod
    def generate_html(cls, tokens: List[Token], title="Syntax Highlighted") -> str:
        spans = []
        for t in tokens:
            if t.type == TokenType.EOF: continue
            cls_name = cls.CSS_MAP.get(t.type, "op")
            escaped = html.escape(t.lexeme)
            spans.append(f'<span class="{cls_name}">{escaped}</span>')

        content = " ".join(spans)
        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
  body {{ background: #1e1e1e; color: #d4d4d4; font-family: 'Courier New', monospace; padding: 20px; }}
  pre {{ line-height: 1.5; }}
  .kw {{ color: #569cd6; font-weight: bold; }}  /* Bold Blue[cite: 1] */
  .type {{ color: #4ec9b0; }}                  /* Teal[cite: 1] */
  .num {{ color: #ce9178; }}                   /* Orange[cite: 1] */
  .str {{ color: #6a9955; }}                   /* Warm Green[cite: 1] */
  .com {{ color: #6c808f; font-style: italic; }} /* Dim Gray[cite: 1] */
  .err {{ text-decoration: underline red; }}    /* Error[cite: 1] */
</style>
</head>
<body>
  <h2>Mini-C Syntax Highlighting (AST/Token Based)[cite: 1]</h2>
  <pre>{content}</pre>
</body>
</html>"""