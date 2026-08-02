from typing import List, Optional, Set
from core.ast_nodes import *

class BasicBlock:
    def __init__(self, block_id: int, name: str = ""):
        self.id = block_id
        self.name = name or f"B{block_id}"
        self.statements: List[ASTNode] = []
        self.successors: List['BasicBlock'] = []
        self.predecessors: List['BasicBlock'] = []

    def add_successor(self, block: 'BasicBlock'):
        if block not in self.successors:
            self.successors.append(block)
        if self not in block.predecessors:
            block.predecessors.append(self)

class CFG:
    def __init__(self, name: str):
        self.name = name
        self.entry = BasicBlock(0, "ENTRY")
        self.exit = BasicBlock(1, "EXIT")
        self.blocks: List[BasicBlock] = [self.entry, self.exit]
        self.next_id = 2

    def new_block(self, name: str = "") -> BasicBlock:
        b = BasicBlock(self.next_id, name)
        self.next_id += 1
        self.blocks.append(b)
        return b

class CFGBuilder:
    def build_for_function(self, func: FuncDecl) -> CFG:
        cfg = CFG(func.name)
        curr_block = cfg.new_block("B_START")
        cfg.entry.add_successor(curr_block)
        
        last_block = self.build_block(func.body, curr_block, cfg)
        if last_block:
            last_block.add_successor(cfg.exit)
        return cfg

    def build_block(self, block_stmt: BlockStmt, curr: BasicBlock, cfg: CFG) -> Optional[BasicBlock]:
        for stmt in block_stmt.statements:
            if curr is None:
                break
            curr = self.build_statement(stmt, curr, cfg)
        return curr

    def build_statement(self, stmt: ASTNode, curr: BasicBlock, cfg: CFG) -> Optional[BasicBlock]:
        if isinstance(stmt, ReturnStmt):
            curr.statements.append(stmt)
            curr.add_successor(cfg.exit)
            return None  # ادامه کد بعد از return غیرقابل‌دسترس است

        elif isinstance(stmt, IfStmt):
            curr.statements.append(stmt.condition)
            then_block = cfg.new_block("B_THEN")
            merge_block = cfg.new_block("B_MERGE")
            
            curr.add_successor(then_block)
            end_then = self.build_statement(stmt.then_branch, then_block, cfg)
            if end_then:
                end_then.add_successor(merge_block)

            if stmt.else_branch:
                else_block = cfg.new_block("B_ELSE")
                curr.add_successor(else_block)
                end_else = self.build_statement(stmt.else_branch, else_block, cfg)
                if end_else:
                    end_else.add_successor(merge_block)
            else:
                curr.add_successor(merge_block)
            
            return merge_block

        elif isinstance(stmt, WhileStmt):
            cond_block = cfg.new_block("B_WHILE_COND")
            body_block = cfg.new_block("B_WHILE_BODY")
            merge_block = cfg.new_block("B_AFTER_WHILE")
            
            curr.add_successor(cond_block)
            cond_block.statements.append(stmt.condition)
            cond_block.add_successor(body_block)
            cond_block.add_successor(merge_block)
            
            end_body = self.build_statement(stmt.body, body_block, cfg)
            if end_body:
                end_body.add_successor(cond_block) # بازگشت به شرط حلقه
                
            return merge_block

        elif isinstance(stmt, BlockStmt):
            return self.build_block(stmt, curr, cfg)

        else:
            curr.statements.append(stmt)
            return curr

    def find_unreachable_blocks(self, cfg: CFG) -> List[BasicBlock]:
        visited: Set[BasicBlock] = set()
        queue = [cfg.entry]
        while queue:
            b = queue.pop(0)
            if b not in visited:
                visited.add(b)
                queue.extend(b.successors)
        
        return [b for b in cfg.blocks if b not in visited]