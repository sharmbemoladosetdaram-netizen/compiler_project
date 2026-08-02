import sys
from core.lexer import Lexer
from core.parser import Parser
from highlighter.ansi import AnsiHighlighter
from highlighter.html import HtmlHighlighter
from semantic.analyzer import SemanticAnalyzer
from semantic.intellisense import IntellisenseEngine
from analysis.cfg import CFGBuilder
from analysis.call_graph import CallGraphBuilder
from analysis.refactoring import RefactoringEngine
from core.ast_nodes import FuncDecl

DEFAULT_CODE = """// Mini-C Sample Program
int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

int dead_helper() {
    return 99;
}

int main() {
    int x = 5;
    int y = factorial(x);
    return 0;
}
"""

class MiniCIDE:
    def __init__(self, source_code: str):
        self.source = source_code
        self.lexer = Lexer(self.source)
        self.tokens = self.lexer.tokenize()
        self.parser = Parser(self.tokens)
        self.ast = self.parser.parse()
        self.analyzer = SemanticAnalyzer(self.ast)
        self.symbol_table = self.analyzer.analyze()
        self.intellisense = IntellisenseEngine(self.symbol_table)
        self.cfg_builder = CFGBuilder()
        self.cg_builder = CallGraphBuilder()
        self.call_graph = self.cg_builder.build(self.ast)
        self.refactoring = RefactoringEngine(self.symbol_table)

    def print_help(self):
        print("\n--- Mini-C IDE Commands ---")
        print("  code           : Show highlighted source code (ANSI terminal)")
        print("  html           : Export syntax highlighted code to 'output.html'")
        print("  diag           : Show semantic analysis diagnostics (errors/warnings)")
        print("  hover <sym>    : Show hover signature and definition info for a symbol")
        print("  comp <prefix>  : Show auto-completion suggestions for a prefix")
        print("  cfg <func>     : Show basic blocks of Control Flow Graph for a function")
        print("  callgraph      : Display static call graph, recursive & dead functions")
        print("  rename <old> <new> <scope> : Safe rename refactoring (e.g., rename x val Func_main)")
        print("  help           : Show this help menu")
        print("  exit           : Exit the IDE")

    def run_repl(self):
        print("==================================================")
        print("      Welcome to Mini-C Code-Aware IDE REPL      ")
        print("==================================================")
        self.print_help()

        while True:
            try:
                user_input = input("\nmini-c-ide> ").strip().split()
                if not user_input:
                    continue

                cmd = user_input[0].lower()
                args = user_input[1:]

                if cmd == "exit":
                    print("Exiting IDE... Goodbye!")
                    break
                elif cmd == "help":
                    self.print_help()
                elif cmd == "code":
                    print("\n" + AnsiHighlighter.highlight(self.tokens))
                elif cmd == "html":
                    with open("output.html", "w", encoding="utf-8") as f:
                        f.write(HtmlHighlighter.generate_html(self.tokens))
                    print("Exported syntax highlighting to 'output.html'.")
                elif cmd == "diag":
                    if self.analyzer.diagnostics:
                        for d in self.analyzer.diagnostics:
                            print(f" -> {d}")
                    else:
                        print(" -> No syntax or semantic diagnostics found.")
                elif cmd == "hover":
                    if not args:
                        print("Usage: hover <symbol_name>")
                        continue
                    info = self.intellisense.get_hover_info(args[0])
                    print(" ->", info if info else "Symbol not found.")
                elif cmd == "comp":
                    prefix = args[0] if args else ""
                    comps = self.intellisense.get_completions(prefix=prefix)
                    for c in comps:
                        print(f" -> {c.label} [{c.kind}] : {c.detail}")
                elif cmd == "cfg":
                    if not args:
                        print("Usage: cfg <function_name>")
                        continue
                    found = False
                    for decl in self.ast.declarations:
                        if isinstance(decl, FuncDecl) and decl.name == args[0]:
                            found = True
                            cfg = self.cfg_builder.build_for_function(decl)
                            print(f"CFG for '{decl.name}' has {len(cfg.blocks)} Basic Blocks:")
                            for b in cfg.blocks:
                                print(f"  - [{b.name}] (ID: {b.id}) -> Successors: {[s.name for s in b.successors]}")
                    if not found:
                        print(f"Function '{args[0]}' not found.")
                elif cmd == "callgraph":
                    print("Direct Call Edges:")
                    for caller, callees in self.call_graph.edges.items():
                        print(f" -> {caller} calls {callees}")
                    print("Recursive Functions:", self.cg_builder.find_recursive_functions(self.call_graph))
                    print("Dead Functions:", self.cg_builder.find_dead_functions(self.call_graph))
                elif cmd == "rename":
                    if len(args) != 3:
                        print("Usage: rename <old_name> <new_name> <scope_name>")
                        print("Example: rename x val Func_main")
                        continue
                    res = self.refactoring.safe_rename(args[0], args[1], args[2])
                    print(" ->", res)
                else:
                    print(f"Unknown command '{cmd}'. Type 'help' for commands.")

            except (KeyboardInterrupt, EOFError):
                print("\nExiting IDE... Goodbye!")
                break
            except Exception as e:
                print(f"Error executing command: {e}")

if __name__ == "__main__":
    ide = MiniCIDE(DEFAULT_CODE)
    ide.run_repl()