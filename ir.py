"""
Intermediate Representation (IR) for Mini Language
Generates Three-Address Code (TAC) and IR instructions

Course: Compiler Construction (COSC-3104)
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum, auto
from parser import (
    ASTNode, ProgramNode, VarDeclNode, AssignNode,
    PrintNode, IfNode, WhileNode, BinaryOpNode,
    NumberNode, IdentifierNode
)


class IROpCode(Enum):
    """IR Operation Codes"""
    # Data Movement
    LOAD_CONST = auto()      # Load constant value
    LOAD_VAR = auto()        # Load variable
    STORE = auto()           # Store to variable
    COPY = auto()            # Copy value
    
    # Arithmetic Operations
    ADD = auto()
    SUB = auto()
    MUL = auto()
    DIV = auto()
    
    # Comparison Operations
    CMP_EQ = auto()          # Equal
    CMP_NEQ = auto()         # Not Equal
    CMP_LT = auto()          # Less Than
    CMP_GT = auto()          # Greater Than
    CMP_LTE = auto()         # Less Than or Equal
    CMP_GTE = auto()         # Greater Than or Equal
    
    # Control Flow
    LABEL = auto()           # Label definition
    JUMP = auto()            # Unconditional jump
    JUMP_IF_TRUE = auto()    # Jump if condition is true
    JUMP_IF_FALSE = auto()   # Jump if condition is false
    
    # I/O Operations
    PRINT = auto()           # Print value
    
    # Program Structure
    FUNC_BEGIN = auto()      # Function start
    FUNC_END = auto()        # Function end
    PROGRAM_START = auto()   # Program start
    PROGRAM_END = auto()     # Program end


@dataclass
class IRInstruction:
    """Single IR Instruction"""
    opcode: IROpCode
    result: Optional[str] = None    # Destination
    arg1: Optional[str] = None      # First operand
    arg2: Optional[str] = None      # Second operand
    
    def __str__(self):
        if self.opcode == IROpCode.LABEL:
            return f"{self.result}:"
        elif self.opcode == IROpCode.JUMP:
            return f"    JUMP {self.arg1}"
        elif self.opcode == IROpCode.JUMP_IF_FALSE:
            return f"    IF_FALSE {self.arg1} GOTO {self.arg2}"
        elif self.opcode == IROpCode.JUMP_IF_TRUE:
            return f"    IF_TRUE {self.arg1} GOTO {self.arg2}"
        elif self.opcode == IROpCode.LOAD_CONST:
            return f"    {self.result} = {self.arg1}"
        elif self.opcode == IROpCode.LOAD_VAR:
            return f"    {self.result} = {self.arg1}"
        elif self.opcode == IROpCode.STORE:
            return f"    {self.result} = {self.arg1}"
        elif self.opcode == IROpCode.COPY:
            return f"    {self.result} = {self.arg1}"
        elif self.opcode in [IROpCode.ADD, IROpCode.SUB, IROpCode.MUL, IROpCode.DIV]:
            op_map = {
                IROpCode.ADD: '+',
                IROpCode.SUB: '-',
                IROpCode.MUL: '*',
                IROpCode.DIV: '/'
            }
            return f"    {self.result} = {self.arg1} {op_map[self.opcode]} {self.arg2}"
        elif self.opcode in [IROpCode.CMP_EQ, IROpCode.CMP_NEQ, IROpCode.CMP_LT, 
                             IROpCode.CMP_GT, IROpCode.CMP_LTE, IROpCode.CMP_GTE]:
            op_map = {
                IROpCode.CMP_EQ: '==',
                IROpCode.CMP_NEQ: '!=',
                IROpCode.CMP_LT: '<',
                IROpCode.CMP_GT: '>',
                IROpCode.CMP_LTE: '<=',
                IROpCode.CMP_GTE: '>='
            }
            return f"    {self.result} = {self.arg1} {op_map[self.opcode]} {self.arg2}"
        elif self.opcode == IROpCode.PRINT:
            return f"    PRINT {self.arg1}"
        elif self.opcode == IROpCode.PROGRAM_START:
            return "PROGRAM_START:"
        elif self.opcode == IROpCode.PROGRAM_END:
            return "PROGRAM_END"
        else:
            return f"    {self.opcode.name} {self.result} {self.arg1} {self.arg2}"


@dataclass
class BasicBlock:
    """Basic Block for Control Flow Graph"""
    label: str
    instructions: List[IRInstruction]
    successors: List[str]
    predecessors: List[str]
    
    def __init__(self, label: str):
        self.label = label
        self.instructions = []
        self.successors = []
        self.predecessors = []


class IRGenerator:
    """
    Generates Intermediate Representation from AST
    Produces Three-Address Code (TAC)
    """
    
    def __init__(self):
        self.instructions: List[IRInstruction] = []
        self.temp_counter = 0
        self.label_counter = 0
        self.symbol_table: Dict[str, str] = {}
    
    def new_temp(self) -> str:
        """Generate new temporary variable"""
        self.temp_counter += 1
        return f"t{self.temp_counter}"
    
    def new_label(self) -> str:
        """Generate new label"""
        self.label_counter += 1
        return f"L{self.label_counter}"
    
    def emit(self, opcode: IROpCode, result: str = None, 
             arg1: str = None, arg2: str = None):
        """Emit an IR instruction"""
        instruction = IRInstruction(opcode, result, arg1, arg2)
        self.instructions.append(instruction)
        return instruction
    
    def generate(self, node: ASTNode) -> List[IRInstruction]:
        """Generate IR from AST"""
        self.instructions = []
        self.emit(IROpCode.PROGRAM_START)
        self.visit(node)
        self.emit(IROpCode.PROGRAM_END)
        return self.instructions
    
    def visit(self, node: ASTNode) -> str:
        """Visit AST node and return result location"""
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
        self.emit(IROpCode.STORE, node.name, value)
        self.symbol_table[node.name] = "int"
        return node.name
    
    def visit_AssignNode(self, node: AssignNode) -> str:
        value = self.visit(node.value)
        self.emit(IROpCode.STORE, node.name, value)
        return node.name
    
    def visit_PrintNode(self, node: PrintNode) -> str:
        value = self.visit(node.expression)
        self.emit(IROpCode.PRINT, arg1=value)
        return ""
    
    def visit_IfNode(self, node: IfNode) -> str:
        # Generate condition
        condition = self.visit(node.condition)
        
        # Labels
        else_label = self.new_label()
        end_label = self.new_label()
        
        # Jump if false to else
        self.emit(IROpCode.JUMP_IF_FALSE, arg1=condition, arg2=else_label)
        
        # Then block
        for stmt in node.then_body:
            self.visit(stmt)
        self.emit(IROpCode.JUMP, arg1=end_label)
        
        # Else block
        self.emit(IROpCode.LABEL, result=else_label)
        if node.else_body:
            for stmt in node.else_body:
                self.visit(stmt)
        
        # End label
        self.emit(IROpCode.LABEL, result=end_label)
        return ""
    
    def visit_WhileNode(self, node: WhileNode) -> str:
        # Labels
        start_label = self.new_label()
        end_label = self.new_label()
        
        # Start label
        self.emit(IROpCode.LABEL, result=start_label)
        
        # Condition
        condition = self.visit(node.condition)
        self.emit(IROpCode.JUMP_IF_FALSE, arg1=condition, arg2=end_label)
        
        # Body
        for stmt in node.body:
            self.visit(stmt)
        
        # Jump back to start
        self.emit(IROpCode.JUMP, arg1=start_label)
        
        # End label
        self.emit(IROpCode.LABEL, result=end_label)
        return ""
    
    def visit_BinaryOpNode(self, node: BinaryOpNode) -> str:
        left = self.visit(node.left)
        right = self.visit(node.right)
        result = self.new_temp()
        
        # Map operators to opcodes
        op_map = {
            '+': IROpCode.ADD,
            '-': IROpCode.SUB,
            '*': IROpCode.MUL,
            '/': IROpCode.DIV,
            '==': IROpCode.CMP_EQ,
            '!=': IROpCode.CMP_NEQ,
            '<': IROpCode.CMP_LT,
            '>': IROpCode.CMP_GT,
            '<=': IROpCode.CMP_LTE,
            '>=': IROpCode.CMP_GTE
        }
        
        opcode = op_map.get(node.operator)
        if opcode:
            self.emit(opcode, result, left, right)
        else:
            raise Exception(f"Unknown operator: {node.operator}")
        
        return result
    
    def visit_NumberNode(self, node: NumberNode) -> str:
        temp = self.new_temp()
        self.emit(IROpCode.LOAD_CONST, temp, str(node.value))
        return temp
    
    def visit_IdentifierNode(self, node: IdentifierNode) -> str:
        return node.name


class ThreeAddressCode:
    """
    Three-Address Code Generator
    Simplified TAC representation
    """
    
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
        """Generate TAC from AST"""
        self.code = []
        self.emit("; ========================================")
        self.emit("; THREE-ADDRESS CODE (TAC)")
        self.emit("; Generated by Mini Compiler")
        self.emit("; ========================================")
        self.emit("")
        self.emit("START:")
        self.visit(node)
        self.emit("")
        self.emit("END:")
        self.emit("    HALT")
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
        self.emit(f"    {node.name} := {value}")
        return node.name
    
    def visit_AssignNode(self, node: AssignNode) -> str:
        value = self.visit(node.value)
        self.emit(f"    {node.name} := {value}")
        return node.name
    
    def visit_PrintNode(self, node: PrintNode) -> str:
        value = self.visit(node.expression)
        self.emit(f"    PRINT {value}")
        return ""
    
    def visit_IfNode(self, node: IfNode) -> str:
        condition = self.visit(node.condition)
        else_label = self.new_label()
        end_label = self.new_label()
        
        self.emit(f"    IF_FALSE {condition} GOTO {else_label}")
        self.emit("")
        
        # Then block
        self.emit(f"    ; THEN block")
        for stmt in node.then_body:
            self.visit(stmt)
        self.emit(f"    GOTO {end_label}")
        self.emit("")
        
        # Else block
        self.emit(f"{else_label}:")
        self.emit(f"    ; ELSE block")
        if node.else_body:
            for stmt in node.else_body:
                self.visit(stmt)
        self.emit("")
        
        self.emit(f"{end_label}:")
        return ""
    
    def visit_WhileNode(self, node: WhileNode) -> str:
        start_label = self.new_label()
        end_label = self.new_label()
        
        self.emit("")
        self.emit(f"{start_label}:  ; WHILE loop start")
        
        condition = self.visit(node.condition)
        self.emit(f"    IF_FALSE {condition} GOTO {end_label}")
        
        # Body
        self.emit(f"    ; LOOP body")
        for stmt in node.body:
            self.visit(stmt)
        
        self.emit(f"    GOTO {start_label}")
        self.emit(f"{end_label}:  ; WHILE loop end")
        self.emit("")
        return ""
    
    def visit_BinaryOpNode(self, node: BinaryOpNode) -> str:
        left = self.visit(node.left)
        right = self.visit(node.right)
        temp = self.new_temp()
        self.emit(f"    {temp} := {left} {node.operator} {right}")
        return temp
    
    def visit_NumberNode(self, node: NumberNode) -> str:
        return str(node.value)
    
    def visit_IdentifierNode(self, node: IdentifierNode) -> str:
        return node.name


class ControlFlowGraph:
    """
    Generates Control Flow Graph from IR
    """
    
    def __init__(self, ir_instructions: List[IRInstruction]):
        self.instructions = ir_instructions
        self.blocks: Dict[str, BasicBlock] = {}
        self.entry_block: Optional[str] = None
    
    def build(self):
        """Build CFG from IR instructions"""
        current_label = "entry"
        current_block = BasicBlock(current_label)
        self.blocks[current_label] = current_block
        self.entry_block = current_label
        
        for instr in self.instructions:
            if instr.opcode == IROpCode.LABEL:
                # Start new block
                if current_block.instructions:
                    current_block.successors.append(instr.result)
                current_label = instr.result
                current_block = BasicBlock(current_label)
                self.blocks[current_label] = current_block
            else:
                current_block.instructions.append(instr)
                
                # Handle jumps
                if instr.opcode == IROpCode.JUMP:
                    current_block.successors.append(instr.arg1)
                elif instr.opcode in [IROpCode.JUMP_IF_TRUE, IROpCode.JUMP_IF_FALSE]:
                    current_block.successors.append(instr.arg2)
        
        # Build predecessor lists
        for label, block in self.blocks.items():
            for succ in block.successors:
                if succ in self.blocks:
                    self.blocks[succ].predecessors.append(label)
    
    def print_cfg(self):
        """Print the CFG"""
        print("\n; CONTROL FLOW GRAPH")
        print("; " + "=" * 40)
        for label, block in self.blocks.items():
            print(f"\nBlock: {label}")
            print(f"  Predecessors: {block.predecessors}")
            print(f"  Successors: {block.successors}")
            print(f"  Instructions:")
            for instr in block.instructions:
                print(f"    {instr}")


class IROptimizer:
    """
    Basic IR Optimizations
    """
    
    def __init__(self, instructions: List[IRInstruction]):
        self.instructions = instructions
    
    def optimize(self) -> List[IRInstruction]:
        """Apply all optimizations"""
        self.constant_folding()
        self.dead_code_elimination()
        return self.instructions
    
    def constant_folding(self):
        """Fold constant expressions"""
        constants: Dict[str, int] = {}
        
        for i, instr in enumerate(self.instructions):
            if instr.opcode == IROpCode.LOAD_CONST:
                constants[instr.result] = int(instr.arg1)
            
            elif instr.opcode in [IROpCode.ADD, IROpCode.SUB, 
                                   IROpCode.MUL, IROpCode.DIV]:
                if instr.arg1 in constants and instr.arg2 in constants:
                    val1 = constants[instr.arg1]
                    val2 = constants[instr.arg2]
                    
                    if instr.opcode == IROpCode.ADD:
                        result = val1 + val2
                    elif instr.opcode == IROpCode.SUB:
                        result = val1 - val2
                    elif instr.opcode == IROpCode.MUL:
                        result = val1 * val2
                    elif instr.opcode == IROpCode.DIV:
                        result = val1 // val2
                    
                    # Replace with constant load
                    self.instructions[i] = IRInstruction(
                        IROpCode.LOAD_CONST, 
                        instr.result, 
                        str(result)
                    )
                    constants[instr.result] = result
    
    def dead_code_elimination(self):
        """Remove dead code (basic implementation)"""
        used_vars = set()
        
        # Find all used variables
        for instr in self.instructions:
            if instr.arg1 and not instr.arg1.isdigit():
                used_vars.add(instr.arg1)
            if instr.arg2 and not instr.arg2.isdigit():
                used_vars.add(instr.arg2)
        
        # Note: Full DCE would require more complex analysis


def main():
    """Test IR Generator"""
    from lexer import Lexer
    from parser import Parser
    
    code = """
    var x = 10;
    var y = 20;
    var z = x + y;
    print(z);
    
    if (x < y) {
        print(x);
    } else {
        print(y);
    }
    
    var i = 3;
    while (i > 0) {
        print(i);
        i = i - 1;
    }
    """
    
    # Lexical Analysis
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    
    # Parsing
    parser = Parser(tokens)
    ast = parser.parse()
    
    # Generate IR
    print("=" * 60)
    print("INTERMEDIATE REPRESENTATION (IR)")
    print("=" * 60)
    
    ir_gen = IRGenerator()
    ir_instructions = ir_gen.generate(ast)
    
    print("\nIR Instructions:")
    print("-" * 40)
    for instr in ir_instructions:
        print(instr)
    
    # Generate TAC
    print("\n" + "=" * 60)
    print("THREE-ADDRESS CODE (TAC)")
    print("=" * 60)
    
    tac_gen = ThreeAddressCode()
    tac = tac_gen.generate(ast)
    
    for line in tac:
        print(line)
    
    # Build CFG
    print("\n" + "=" * 60)
    print("CONTROL FLOW GRAPH (CFG)")
    print("=" * 60)
    
    cfg = ControlFlowGraph(ir_instructions)
    cfg.build()
    cfg.print_cfg()


if __name__ == "__main__":
    main()