from dataclasses import dataclass, field
from typing import List, Optional, Any
from core.token_type import SourceLocation

@dataclass
class ASTNode:
    loc: SourceLocation
    type_name: Optional[str] = field(default=None, init=False) # برای فاز ۲ (Semantic)[cite: 1]

@dataclass
class Program(ASTNode):
    declarations: List[ASTNode]

@dataclass
class VarDecl(ASTNode):
    var_type: str
    name: str
    init_expr: Optional[ASTNode] = None

@dataclass
class Param(ASTNode):
    param_type: str
    name: str

@dataclass
class FuncDecl(ASTNode):
    return_type: str
    name: str
    params: List[Param]
    body: 'BlockStmt'

@dataclass
class BlockStmt(ASTNode):
    statements: List[ASTNode]

@dataclass
class IfStmt(ASTNode):
    condition: ASTNode
    then_branch: ASTNode
    else_branch: Optional[ASTNode] = None

@dataclass
class WhileStmt(ASTNode):
    condition: ASTNode
    body: ASTNode

@dataclass
class ReturnStmt(ASTNode):
    value: Optional[ASTNode]

@dataclass
class ExprStmt(ASTNode):
    expr: ASTNode

@dataclass
class BinaryExpr(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode

@dataclass
class CallExpr(ASTNode):
    callee: str
    args: List[ASTNode]

@dataclass
class Identifier(ASTNode):
    name: str

@dataclass
class Literal(ASTNode):
    value: Any
    literal_type: str