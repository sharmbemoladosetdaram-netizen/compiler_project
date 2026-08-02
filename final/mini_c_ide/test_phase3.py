from core.lexer import Lexer
from core.parser import Parser
from core.ast_nodes import FuncDecl
from semantic.analyzer import SemanticAnalyzer
from analysis.cfg import CFGBuilder
from analysis.call_graph import CallGraphBuilder
from analysis.refactoring import RefactoringEngine

TEST_CODE = """
int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

int dead_function() {
    return 42;
}

int main() {
    int x = 5;
    int y = factorial(x);
    return 0;
}
"""

def main():
    print("=== 1. Building AST & Running Semantic Pass ===")
    lexer = Lexer(TEST_CODE)
    parser = Parser(lexer.tokenize())
    ast = parser.parse()
    
    analyzer = SemanticAnalyzer(ast)
    symbol_table = analyzer.analyze()
    print("Semantic Analysis Complete!")

    print("\n=== 2. Control Flow Graph (CFG) Analysis ===")
    cfg_builder = CFGBuilder()
    for decl in ast.declarations:
        if isinstance(decl, FuncDecl):
            cfg = cfg_builder.build_for_function(decl)
            print(f"CFG for '{decl.name}': {len(cfg.blocks)} Basic Blocks created.")
            unreachable = cfg_builder.find_unreachable_blocks(cfg)
            if unreachable:
                print(f" -> Unreachable blocks in {decl.name}: {[b.name for b in unreachable]}")

    print("\n=== 3. Call Graph Analysis ===")
    cg_builder = CallGraphBuilder()
    cg = cg_builder.build(ast)
    print("Call Edges:", cg.edges)
    print("Recursive Functions:", cg_builder.find_recursive_functions(cg))
    print("Dead Functions (Unreachable from main):", cg_builder.find_dead_functions(cg))

    print("\n=== 4. Safe Rename Refactoring ===")
    refactor = RefactoringEngine(symbol_table)
    
    # 1. تست موفقیت‌آمیز تغییر نام 'x' به 'val' در اسکوپ Func_main[cite: 1]
    res_success = refactor.safe_rename("x", "val", "Func_main")
    print("Test 1 (Rename x -> val):", res_success)

    # 2. تست تلاش برای تغییر نام به یک متغیر تکراری ('val' به 'y') در همان اسکوپ[cite: 1]
    res_fail = refactor.safe_rename("val", "y", "Func_main")
    print("Test 2 (Rename val -> y [Conflict]):", res_fail)

if __name__ == "__main__":
    main()