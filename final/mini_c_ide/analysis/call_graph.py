from typing import Dict, List, Set
from core.ast_nodes import *

class CallGraph:
    def __init__(self):
        self.edges: Dict[str, Set[str]] = {}
        self.reverse_edges: Dict[str, Set[str]] = {}

    def add_edge(self, caller: str, callee: str):
        if caller not in self.edges:
            self.edges[caller] = set()
        self.edges[caller].add(callee)
        
        if callee not in self.reverse_edges:
            self.reverse_edges[callee] = set()
        self.reverse_edges[callee].add(caller)

class CallGraphBuilder:
    def build(self, ast: Program) -> CallGraph:
        cg = CallGraph()
        for decl in ast.declarations:
            if isinstance(decl, FuncDecl):
                cg.edges.setdefault(decl.name, set())
                self.visit_body(decl.name, decl.body, cg)
        return cg

    def visit_body(self, caller: str, node: ASTNode, cg: CallGraph):
        if isinstance(node, CallExpr):
            cg.add_edge(caller, node.callee)
            for arg in node.args:
                self.visit_body(caller, arg, cg)
        elif isinstance(node, BlockStmt):
            for stmt in node.statements:
                self.visit_body(caller, stmt, cg)
        elif isinstance(node, IfStmt):
            self.visit_body(caller, node.condition, cg)
            self.visit_body(caller, node.then_branch, cg)
            if node.else_branch:
                self.visit_body(caller, node.else_branch, cg)
        elif isinstance(node, WhileStmt):
            self.visit_body(caller, node.condition, cg)
            self.visit_body(caller, node.body, cg)
        elif isinstance(node, ReturnStmt) and node.value:
            self.visit_body(caller, node.value, cg)
        elif isinstance(node, VarDecl) and node.init_expr:
            self.visit_body(caller, node.init_expr, cg)
        elif isinstance(node, ExprStmt):
            self.visit_body(caller, node.expr, cg)
        elif isinstance(node, BinaryExpr):
            self.visit_body(caller, node.left, cg)
            self.visit_body(caller, node.right, cg)

    def find_recursive_functions(self, cg: CallGraph) -> List[str]:
        recursive = []
        for func, callees in cg.edges.items():
            if func in callees:
                recursive.append(func)
        return recursive

    def find_dead_functions(self, cg: CallGraph, entry_point="main") -> List[str]:
        visited = set()
        queue = [entry_point]
        while queue:
            curr = queue.pop(0)
            if curr not in visited:
                visited.add(curr)
                queue.extend(cg.edges.get(curr, set()))
        
        return [f for f in cg.edges.keys() if f not in visited and f != entry_point]