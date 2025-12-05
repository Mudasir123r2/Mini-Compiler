"""
SimpleCalc Compiler Package
===========================
A mini compiler for educational purposes demonstrating all compilation phases.
"""

from .lexicalanalyzer import Lexer, Token, TokenType
from .syntaxanalyzer import Parser, Program, Declaration, Assignment, PrintStmt, IfStmt, BinaryOp, Number, Identifier
from .semanticanalyzer import SemanticAnalyzer, SymbolTable
from .codegen import IntermediateCodeGenerator
from .compiler import compile_program

__version__ = "1.0.0"
__all__ = [
    'Lexer', 'Token', 'TokenType',
    'Parser', 'Program', 'Declaration', 'Assignment', 'PrintStmt', 'IfStmt',
    'BinaryOp', 'Number', 'Identifier',
    'SemanticAnalyzer', 'SymbolTable',
    'IntermediateCodeGenerator',
    'compile_program'
]
