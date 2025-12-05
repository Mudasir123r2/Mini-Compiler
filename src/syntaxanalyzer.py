"""
Syntax Analyzer (Parser) for SimpleCalc Language
=================================================
Phase 2 of the compiler - Recursive Descent Parser
Implements LL(1) parsing for the transformed grammar.
"""

from typing import List, Optional
from dataclasses import dataclass
from lexicalanalyzer import Token, TokenType


# ============================================================================
# ABSTRACT SYNTAX TREE (AST) NODE DEFINITIONS
# ============================================================================

@dataclass
class ASTNode:
    """Base class for AST nodes"""
    pass

@dataclass
class Program(ASTNode):
    statements: List[ASTNode]

@dataclass
class Declaration(ASTNode):
    var_type: str
    var_name: str
    expr: ASTNode

@dataclass
class Assignment(ASTNode):
    var_name: str
    expr: ASTNode

@dataclass
class PrintStmt(ASTNode):
    expr: ASTNode

@dataclass
class IfStmt(ASTNode):
    condition: ASTNode
    then_stmt: ASTNode
    else_stmt: Optional[ASTNode]

@dataclass
class BinaryOp(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode

@dataclass
class UnaryOp(ASTNode):
    op: str
    operand: ASTNode

@dataclass
class Number(ASTNode):
    value: any
    num_type: str

@dataclass
class Identifier(ASTNode):
    name: str


# ============================================================================
# RECURSIVE DESCENT PARSER
# ============================================================================

class Parser:
    """
    Recursive Descent Parser for SimpleCalc language.
    Implements LL(1) parsing based on the transformed grammar.
    
    Features:
    - Recursive descent parsing
    - Panic mode error recovery
    - Detailed error messages with line numbers
    - AST construction
    """
    
    # Synchronization tokens for error recovery (statement starters)
    SYNC_TOKENS = {TokenType.INT, TokenType.FLOAT, TokenType.PRINT, 
                   TokenType.IF, TokenType.EOF, TokenType.SEMICOLON}
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[0] if tokens else None
        self.errors: List[str] = []  # Collect all errors
        self.panic_mode = False  # Flag for error recovery
    
    def parse(self) -> Program:
        """Entry point: parse the entire program"""
        statements = self._parse_statement_list()
        if self.errors:
            print("\n--- Syntax Errors Detected ---")
            for err in self.errors:
                print(f"  {err}")
        return Program(statements)
    
    def _current(self) -> Token:
        return self.current_token
    
    def _advance(self):
        """Move to next token"""
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
            self.current_token = self.tokens[self.pos]
    
    def _expect(self, token_type: TokenType) -> Token:
        """Expect a specific token type with error recovery"""
        if self.current_token.type != token_type:
            self._error(f"Expected {token_type.name}, got {self.current_token.type.name}")
            # Don't advance if we're in panic mode - let recovery handle it
            if not self.panic_mode:
                self._synchronize()
            # Return a dummy token to allow parsing to continue
            return Token(token_type, None, self.current_token.line, self.current_token.column)
        token = self.current_token
        self._advance()
        return token
    
    def _synchronize(self):
        """
        Panic mode error recovery.
        Skip tokens until we find a synchronization point (statement boundary).
        """
        self.panic_mode = True
        while self.current_token.type not in self.SYNC_TOKENS:
            self._advance()
        
        # If we hit a semicolon, skip it to start fresh
        if self.current_token.type == TokenType.SEMICOLON:
            self._advance()
        
        self.panic_mode = False
    
    def _parse_statement_list(self) -> List[ASTNode]:
        """StatementList → Statement StatementList'"""
        statements = []
        while self.current_token.type != TokenType.EOF:
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
        return statements
    
    def _parse_statement(self) -> Optional[ASTNode]:
        """Statement → Declaration | Assignment | PrintStmt | IfStmt"""
        token = self.current_token
        
        try:
            if token.type in [TokenType.INT, TokenType.FLOAT]:
                return self._parse_declaration()
            elif token.type == TokenType.ID:
                return self._parse_assignment()
            elif token.type == TokenType.PRINT:
                return self._parse_print_stmt()
            elif token.type == TokenType.IF:
                return self._parse_if_stmt()
            else:
                self._error(f"Unexpected token {token.type.name} - expected statement")
                self._synchronize()
                return None
        except Exception as e:
            # Catch any parsing errors and recover
            self._error(f"Error parsing statement: {str(e)}")
            self._synchronize()
            return None
    
    def _parse_declaration(self) -> Declaration:
        """Declaration → Type ID = Expr ;"""
        var_type = self.current_token.value
        self._advance()
        
        var_name = self._expect(TokenType.ID).value
        self._expect(TokenType.ASSIGN)
        expr = self._parse_expr()
        self._expect(TokenType.SEMICOLON)
        
        return Declaration(var_type, var_name, expr)
    
    def _parse_assignment(self) -> Assignment:
        """Assignment → ID = Expr ;"""
        var_name = self._expect(TokenType.ID).value
        self._expect(TokenType.ASSIGN)
        expr = self._parse_expr()
        self._expect(TokenType.SEMICOLON)
        
        return Assignment(var_name, expr)
    
    def _parse_print_stmt(self) -> PrintStmt:
        """PrintStmt → print ( Expr ) ;"""
        self._expect(TokenType.PRINT)
        self._expect(TokenType.LPAREN)
        expr = self._parse_expr()
        self._expect(TokenType.RPAREN)
        self._expect(TokenType.SEMICOLON)
        
        return PrintStmt(expr)
    
    def _parse_if_stmt(self) -> IfStmt:
        """IfStmt → if ( Expr ) then Statement ElsePart"""
        self._expect(TokenType.IF)
        self._expect(TokenType.LPAREN)
        condition = self._parse_expr()
        self._expect(TokenType.RPAREN)
        self._expect(TokenType.THEN)
        then_stmt = self._parse_statement()
        
        else_stmt = None
        if self.current_token.type == TokenType.ELSE:
            self._advance()
            else_stmt = self._parse_statement()
        
        return IfStmt(condition, then_stmt, else_stmt)
    
    def _parse_expr(self) -> ASTNode:
        """Expr → Term Expr'"""
        left = self._parse_term()
        return self._parse_expr_prime(left)
    
    def _parse_expr_prime(self, left: ASTNode) -> ASTNode:
        """Expr' → + Term Expr' | - Term Expr' | RelOp Term Expr' | ε"""
        while self.current_token.type in [TokenType.PLUS, TokenType.MINUS,
                                          TokenType.LT, TokenType.GT, 
                                          TokenType.LE, TokenType.GE,
                                          TokenType.EQ, TokenType.NE]:
            op = self.current_token.value
            self._advance()
            right = self._parse_term()
            left = BinaryOp(op, left, right)
        return left
    
    def _parse_term(self) -> ASTNode:
        """Term → Factor Term'"""
        left = self._parse_factor()
        return self._parse_term_prime(left)
    
    def _parse_term_prime(self, left: ASTNode) -> ASTNode:
        """Term' → * Factor Term' | / Factor Term' | % Factor Term' | ε"""
        while self.current_token.type in [TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO]:
            op = self.current_token.value
            self._advance()
            right = self._parse_factor()
            left = BinaryOp(op, left, right)
        return left
    
    def _parse_factor(self) -> ASTNode:
        """Factor → ( Expr ) | ID | NUM"""
        token = self.current_token
        
        if token.type == TokenType.LPAREN:
            self._advance()
            expr = self._parse_expr()
            self._expect(TokenType.RPAREN)
            return expr
        elif token.type == TokenType.ID:
            self._advance()
            return Identifier(token.value)
        elif token.type == TokenType.INTNUM:
            self._advance()
            return Number(token.value, 'int')
        elif token.type == TokenType.FLOATNUM:
            self._advance()
            return Number(token.value, 'float')
        else:
            self._error(f"Unexpected token in factor: {token.type.name}")
            self._advance()
            return Number(0, 'int')
    
    def _error(self, message: str):
        """Record a syntax error with line number"""
        error_msg = f"Syntax Error at Line {self.current_token.line}: {message}"
        self.errors.append(error_msg)
        print(error_msg)
    
    def get_errors(self) -> List[str]:
        """Return all collected errors"""
        return self.errors
