"""
Lexical Analyzer for Mini Language
Converts source code into tokens

Course: Compiler Construction (COSC-3104)
"""

import re
from dataclasses import dataclass
from typing import List
from enum import Enum, auto


class TokenType(Enum):
    # Keywords
    VAR = auto()
    PRINT = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    
    # Data Types
    INTEGER = auto()
    IDENTIFIER = auto()
    
    # Operators
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    ASSIGN = auto()
    
    # Comparison Operators
    EQ = auto()
    NEQ = auto()
    LT = auto()
    GT = auto()
    LTE = auto()
    GTE = auto()
    
    # Delimiters
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    SEMICOLON = auto()
    
    # Special
    EOF = auto()


@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int
    
    def __repr__(self):
        return f"Token({self.type.name}, '{self.value}', Ln:{self.line}, Col:{self.column})"


class Lexer:
    def __init__(self, source_code: str):
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
        
        # Keywords mapping
        self.keywords = {
            'var': TokenType.VAR,
            'print': TokenType.PRINT,
            'if': TokenType.IF,
            'else': TokenType.ELSE,
            'while': TokenType.WHILE
        }
        
        # Single character tokens
        self.single_chars = {
            '+': TokenType.PLUS,
            '-': TokenType.MINUS,
            '*': TokenType.MULTIPLY,
            '(': TokenType.LPAREN,
            ')': TokenType.RPAREN,
            '{': TokenType.LBRACE,
            '}': TokenType.RBRACE,
            ';': TokenType.SEMICOLON
        }
    
    def error(self, message: str):
        raise Exception(f"Lexer Error at line {self.line}, column {self.column}: {message}")
    
    def peek(self) -> str:
        if self.pos < len(self.source):
            return self.source[self.pos]
        return '\0'
    
    def peek_next(self) -> str:
        if self.pos + 1 < len(self.source):
            return self.source[self.pos + 1]
        return '\0'
    
    def advance(self) -> str:
        char = self.peek()
        self.pos += 1
        if char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char
    
    def skip_whitespace_and_comments(self):
        """Skip all whitespace and comments in a loop"""
        while True:
            # Skip whitespace (spaces, tabs, newlines, carriage returns)
            while self.peek() in ' \t\n\r':
                self.advance()
            
            # Check for single-line comments
            if self.peek() == '/' and self.peek_next() == '/':
                # Skip until end of line
                while self.peek() != '\n' and self.peek() != '\0':
                    self.advance()
                # Continue looping to skip the newline and any following whitespace
                continue
            
            # No more whitespace or comments to skip
            break
    
    def read_number(self) -> Token:
        start_col = self.column
        start_line = self.line
        number = ''
        
        while self.peek().isdigit():
            number += self.advance()
        
        return Token(TokenType.INTEGER, number, start_line, start_col)
    
    def read_identifier(self) -> Token:
        start_col = self.column
        start_line = self.line
        identifier = ''
        
        while self.peek().isalnum() or self.peek() == '_':
            identifier += self.advance()
        
        # Check if keyword
        token_type = self.keywords.get(identifier, TokenType.IDENTIFIER)
        return Token(token_type, identifier, start_line, start_col)
    
    def tokenize(self) -> List[Token]:
        """Main tokenization loop"""
        
        while self.pos < len(self.source):
            # Skip whitespace and comments
            self.skip_whitespace_and_comments()
            
            # Check if we've reached the end
            if self.pos >= len(self.source):
                break
            
            char = self.peek()
            start_col = self.column
            start_line = self.line
            
            # Numbers
            if char.isdigit():
                self.tokens.append(self.read_number())
            
            # Identifiers and Keywords
            elif char.isalpha() or char == '_':
                self.tokens.append(self.read_identifier())
            
            # Two-character operators (must check before single-character)
            elif char == '=' and self.peek_next() == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.EQ, '==', start_line, start_col))
            
            elif char == '!' and self.peek_next() == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.NEQ, '!=', start_line, start_col))
            
            elif char == '<' and self.peek_next() == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.LTE, '<=', start_line, start_col))
            
            elif char == '>' and self.peek_next() == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.GTE, '>=', start_line, start_col))
            
            # Division operator (check after comments are handled)
            elif char == '/':
                self.advance()
                self.tokens.append(Token(TokenType.DIVIDE, '/', start_line, start_col))
            
            # Single character operators
            elif char == '=':
                self.advance()
                self.tokens.append(Token(TokenType.ASSIGN, '=', start_line, start_col))
            
            elif char == '<':
                self.advance()
                self.tokens.append(Token(TokenType.LT, '<', start_line, start_col))
            
            elif char == '>':
                self.advance()
                self.tokens.append(Token(TokenType.GT, '>', start_line, start_col))
            
            elif char in self.single_chars:
                self.advance()
                self.tokens.append(Token(self.single_chars[char], char, start_line, start_col))
            
            elif char == '\0':
                break
            
            else:
                self.error(f"Unexpected character: '{char}'")
        
        # Add EOF token
        self.tokens.append(Token(TokenType.EOF, 'EOF', self.line, self.column))
        return self.tokens


def main():
    # Test the lexer
    code = """
    // This is a comment
    var x = 10;
    var y = 20;
    // Another comment
    print(x + y);
    """
    
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    
    print("=" * 50)
    print("LEXER OUTPUT - TOKENS")
    print("=" * 50)
    for token in tokens:
        print(token)


if __name__ == "__main__":
    main()