from typing import List, Optional
from core.token_type import TokenType, Token
from core.ast_nodes import *

class Parser:
    def __init__(self, tokens: List[Token]):
        # فیلتر کردن کامنت‌ها برای پارس آسان‌تر[cite: 1]
        self.tokens = [t for t in tokens if t.type != TokenType.COMMENT]
        self.current = 0
        self.errors: List[str] = []

    def peek(self) -> Token:
        return self.tokens[self.current]

    def advance(self) -> Token:
        if not self.is_at_end():
            self.current += 1
        return self.tokens[self.current - 1]

    def match(self, *types: TokenType) -> bool:
        for t in types:
            if self.peek().type == t:
                self.advance()
                return True
        return False

    def is_at_end(self) -> bool:
        return self.peek().type == TokenType.EOF

    def synchronize(self):
        self.advance()
        while not self.is_at_end():
            if self.tokens[self.current - 1].type == TokenType.SEMICOLON:
                return
            if self.peek().type in (TokenType.INT, TokenType.FLOAT, TokenType.VOID, 
                                    TokenType.IF, TokenType.WHILE, TokenType.RETURN):
                return
            self.advance()

    def parse(self) -> Program:
        decls = []
        while not self.is_at_end():
            try:
                decls.append(self.declaration())
            except Exception as e:
                self.synchronize()
        return Program(loc=SourceLocation(1, 1), declarations=decls)

    def declaration(self) -> ASTNode:
        token = self.peek()
        if token.type in (TokenType.INT, TokenType.FLOAT, TokenType.VOID):
            type_name = self.advance().lexeme
            ident_tok = self.peek()
            if ident_tok.type != TokenType.IDENTIFIER:
                raise self.error("Expected identifier after type.")
            name = self.advance().lexeme

            if self.peek().type == TokenType.LPAREN:
                return self.function_declaration(type_name, name, token.loc)
            else:
                return self.var_declaration_tail(type_name, name, token.loc)
        raise self.error(f"Unexpected token '{token.lexeme}' in declaration.")

    def var_declaration_tail(self, type_name: str, name: str, loc: SourceLocation) -> VarDecl:
        init_expr = None
        if self.match(TokenType.ASSIGN):
            init_expr = self.expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' after variable declaration.")
        return VarDecl(loc=loc, var_type=type_name, name=name, init_expr=init_expr)

    def function_declaration(self, ret_type: str, name: str, loc: SourceLocation) -> FuncDecl:
        self.expect(TokenType.LPAREN, "Expected '(' after function name.")
        params = []
        if self.peek().type != TokenType.RPAREN:
            while True:
                p_type_tok = self.advance()
                p_name_tok = self.expect(TokenType.IDENTIFIER, "Expected parameter name.")
                params.append(Param(loc=p_type_tok.loc, param_type=p_type_tok.lexeme, name=p_name_tok.lexeme))
                if not self.match(TokenType.COMMA):
                    break
        self.expect(TokenType.RPAREN, "Expected ')' after parameters.")
        body = self.block_statement()
        return FuncDecl(loc=loc, return_type=ret_type, name=name, params=params, body=body)

    def statement(self) -> ASTNode:
        if self.peek().type == TokenType.LBRACE:
            return self.block_statement()
        elif self.match(TokenType.IF):
            return self.if_statement()
        elif self.match(TokenType.WHILE):
            return self.while_statement()
        elif self.match(TokenType.RETURN):
            return self.return_statement()
        elif self.peek().type in (TokenType.INT, TokenType.FLOAT):
            type_tok = self.advance()
            name_tok = self.expect(TokenType.IDENTIFIER, "Expected variable name.")
            return self.var_declaration_tail(type_tok.lexeme, name_tok.lexeme, type_tok.loc)
        else:
            expr = self.expression()
            self.expect(TokenType.SEMICOLON, "Expected ';' after expression.")
            return ExprStmt(loc=expr.loc, expr=expr)

    def block_statement(self) -> BlockStmt:
        loc = self.expect(TokenType.LBRACE, "Expected '{'").loc
        stmts = []
        while self.peek().type != TokenType.RBRACE and not self.is_at_end():
            try:
                stmts.append(self.statement())
            except Exception:
                self.synchronize()
        self.expect(TokenType.RBRACE, "Expected '}' after block.")
        return BlockStmt(loc=loc, statements=stmts)

    def if_statement(self) -> IfStmt:
        loc = self.tokens[self.current - 1].loc
        self.expect(TokenType.LPAREN, "Expected '(' after 'if'.")
        cond = self.expression()
        self.expect(TokenType.RPAREN, "Expected ')' after condition.")
        then_branch = self.statement()
        else_branch = self.statement() if self.match(TokenType.ELSE) else None
        return IfStmt(loc=loc, condition=cond, then_branch=then_branch, else_branch=else_branch)

    def while_statement(self) -> WhileStmt:
        loc = self.tokens[self.current - 1].loc
        self.expect(TokenType.LPAREN, "Expected '(' after 'while'.")
        cond = self.expression()
        self.expect(TokenType.RPAREN, "Expected ')' after condition.")
        body = self.statement()
        return WhileStmt(loc=loc, condition=cond, body=body)

    def return_statement(self) -> ReturnStmt:
        loc = self.tokens[self.current - 1].loc
        value = None
        if self.peek().type != TokenType.SEMICOLON:
            value = self.expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' after return value.")
        return ReturnStmt(loc=loc, value=value)

    def expression(self) -> ASTNode:
        return self.equality()

    def equality(self) -> ASTNode:
        expr = self.relational()
        while self.peek().type in (TokenType.EQ, TokenType.NEQ):
            op = self.advance().lexeme
            right = self.relational()
            expr = BinaryExpr(loc=expr.loc, op=op, left=expr, right=right)
        return expr

    def relational(self) -> ASTNode:
        expr = self.additive()
        while self.peek().type in (TokenType.LT, TokenType.GT, TokenType.LE, TokenType.GE):
            op = self.advance().lexeme
            right = self.additive()
            expr = BinaryExpr(loc=expr.loc, op=op, left=expr, right=right)
        return expr

    def additive(self) -> ASTNode:
        expr = self.multiplicative()
        while self.peek().type in (TokenType.PLUS, TokenType.MINUS):
            op = self.advance().lexeme
            right = self.multiplicative()
            expr = BinaryExpr(loc=expr.loc, op=op, left=expr, right=right)
        return expr

    def multiplicative(self) -> ASTNode:
        expr = self.primary()
        while self.peek().type in (TokenType.STAR, TokenType.SLASH):
            op = self.advance().lexeme
            right = self.primary()
            expr = BinaryExpr(loc=expr.loc, op=op, left=expr, right=right)
        return expr

    def primary(self) -> ASTNode:
        token = self.peek()
        if self.match(TokenType.INT_LITERAL):
            return Literal(loc=token.loc, value=int(token.lexeme), literal_type="int")
        elif self.match(TokenType.FLOAT_LITERAL):
            return Literal(loc=token.loc, value=float(token.lexeme), literal_type="float")
        elif self.match(TokenType.STRING_LITERAL):
            return Literal(loc=token.loc, value=token.lexeme, literal_type="string")
        elif self.match(TokenType.IDENTIFIER):
            if self.peek().type == TokenType.LPAREN:
                self.advance()
                args = []
                if self.peek().type != TokenType.RPAREN:
                    while True:
                        args.append(self.expression())
                        if not self.match(TokenType.COMMA):
                            break
                self.expect(TokenType.RPAREN, "Expected ')' after arguments.")
                return CallExpr(loc=token.loc, callee=token.lexeme, args=args)
            return Identifier(loc=token.loc, name=token.lexeme)
        elif self.match(TokenType.LPAREN):
            expr = self.expression()
            self.expect(TokenType.RPAREN, "Expected ')' after expression.")
            return expr
        raise self.error(f"Unexpected token '{token.lexeme}'.")

    def expect(self, tok_type: TokenType, message: str) -> Token:
        if self.peek().type == tok_type:
            return self.advance()
        raise self.error(f"{message} (Got '{self.peek().lexeme}')")

    def error(self, message: str) -> Exception:
        loc = self.peek().loc
        err_msg = f"Syntax Error at {loc}: {message}"
        self.errors.append(err_msg)
        return Exception(err_msg)