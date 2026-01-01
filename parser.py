"""
Parser for Mini Language
Converts tokens into Abstract Syntax Tree (AST)
"""

from dataclasses import dataclass
from typing import List, Optional, Any
from lexer import Token, TokenType, Lexer


# AST Node Classes
@dataclass
class ASTNode:
    pass


@dataclass
class NumberNode(ASTNode):
    value: int


@dataclass
class IdentifierNode(ASTNode):
    name: str


@dataclass
class BinaryOpNode(ASTNode):
    left: ASTNode
    operator: str
    right: ASTNode


@dataclass
class VarDeclNode(ASTNode):
    name: str
    value: ASTNode


@dataclass
class AssignNode(ASTNode):
    name: str
    value: ASTNode


@dataclass
class PrintNode(ASTNode):
    expression: ASTNode


@dataclass
class IfNode(ASTNode):
    condition: ASTNode
    then_body: List[ASTNode]
    else_body: Optional[List[ASTNode]]


@dataclass
class WhileNode(ASTNode):
    condition: ASTNode
    body: List[ASTNode]


@dataclass
class ProgramNode(ASTNode):
    statements: List[ASTNode]


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def error(self, message: str):
        token = self.current_token()
        raise Exception(f"Parser Error at line {token.line}: {message}")
    
    def current_token(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]
    
    def peek(self) -> Token:
        return self.current_token()
    
    def advance(self) -> Token:
        token = self.current_token()
        self.pos += 1
        return token
    
    def expect(self, token_type: TokenType) -> Token:
        token = self.current_token()
        if token.type != token_type:
            self.error(f"Expected {token_type.name}, got {token.type.name}")
        return self.advance()
    
    def parse(self) -> ProgramNode:
        statements = []
        while self.peek().type != TokenType.EOF:
            statements.append(self.parse_statement())
        return ProgramNode(statements)
    
    def parse_statement(self) -> ASTNode:
        token = self.peek()
        
        if token.type == TokenType.VAR:
            return self.parse_var_declaration()
        elif token.type == TokenType.PRINT:
            return self.parse_print()
        elif token.type == TokenType.IF:
            return self.parse_if()
        elif token.type == TokenType.WHILE:
            return self.parse_while()
        elif token.type == TokenType.IDENTIFIER:
            return self.parse_assignment()
        else:
            self.error(f"Unexpected token: {token.type.name}")
    
    def parse_var_declaration(self) -> VarDeclNode:
        self.expect(TokenType.VAR)
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.ASSIGN)
        value = self.parse_expression()
        self.expect(TokenType.SEMICOLON)
        return VarDeclNode(name, value)
    
    def parse_assignment(self) -> AssignNode:
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.ASSIGN)
        value = self.parse_expression()
        self.expect(TokenType.SEMICOLON)
        return AssignNode(name, value)
    
    def parse_print(self) -> PrintNode:
        self.expect(TokenType.PRINT)
        self.expect(TokenType.LPAREN)
        expression = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.SEMICOLON)
        return PrintNode(expression)
    
    def parse_if(self) -> IfNode:
        self.expect(TokenType.IF)
        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.LBRACE)
        
        then_body = []
        while self.peek().type != TokenType.RBRACE:
            then_body.append(self.parse_statement())
        self.expect(TokenType.RBRACE)
        
        else_body = None
        if self.peek().type == TokenType.ELSE:
            self.advance()
            self.expect(TokenType.LBRACE)
            else_body = []
            while self.peek().type != TokenType.RBRACE:
                else_body.append(self.parse_statement())
            self.expect(TokenType.RBRACE)
        
        return IfNode(condition, then_body, else_body)
    
    def parse_while(self) -> WhileNode:
        self.expect(TokenType.WHILE)
        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.LBRACE)
        
        body = []
        while self.peek().type != TokenType.RBRACE:
            body.append(self.parse_statement())
        self.expect(TokenType.RBRACE)
        
        return WhileNode(condition, body)
    
    def parse_expression(self) -> ASTNode:
        return self.parse_comparison()
    
    def parse_comparison(self) -> ASTNode:
        left = self.parse_additive()
        
        while self.peek().type in [TokenType.EQ, TokenType.NEQ, 
                                    TokenType.LT, TokenType.GT,
                                    TokenType.LTE, TokenType.GTE]:
            operator = self.advance().value
            right = self.parse_additive()
            left = BinaryOpNode(left, operator, right)
        
        return left
    
    def parse_additive(self) -> ASTNode:
        left = self.parse_multiplicative()
        
        while self.peek().type in [TokenType.PLUS, TokenType.MINUS]:
            operator = self.advance().value
            right = self.parse_multiplicative()
            left = BinaryOpNode(left, operator, right)
        
        return left
    
    def parse_multiplicative(self) -> ASTNode:
        left = self.parse_primary()
        
        while self.peek().type in [TokenType.MULTIPLY, TokenType.DIVIDE]:
            operator = self.advance().value
            right = self.parse_primary()
            left = BinaryOpNode(left, operator, right)
        
        return left
    
    def parse_primary(self) -> ASTNode:
        token = self.peek()
        
        if token.type == TokenType.INTEGER:
            self.advance()
            return NumberNode(int(token.value))
        
        elif token.type == TokenType.IDENTIFIER:
            self.advance()
            return IdentifierNode(token.value)
        
        elif token.type == TokenType.LPAREN:
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN)
            return expr
        
        else:
            self.error(f"Unexpected token in expression: {token.type.name}")


def print_ast(node: ASTNode, indent: int = 0):
    """Pretty print the AST"""
    prefix = "  " * indent
    
    if isinstance(node, ProgramNode):
        print(f"{prefix}Program:")
        for stmt in node.statements:
            print_ast(stmt, indent + 1)
    
    elif isinstance(node, VarDeclNode):
        print(f"{prefix}VarDecl: {node.name}")
        print_ast(node.value, indent + 1)
    
    elif isinstance(node, AssignNode):
        print(f"{prefix}Assign: {node.name}")
        print_ast(node.value, indent + 1)
    
    elif isinstance(node, PrintNode):
        print(f"{prefix}Print:")
        print_ast(node.expression, indent + 1)
    
    elif isinstance(node, IfNode):
        print(f"{prefix}If:")
        print(f"{prefix}  Condition:")
        print_ast(node.condition, indent + 2)
        print(f"{prefix}  Then:")
        for stmt in node.then_body:
            print_ast(stmt, indent + 2)
        if node.else_body:
            print(f"{prefix}  Else:")
            for stmt in node.else_body:
                print_ast(stmt, indent + 2)
    
    elif isinstance(node, WhileNode):
        print(f"{prefix}While:")
        print(f"{prefix}  Condition:")
        print_ast(node.condition, indent + 2)
        print(f"{prefix}  Body:")
        for stmt in node.body:
            print_ast(stmt, indent + 2)
    
    elif isinstance(node, BinaryOpNode):
        print(f"{prefix}BinaryOp: {node.operator}")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)
    
    elif isinstance(node, NumberNode):
        print(f"{prefix}Number: {node.value}")
    
    elif isinstance(node, IdentifierNode):
        print(f"{prefix}Identifier: {node.name}")


def main():
    code = """
    var x = 10;
    var y = 20;
    print(x + y);
    """
    
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    
    print("=" * 50)
    print("PARSER OUTPUT - AST")
    print("=" * 50)
    print_ast(ast)


if __name__ == "__main__":
    main()