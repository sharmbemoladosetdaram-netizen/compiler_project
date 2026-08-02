import sys
from core.lexer import Lexer
from core.parser import Parser
from highlighter.ansi import AnsiHighlighter
from highlighter.html import HtmlHighlighter

SAMPLE_CODE = """// Factorial function in Mini-C
int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}
"""

def main():
    print("=== 1. Running Lexical Analyzer ===")
    lexer = Lexer(SAMPLE_CODE)
    tokens = lexer.tokenize()
    
    for t in tokens:
        print(f"[{t.loc}] {t.type.name} -> '{t.lexeme}'")
    
    if lexer.errors:
        print("\nLexer Errors:")
        for err in lexer.errors:
            print(" -", err)

    print("\n=== 2. Running Parser (AST Generation) ===")
    parser = Parser(tokens)
    ast = parser.parse()
    print("AST Root Decl Count:", len(ast.declarations))
    for decl in ast.declarations:
        print(" -> Declared:", type(decl).__name__, getattr(decl, 'name', ''))

    if parser.errors:
        print("\nParser Errors (Recovered with Panic-Mode):")
        for err in parser.errors:
            print(" -", err)

    print("\n=== 3. Syntax Highlighting (ANSI Terminal) ===")
    print(AnsiHighlighter.highlight(tokens))

    print("\n=== 4. Exporting HTML Highlighter ===")
    html_out = HtmlHighlighter.generate_html(tokens)
    with open("output.html", "w", encoding="utf-8") as f:
        f.write(html_out)
    print("Successfully generated 'output.html'!")

if __name__ == "__main__":
    main()