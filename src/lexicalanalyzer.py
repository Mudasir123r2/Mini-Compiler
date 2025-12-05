import re
from enum import Enum
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

# PHASE 1: LEXICAL ANALYSIS
# ============================================================================

class TokenType(Enum):
    # Keywords
    INT = "INT"
    FLOAT = "FLOAT"
    PRINT = "PRINT"
    IF = "IF"
    ELSE = "ELSE"
    THEN = "THEN"
    
    # Identifiers and Literals
    ID = "ID"
    INTNUM = "INTNUM"
    FLOATNUM = "FLOATNUM"
    
    # Operators
    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    MODULO = "MODULO"
    ASSIGN = "ASSIGN"
    
    # Relational Operators
    LT = "LT"
    GT = "GT"
    LE = "LE"
    GE = "GE"
    EQ = "EQ"
    NE = "NE"
    
    # Delimiters
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    SEMICOLON = "SEMICOLON"
    
    # Special
    EOF = "EOF"
    ERROR = "ERROR"

@dataclass
class Token:
    type: TokenType
    value: any
    line: int
    column: int
    
    def __repr__(self):
        return f"Token({self.type.name}, {self.value}, Line {self.line})"

class Lexer:
    def __init__(self, source_code: str):
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        
        # Token patterns
        self.keywords = {
            'int': TokenType.INT,
            'float': TokenType.FLOAT,
            'print': TokenType.PRINT,
            'if': TokenType.IF,
            'else': TokenType.ELSE,
            'then': TokenType.THEN
        }
        
        # Regular expressions for token matching
        self.patterns = [
            (r'[ \t]+', None),  # Whitespace (skip)
            (r'\n', 'NEWLINE'),
            (r'//[^\n]*', None),  # Single-line comment (skip)
            (r'/\*.*?\*/', None),  # Multi-line comment (skip)
            
            # Numbers (float before int to match decimal points)
            (r'\d+\.\d+', TokenType.FLOATNUM),
            (r'\d+', TokenType.INTNUM),
            
            # Operators (longer operators first)
            (r'<=', TokenType.LE),
            (r'>=', TokenType.GE),
            (r'==', TokenType.EQ),
            (r'!=', TokenType.NE),
            (r'<', TokenType.LT),
            (r'>', TokenType.GT),
            (r'\+', TokenType.PLUS),
            (r'-', TokenType.MINUS),
            (r'\*', TokenType.MULTIPLY),
            (r'/', TokenType.DIVIDE),
            (r'%', TokenType.MODULO),
            (r'=', TokenType.ASSIGN),
            
            # Delimiters
            (r'\(', TokenType.LPAREN),
            (r'\)', TokenType.RPAREN),
            (r';', TokenType.SEMICOLON),
            
            # Identifiers (must come after keywords)
            (r'[a-zA-Z_][a-zA-Z0-9_]*', TokenType.ID),
        ]
        
        self.compiled_patterns = [(re.compile(pattern), token_type) 
                                   for pattern, token_type in self.patterns]
    
    def tokenize(self) -> List[Token]:
        """Main tokenization method"""
        while self.pos < len(self.source):
            self._skip_whitespace_and_comments()
            
            if self.pos >= len(self.source):
                break
            
            token = self._next_token()
            if token:
                if token.type != 'NEWLINE':
                    self.tokens.append(token)
            else:
                # Lexical error
                self._error(f"Unexpected character '{self.source[self.pos]}'")
                self.pos += 1
        
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens
    
    def _skip_whitespace_and_comments(self):
        """Skip whitespace and comments"""
        while self.pos < len(self.source):
            if self.source[self.pos] in ' \t':
                self.pos += 1
                self.column += 1
            elif self.source[self.pos] == '\n':
                self.pos += 1
                self.line += 1
                self.column = 1
            elif self.source[self.pos:self.pos+2] == '//':
                # Skip single-line comment
                while self.pos < len(self.source) and self.source[self.pos] != '\n':
                    self.pos += 1
            elif self.source[self.pos:self.pos+2] == '/*':
                # Skip multi-line comment
                self.pos += 2
                while self.pos < len(self.source) - 1:
                    if self.source[self.pos:self.pos+2] == '*/':
                        self.pos += 2
                        break
                    if self.source[self.pos] == '\n':
                        self.line += 1
                        self.column = 1
                    self.pos += 1
            else:
                break
    
    def _next_token(self) -> Optional[Token]:
        """Get next token"""
        for pattern, token_type in self.compiled_patterns:
            match = pattern.match(self.source, self.pos)
            if match:
                value = match.group(0)
                start_col = self.column
                
                self.pos = match.end()
                self.column += len(value)
                
                if token_type is None:
                    return None  # Skip whitespace/comments
                
                if token_type == 'NEWLINE':
                    self.line += 1
                    self.column = 1
                    return None
                
                # Check if ID is actually a keyword
                if token_type == TokenType.ID and value in self.keywords:
                    token_type = self.keywords[value]
                    return Token(token_type, value, self.line, start_col)
                
                # Convert numeric values
                if token_type == TokenType.INTNUM:
                    return Token(token_type, int(value), self.line, start_col)
                elif token_type == TokenType.FLOATNUM:
                    return Token(token_type, float(value), self.line, start_col)
                
                return Token(token_type, value, self.line, start_col)
        
        return None
    
    def _error(self, message: str):
        print(f"Lexical Error at Line {self.line}, Column {self.column}: {message}")