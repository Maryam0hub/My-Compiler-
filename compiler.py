"""
Mini Language Compiler
Main driver that coordinates all compiler phases

Course: Compiler Construction (COSC-3104)
Instructor: Miss Iffat Razzaq
"""

import sys
import os
from typing import Optional

from lexer import Lexer, Token
from parser import Parser, ProgramNode, print_ast
from semantic import SemanticAnalyzer
from ir import IRGenerator, ThreeAddressCode, ControlFlowGraph, IROptimizer
from codegen import CodeGenerator


class MiniCompiler:
    def __init__(self, source_file: str):
        self.source_file = source_file
        self.source_code = ""
        self.tokens = []
        self.ast: Optional[ProgramNode] = None
        self.ir_instructions = []
        self.tac_code = []
        self.generated_code = ""
    
    def read_source(self) -> bool:
        """Read source code from file"""
        try:
            with open(self.source_file, 'r') as f:
                self.source_code = f.read()
            return True
        except FileNotFoundError:
            print(f"Error: File '{self.source_file}' not found")
            return False
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
    
    def run_lexer(self) -> bool:
        """Phase 1: Lexical Analysis"""
        self.print_phase_header("PHASE 1: LEXICAL ANALYSIS")
        
        try:
            lexer = Lexer(self.source_code)
            self.tokens = lexer.tokenize()
            
            print("\nTokens Generated:")
            print("-" * 50)
            for token in self.tokens:
                print(f"  {token}")
            
            print(f"\n✓ Lexical analysis completed: {len(self.tokens)} tokens")
            return True
        
        except Exception as e:
            print(f"\n✗ Lexical analysis failed: {e}")
            return False
    
    def run_parser(self) -> bool:
        """Phase 2: Syntax Analysis"""
        self.print_phase_header("PHASE 2: SYNTAX ANALYSIS (PARSING)")
        
        try:
            parser = Parser(self.tokens)
            self.ast = parser.parse()
            
            print("\nAbstract Syntax Tree (AST):")
            print("-" * 50)
            print_ast(self.ast)
            
            print(f"\n✓ Syntax analysis completed successfully")
            return True
        
        except Exception as e:
            print(f"\n✗ Syntax analysis failed: {e}")
            return False
    
    def run_semantic_analyzer(self) -> bool:
        """Phase 3: Semantic Analysis"""
        self.print_phase_header("PHASE 3: SEMANTIC ANALYSIS")
        
        try:
            analyzer = SemanticAnalyzer()
            success = analyzer.analyze(self.ast)
            
            print("\nSymbol Table:")
            print("-" * 50)
            print(f"{'Variable':<15} {'Type':<10}")
            print("-" * 25)
            for name, symbol in analyzer.get_symbol_table().items():
                print(f"  {name:<13} {symbol.data_type:<10}")
            
            if analyzer.warnings:
                print("\nWarnings:")
                for warning in analyzer.warnings:
                    print(f"  ⚠ {warning}")
            
            if success:
                print(f"\n✓ Semantic analysis completed successfully")
            else:
                print(f"\n✗ Semantic analysis found errors")
            
            return success
        
        except Exception as e:
            print(f"\n✗ Semantic analysis failed: {e}")
            return False
    
    def run_ir_generator(self) -> bool:
        """Phase 4: Intermediate Representation Generation"""
        self.print_phase_header("PHASE 4: INTERMEDIATE REPRESENTATION (IR)")
        
        try:
            # Generate IR Instructions
            ir_gen = IRGenerator()
            self.ir_instructions = ir_gen.generate(self.ast)
            
            print("\nIR Instructions:")
            print("-" * 50)
            for instr in self.ir_instructions:
                print(f"  {instr}")
            
            # Generate Three-Address Code
            tac_gen = ThreeAddressCode()
            self.tac_code = tac_gen.generate(self.ast)
            
            print("\n\nThree-Address Code (TAC):")
            print("-" * 50)
            for line in self.tac_code:
                print(line)
            
            # Build and display CFG
            cfg = ControlFlowGraph(self.ir_instructions)
            cfg.build()
            
            print("\n\nControl Flow Graph (CFG):")
            print("-" * 50)
            for label, block in cfg.blocks.items():
                print(f"  Block '{label}':")
                print(f"    Predecessors: {block.predecessors}")
                print(f"    Successors: {block.successors}")
            
            print(f"\n✓ IR generation completed successfully")
            return True
        
        except Exception as e:
            print(f"\n✗ IR generation failed: {e}")
            return False
    
    def run_code_generator(self) -> bool:
        """Phase 5: Code Generation"""
        self.print_phase_header("PHASE 5: CODE GENERATION")
        
        try:
            codegen = CodeGenerator()
            self.generated_code = codegen.generate(self.ast)
            
            print("\nGenerated Python Code:")
            print("-" * 50)
            print(self.generated_code)
            
            print(f"\n✓ Code generation completed successfully")
            return True
        
        except Exception as e:
            print(f"\n✗ Code generation failed: {e}")
            return False
    
    def execute(self) -> bool:
        """Execute the generated code"""
        self.print_phase_header("PHASE 6: EXECUTION")
        
        try:
            print("\nProgram Output:")
            print("-" * 50)
            exec(self.generated_code)
            print("\n✓ Execution completed successfully")
            return True
        
        except Exception as e:
            print(f"\n✗ Execution failed: {e}")
            return False
    
    def save_output(self):
        """Save generated code to files"""
        base_name = os.path.splitext(self.source_file)[0]
        
        # Save Python code
        with open(f"{base_name}_output.py", 'w') as f:
            f.write(self.generated_code)
        
        # Save TAC
        with open(f"{base_name}_tac.txt", 'w') as f:
            f.write("\n".join(self.tac_code))
        
        # Save IR
        with open(f"{base_name}_ir.txt", 'w') as f:
            for instr in self.ir_instructions:
                f.write(str(instr) + "\n")
        
        print(f"\n✓ Output files saved:")
        print(f"    - {base_name}_output.py")
        print(f"    - {base_name}_tac.txt")
        print(f"    - {base_name}_ir.txt")
    
    def print_phase_header(self, title: str):
        print("\n" + "=" * 60)
        print(title)
        print("=" * 60)
    
    def compile(self, execute: bool = True) -> bool:
        """Run all compiler phases"""
        
        # Print header
        print("╔" + "═" * 58 + "╗")
        print("║" + " MINI LANGUAGE COMPILER ".center(58) + "║")
        print("║" + " Compiler Construction - COSC-3104 ".center(58) + "║")
        print("║" + " Instructor: Miss Iffat Razzaq ".center(58) + "║")
        print("╚" + "═" * 58 + "╝")
        
        print(f"\nSource File: {self.source_file}")
        
        # Read source file
        if not self.read_source():
            return False
        
        print("\nSource Code:")
        print("-" * 50)
        print(self.source_code)
        
        # Run all phases
        phases = [
            ("Lexical Analysis", self.run_lexer),
            ("Syntax Analysis", self.run_parser),
            ("Semantic Analysis", self.run_semantic_analyzer),
            ("IR Generation", self.run_ir_generator),
            ("Code Generation", self.run_code_generator),
        ]
        
        for phase_name, phase_func in phases:
            if not phase_func():
                print(f"\n✗ Compilation failed at: {phase_name}")
                return False
        
        # Save output files
        self.save_output()
        
        # Execute if requested
        if execute:
            self.execute()
        
        # Print summary
        self.print_phase_header("COMPILATION SUMMARY")
        print("\n✓ All compilation phases completed successfully!")
        print("\nPhases Completed:")
        print("  1. Lexical Analysis    ✓")
        print("  2. Syntax Analysis     ✓")
        print("  3. Semantic Analysis   ✓")
        print("  4. IR Generation       ✓")
        print("  5. Code Generation     ✓")
        if execute:
            print("  6. Execution           ✓")
        
        return True


def main():
    # Default test file
    source_file = "test.mini"
    
    # Allow command line argument
    if len(sys.argv) > 1:
        source_file = sys.argv[1]
    
    # Create and run compiler
    compiler = MiniCompiler(source_file)
    success = compiler.compile(execute=True)
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()