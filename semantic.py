"""
Semantic Analyzer for Mini Language
Performs type checking and symbol table management
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from parser import (
    ASTNode, ProgramNode, VarDeclNode, AssignNode,
    PrintNode, IfNode, WhileNode, BinaryOpNode,
    NumberNode, IdentifierNode
)


@dataclass
class Symbol:
    name: str
    data_type: str
    value: Optional[Any] = None


class SymbolTable:
    def __init__(self):
        self.symbols: Dict[str, Symbol] = {}
    
    def define(self, name: str, data_type: str, value: Any = None):
        if name in self.symbols:
            raise Exception(f"Semantic Error: Variable '{name}' already declared")
        self.symbols[name] = Symbol(name, data_type, value)
    
    def lookup(self, name: str) -> Symbol:
        if name not in self.symbols:
            raise Exception(f"Semantic Error: Variable '{name}' not declared")
        return self.symbols[name]
    
    def exists(self, name: str) -> bool:
        return name in self.symbols
    
    def update(self, name: str, value: Any):
        if name not in self.symbols:
            raise Exception(f"Semantic Error: Variable '{name}' not declared")
        self.symbols[name].value = value


class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def error(self, message: str):
        self.errors.append(message)
        raise Exception(f"Semantic Error: {message}")
    
    def warning(self, message: str):
        self.warnings.append(message)
    
    def analyze(self, node: ASTNode) -> bool:
        """Analyze the AST and return True if no errors"""
        try:
            self.visit(node)
            return len(self.errors) == 0
        except Exception as e:
            print(f"Analysis failed: {e}")
            return False
    
    def visit(self, node: ASTNode) -> str:
        """Visit a node and return its type"""
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node: ASTNode):
        raise Exception(f"No visit method for {type(node).__name__}")
    
    def visit_ProgramNode(self, node: ProgramNode) -> str:
        for statement in node.statements:
            self.visit(statement)
        return "void"
    
    def visit_VarDeclNode(self, node: VarDeclNode) -> str:
        # Check if variable already exists
        if self.symbol_table.exists(node.name):
            self.error(f"Variable '{node.name}' is already declared")
        
        # Analyze the value expression
        value_type = self.visit(node.value)
        
        # Add to symbol table
        self.symbol_table.define(node.name, value_type)
        
        return "void"
    
    def visit_AssignNode(self, node: AssignNode) -> str:
        # Check if variable exists
        symbol = self.symbol_table.lookup(node.name)
        
        # Analyze the value expression
        value_type = self.visit(node.value)
        
        # Type checking
        if symbol.data_type != value_type:
            self.warning(f"Type mismatch in assignment to '{node.name}'")
        
        return "void"
    
    def visit_PrintNode(self, node: PrintNode) -> str:
        self.visit(node.expression)
        return "void"
    
    def visit_IfNode(self, node: IfNode) -> str:
        # Analyze condition
        cond_type = self.visit(node.condition)
        
        # Analyze then body
        for stmt in node.then_body:
            self.visit(stmt)
        
        # Analyze else body if exists
        if node.else_body:
            for stmt in node.else_body:
                self.visit(stmt)
        
        return "void"
    
    def visit_WhileNode(self, node: WhileNode) -> str:
        # Analyze condition
        self.visit(node.condition)
        
        # Analyze body
        for stmt in node.body:
            self.visit(stmt)
        
        return "void"
    
    def visit_BinaryOpNode(self, node: BinaryOpNode) -> str:
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        
        # Type checking for operators
        if node.operator in ['+', '-', '*', '/']:
            if left_type != "int" or right_type != "int":
                self.error(f"Arithmetic operator '{node.operator}' requires integer operands")
            return "int"
        
        elif node.operator in ['==', '!=', '<', '>', '<=', '>=']:
            if left_type != right_type:
                self.warning(f"Comparison between different types")
            return "bool"
        
        return "unknown"
    
    def visit_NumberNode(self, node: NumberNode) -> str:
        return "int"
    
    def visit_IdentifierNode(self, node: IdentifierNode) -> str:
        symbol = self.symbol_table.lookup(node.name)
        return symbol.data_type
    
    def get_symbol_table(self) -> Dict[str, Symbol]:
        return self.symbol_table.symbols


def main():
    from lexer import Lexer
    from parser import Parser
    
    code = """
    var x = 10;
    var y = 20;
    var z = x + y;
    print(z);
    """
    
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    
    analyzer = SemanticAnalyzer()
    success = analyzer.analyze(ast)
    
    print("=" * 50)
    print("SEMANTIC ANALYZER OUTPUT")
    print("=" * 50)
    print(f"Analysis successful: {success}")
    print("\nSymbol Table:")
    print("-" * 30)
    for name, symbol in analyzer.get_symbol_table().items():
        print(f"  {name}: {symbol.data_type}")
    
    if analyzer.warnings:
        print("\nWarnings:")
        for warning in analyzer.warnings:
            print(f"  - {warning}")


if __name__ == "__main__":
    main()