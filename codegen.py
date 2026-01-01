"""
Code Generator for Mini Language
Generates Python code from AST
"""

from typing import List
from parser import (
    ASTNode, ProgramNode, VarDeclNode, AssignNode,
    PrintNode, IfNode, WhileNode, BinaryOpNode,
    NumberNode, IdentifierNode
)


class CodeGenerator:
    def __init__(self):
        self.output: List[str] = []
        self.indent_level = 0
    
    def indent(self) -> str:
        return "    " * self.indent_level
    
    def emit(self, code: str):
        self.output.append(self.indent() + code)
    
    def generate(self, node: ASTNode) -> str:
        """Generate code and return as string"""
        self.output = []
        self.output.append("# Generated Python Code from Mini Language")
        self.output.append("# " + "=" * 45)
        self.output.append("")
        
        self.visit(node)
        
        return "\n".join(self.output)
    
    def visit(self, node: ASTNode) -> str:
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node: ASTNode):
        raise Exception(f"No visit method for {type(node).__name__}")
    
    def visit_ProgramNode(self, node: ProgramNode) -> str:
        for statement in node.statements:
            self.visit(statement)
        return ""
    
    def visit_VarDeclNode(self, node: VarDeclNode) -> str:
        value = self.visit(node.value)
        self.emit(f"{node.name} = {value}")
        return ""
    
    def visit_AssignNode(self, node: AssignNode) -> str:
        value = self.visit(node.value)
        self.emit(f"{node.name} = {value}")
        return ""
    
    def visit_PrintNode(self, node: PrintNode) -> str:
        expr = self.visit(node.expression)
        self.emit(f"print({expr})")
        return ""
    
    def visit_IfNode(self, node: IfNode) -> str:
        condition = self.visit(node.condition)
        self.emit(f"if {condition}:")
        
        self.indent_level += 1
        for stmt in node.then_body:
            self.visit(stmt)
        self.indent_level -= 1
        
        if node.else_body:
            self.emit("else:")
            self.indent_level += 1
            for stmt in node.else_body:
                self.visit(stmt)
            self.indent_level -= 1
        
        return ""
    
    def visit_WhileNode(self, node: WhileNode) -> str:
        condition = self.visit(node.condition)
        self.emit(f"while {condition}:")
        
        self.indent_level += 1
        for stmt in node.body:
            self.visit(stmt)
        self.indent_level -= 1
        
        return ""
    
    def visit_BinaryOpNode(self, node: BinaryOpNode) -> str:
        left = self.visit(node.left)
        right = self.visit(node.right)
        return f"({left} {node.operator} {right})"
    
    def visit_NumberNode(self, node: NumberNode) -> str:
        return str(node.value)
    
    def visit_IdentifierNode(self, node: IdentifierNode) -> str:
        return node.name


class IntermediateCodeGenerator:
    """Generates Three-Address Code (TAC)"""
    
    def __init__(self):
        self.code: List[str] = []
        self.temp_count = 0
        self.label_count = 0
    
    def new_temp(self) -> str:
        self.temp_count += 1
        return f"t{self.temp_count}"
    
    def new_label(self) -> str:
        self.label_count += 1
        return f"L{self.label_count}"
    
    def emit(self, instruction: str):
        self.code.append(instruction)
    
    def generate(self, node: ASTNode) -> List[str]:
        self.code = []
        self.code.append("; Three-Address Code (TAC)")
        self.code.append("; " + "=" * 40)
        self.visit(node)
        return self.code
    
    def visit(self, node: ASTNode) -> str:
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node: ASTNode):
        raise Exception(f"No visit method for {type(node).__name__}")
    
    def visit_ProgramNode(self, node: ProgramNode) -> str:
        for statement in node.statements:
            self.visit(statement)
        return ""
    
    def visit_VarDeclNode(self, node: VarDeclNode) -> str:
        value = self.visit(node.value)
        self.emit(f"{node.name} = {value}")
        return node.name
    
    def visit_AssignNode(self, node: AssignNode) -> str:
        value = self.visit(node.value)
        self.emit(f"{node.name} = {value}")
        return node.name
    
    def visit_PrintNode(self, node: PrintNode) -> str:
        expr = self.visit(node.expression)
        self.emit(f"PRINT {expr}")
        return ""
    
    def visit_IfNode(self, node: IfNode) -> str:
        condition = self.visit(node.condition)
        else_label = self.new_label()
        end_label = self.new_label()
        
        self.emit(f"IF_FALSE {condition} GOTO {else_label}")
        
        for stmt in node.then_body:
            self.visit(stmt)
        self.emit(f"GOTO {end_label}")
        
        self.emit(f"{else_label}:")
        if node.else_body:
            for stmt in node.else_body:
                self.visit(stmt)
        
        self.emit(f"{end_label}:")
        return ""
    
    def visit_WhileNode(self, node: WhileNode) -> str:
        start_label = self.new_label()
        end_label = self.new_label()
        
        self.emit(f"{start_label}:")
        condition = self.visit(node.condition)
        self.emit(f"IF_FALSE {condition} GOTO {end_label}")
        
        for stmt in node.body:
            self.visit(stmt)
        
        self.emit(f"GOTO {start_label}")
        self.emit(f"{end_label}:")
        return ""
    
    def visit_BinaryOpNode(self, node: BinaryOpNode) -> str:
        left = self.visit(node.left)
        right = self.visit(node.right)
        temp = self.new_temp()
        self.emit(f"{temp} = {left} {node.operator} {right}")
        return temp
    
    def visit_NumberNode(self, node: NumberNode) -> str:
        return str(node.value)
    
    def visit_IdentifierNode(self, node: IdentifierNode) -> str:
        return node.name


def main():
    from lexer import Lexer
    from parser import Parser
    
    code = """
    var x = 10;
    var y = 20;
    var z = x + y;
    print(z);
    if (x < y) {
        print(x);
    }
    """
    
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    
    # Generate Python code
    codegen = CodeGenerator()
    python_code = codegen.generate(ast)
    
    print("=" * 50)
    print("CODE GENERATOR OUTPUT - PYTHON")
    print("=" * 50)
    print(python_code)
    
    # Generate Three-Address Code
    tac_gen = IntermediateCodeGenerator()
    tac = tac_gen.generate(ast)
    
    print("\n" + "=" * 50)
    print("INTERMEDIATE CODE - THREE ADDRESS CODE")
    print("=" * 50)
    for line in tac:
        print(line)


if __name__ == "__main__":
    main()