from typing import List, Optional
from core.ast_nodes import *
from core.token_type import SourceLocation
from semantic.symbol_table import SymbolTable, Symbol, SymbolKind

class DiagnosticSeverity:
    ERROR = "Error"
    WARNING = "Warning"
    INFO = "Info"

class Diagnostic:
    def __init__(self, severity: str, message: str, loc: SourceLocation):
        self.severity = severity
        self.message = message
        self.loc = loc

    def __str__(self):
        return f"[{self.severity}] {self.loc}: {self.message}"

class SemanticAnalyzer:
    def __init__(self, ast: Program):
        self.ast = ast
        self.symbol_table = SymbolTable()
        self.diagnostics: List[Diagnostic] = []
        self.current_function_return_type: Optional[str] = None

    def report(self, severity: str, message: str, loc: SourceLocation):
        self.diagnostics.append(Diagnostic(severity, message, loc))

    def analyze(self) -> SymbolTable:
        self.pass_one_declarations()
        self.pass_two_resolution()
        return self.symbol_table

    def pass_one_declarations(self):
        for decl in self.ast.declarations:
            if isinstance(decl, FuncDecl):
                param_types = [p.param_type for p in decl.params]
                sym = Symbol(
                    name=decl.name,
                    kind=SymbolKind.FUNCTION,
                    type_name=decl.return_type,
                    definition_loc=decl.loc,
                    scope_name="Global",
                    signature=param_types
                )
                if not self.symbol_table.define(sym):
                    self.report(DiagnosticSeverity.ERROR, f"Duplicate function declaration '{decl.name}'", decl.loc)
            elif isinstance(decl, VarDecl):
                sym = Symbol(
                    name=decl.name,
                    kind=SymbolKind.VARIABLE,
                    type_name=decl.var_type,
                    definition_loc=decl.loc,
                    scope_name="Global"
                )
                if not self.symbol_table.define(sym):
                    self.report(DiagnosticSeverity.ERROR, f"Duplicate global variable '{decl.name}'", decl.loc)

    def pass_two_resolution(self):
        for decl in self.ast.declarations:
            if isinstance(decl, FuncDecl):
                self.visit_function(decl)
            elif isinstance(decl, VarDecl) and decl.init_expr:
                expr_type = self.visit_expression(decl.init_expr)
                self.check_type_compatibility(decl.var_type, expr_type, decl.loc)

    def visit_function(self, node: FuncDecl):
        self.current_function_return_type = node.return_type
        self.symbol_table.enter_scope(f"Func_{node.name}")

        for param in node.params:
            sym = Symbol(
                name=param.name,
                kind=SymbolKind.PARAMETER,
                type_name=param.param_type,
                definition_loc=param.loc,
                scope_name=self.symbol_table.current_scope.name
            )
            self.symbol_table.define(sym)

        self.visit_block(node.body, new_scope=False)
        self.symbol_table.exit_scope()
        self.current_function_return_type = None

    def visit_block(self, node: BlockStmt, new_scope: bool = True):
        if new_scope:
            self.symbol_table.enter_scope("Block")

        for stmt in node.statements:
            self.visit_statement(stmt)

        if new_scope:
            self.symbol_table.exit_scope()

    def visit_statement(self, node: ASTNode):
        if isinstance(node, VarDecl):
            outer_sym = self.symbol_table.lookup(node.name)
            if outer_sym:
                self.report(DiagnosticSeverity.WARNING, f"Variable '{node.name}' shadows outer declaration", node.loc)

            sym = Symbol(
                name=node.name,
                kind=SymbolKind.VARIABLE,
                type_name=node.var_type,
                definition_loc=node.loc,
                scope_name=self.symbol_table.current_scope.name
            )
            if not self.symbol_table.define(sym):
                self.report(DiagnosticSeverity.ERROR, f"Duplicate variable '{node.name}' in same scope", node.loc)

            if node.init_expr:
                expr_type = self.visit_expression(node.init_expr)
                self.check_type_compatibility(node.var_type, expr_type, node.loc)

        elif isinstance(node, BlockStmt):
            self.visit_block(node, new_scope=True)
        elif isinstance(node, IfStmt):
            cond_type = self.visit_expression(node.condition)
            self.check_type_compatibility("int", cond_type, node.condition.loc)
            self.visit_statement(node.then_branch)
            if node.else_branch:
                self.visit_statement(node.else_branch)
        elif isinstance(node, WhileStmt):
            cond_type = self.visit_expression(node.condition)
            self.check_type_compatibility("int", cond_type, node.condition.loc)
            self.visit_statement(node.body)
        elif isinstance(node, ReturnStmt):
            if node.value:
                ret_type = self.visit_expression(node.value)
                self.check_type_compatibility(self.current_function_return_type or "void", ret_type, node.loc)
            else:
                if self.current_function_return_type != "void":
                    self.report(DiagnosticSeverity.ERROR, "Non-void function must return a value", node.loc)
        elif isinstance(node, ExprStmt):
            self.visit_expression(node.expr)

    def visit_expression(self, node: ASTNode) -> str:
        if isinstance(node, Literal):
            node.type_name = node.literal_type
            return node.type_name

        elif isinstance(node, Identifier):
            sym = self.symbol_table.lookup(node.name)
            if not sym:
                self.report(DiagnosticSeverity.ERROR, f"Undefined symbol '{node.name}'", node.loc)
                node.type_name = "int"
                return "int"
            sym.is_used = True
            sym.references.append(node.loc)
            node.type_name = sym.type_name
            return sym.type_name

        elif isinstance(node, BinaryExpr):
            left_type = self.visit_expression(node.left)
            right_type = self.visit_expression(node.right)
            if node.op in ("==", "!=", "<", ">", "<=", ">="):
                node.type_name = "int"
                return "int"
            if "float" in (left_type, right_type):
                node.type_name = "float"
                return "float"
            node.type_name = "int"
            return "int"

        elif isinstance(node, CallExpr):
            sym = self.symbol_table.lookup(node.callee)
            if not sym or sym.kind != SymbolKind.FUNCTION:
                self.report(DiagnosticSeverity.ERROR, f"Call to undefined function '{node.callee}'", node.loc)
                node.type_name = "int"
                return "int"

            if sym.signature is not None:
                if len(node.args) != len(sym.signature):
                    self.report(DiagnosticSeverity.ERROR, f"Function '{node.callee}' expects {len(sym.signature)} args, got {len(node.args)}", node.loc)
                else:
                    for i, arg in enumerate(node.args):
                        arg_type = self.visit_expression(arg)
                        self.check_type_compatibility(sym.signature[i], arg_type, arg.loc)

            node.type_name = sym.type_name
            return sym.type_name

        return "int"

    def check_type_compatibility(self, expected: str, actual: str, loc: SourceLocation):
        if expected == "float" and actual == "int":
            return
        if expected != actual:
            self.report(DiagnosticSeverity.ERROR, f"Type mismatch: expected '{expected}', got '{actual}'", loc)