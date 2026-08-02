from core.lexer import Lexer
from core.parser import Parser
from semantic.analyzer import SemanticAnalyzer
from semantic.intellisense import IntellisenseEngine

TEST_CODE = """
int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

int main() {
    int x = 5;
    int y = factorial(x);
    int error_val = factorial("wrong_type");
    return 0;
}
"""

def main():
    print("=== 1. Parsing & AST Building ===")
    lexer = Lexer(TEST_CODE)
    parser = Parser(lexer.tokenize())
    ast = parser.parse()
    print("AST Successfully Generated!")

    print("\n=== 2. Running Semantic Analysis ===")
    analyzer = SemanticAnalyzer(ast)
    symbol_table = analyzer.analyze()

    if analyzer.diagnostics:
        print("Diagnostics Reported:")
        for diag in analyzer.diagnostics:
            print(" ->", diag)
    else:
        print("No Semantic Errors Found!")

    print("\n=== 3. Testing Intellisense Engine ===")
    ie = IntellisenseEngine(symbol_table)
    
    print("\n[Hover Info for 'factorial']:")
    print(" ->", ie.get_hover_info("factorial"))
    
    print("\n[Hover Info for 'x']:")
    print(" ->", ie.get_hover_info("x"))

    print("\n[Auto-Completion Suggestions for 'f']:")
    for comp in ie.get_completions(prefix="f"):
        print(f" -> {comp.label} ({comp.kind}) : {comp.detail}")

if __name__ == "__main__":
    main()