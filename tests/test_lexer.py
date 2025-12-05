"""
Test Suite for SimpleCalc Lexical Analyzer
===========================================
Tests for Phase 1 of the compiler - tokenization
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from lexicalanalyzer import Lexer, Token, TokenType


class TestLexerBasics:
    """Test basic lexer functionality"""
    
    def test_empty_input(self):
        """Test empty source code"""
        lexer = Lexer("")
        tokens = lexer.tokenize()
        assert len(tokens) == 1
        assert tokens[0].type == TokenType.EOF
    
    def test_whitespace_only(self):
        """Test source with only whitespace"""
        lexer = Lexer("   \n\t\n   ")
        tokens = lexer.tokenize()
        assert len(tokens) == 1
        assert tokens[0].type == TokenType.EOF
    
    def test_single_line_comment(self):
        """Test single-line comments are skipped"""
        lexer = Lexer("// this is a comment\nint x = 5;")
        tokens = lexer.tokenize()
        # Should have: INT, ID(x), ASSIGN, INTNUM(5), SEMICOLON, EOF
        token_types = [t.type for t in tokens]
        assert TokenType.INT in token_types
        assert len(tokens) == 6
    
    def test_multi_line_comment(self):
        """Test multi-line comments are skipped"""
        lexer = Lexer("/* comment\n spans \n lines */int x = 5;")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.INT


class TestKeywords:
    """Test keyword recognition"""
    
    def test_int_keyword(self):
        lexer = Lexer("int")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.INT
        assert tokens[0].value == "int"
    
    def test_float_keyword(self):
        lexer = Lexer("float")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.FLOAT
        assert tokens[0].value == "float"
    
    def test_print_keyword(self):
        lexer = Lexer("print")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.PRINT
    
    def test_if_keyword(self):
        lexer = Lexer("if")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.IF
    
    def test_else_keyword(self):
        lexer = Lexer("else")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.ELSE
    
    def test_then_keyword(self):
        lexer = Lexer("then")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.THEN
    
    def test_all_keywords(self):
        lexer = Lexer("int float print if else then")
        tokens = lexer.tokenize()
        expected = [TokenType.INT, TokenType.FLOAT, TokenType.PRINT, 
                    TokenType.IF, TokenType.ELSE, TokenType.THEN, TokenType.EOF]
        actual = [t.type for t in tokens]
        assert actual == expected


class TestIdentifiers:
    """Test identifier recognition"""
    
    def test_simple_identifier(self):
        lexer = Lexer("myVar")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.ID
        assert tokens[0].value == "myVar"
    
    def test_identifier_with_numbers(self):
        lexer = Lexer("var123")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.ID
        assert tokens[0].value == "var123"
    
    def test_identifier_with_underscore(self):
        lexer = Lexer("_myVar")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.ID
        assert tokens[0].value == "_myVar"
    
    def test_underscore_only(self):
        lexer = Lexer("_")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.ID
    
    def test_identifier_not_keyword(self):
        """Identifiers starting with keywords should be IDs"""
        lexer = Lexer("integer floatValue printable")
        tokens = lexer.tokenize()
        assert all(t.type == TokenType.ID for t in tokens[:-1])


class TestNumbers:
    """Test number literal recognition"""
    
    def test_integer_zero(self):
        lexer = Lexer("0")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.INTNUM
        assert tokens[0].value == 0
    
    def test_integer_positive(self):
        lexer = Lexer("12345")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.INTNUM
        assert tokens[0].value == 12345
    
    def test_float_simple(self):
        lexer = Lexer("3.14")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.FLOATNUM
        assert tokens[0].value == 3.14
    
    def test_float_leading_zero(self):
        lexer = Lexer("0.5")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.FLOATNUM
        assert tokens[0].value == 0.5
    
    def test_float_large(self):
        lexer = Lexer("123.456")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.FLOATNUM
        assert tokens[0].value == 123.456


class TestOperators:
    """Test operator recognition"""
    
    def test_arithmetic_operators(self):
        lexer = Lexer("+ - * / %")
        tokens = lexer.tokenize()
        expected = [TokenType.PLUS, TokenType.MINUS, TokenType.MULTIPLY, 
                    TokenType.DIVIDE, TokenType.MODULO, TokenType.EOF]
        actual = [t.type for t in tokens]
        assert actual == expected
    
    def test_relational_operators(self):
        lexer = Lexer("< > <= >= == !=")
        tokens = lexer.tokenize()
        expected = [TokenType.LT, TokenType.GT, TokenType.LE, 
                    TokenType.GE, TokenType.EQ, TokenType.NE, TokenType.EOF]
        actual = [t.type for t in tokens]
        assert actual == expected
    
    def test_assignment_operator(self):
        lexer = Lexer("=")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.ASSIGN


class TestDelimiters:
    """Test delimiter recognition"""
    
    def test_parentheses(self):
        lexer = Lexer("()")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.LPAREN
        assert tokens[1].type == TokenType.RPAREN
    
    def test_semicolon(self):
        lexer = Lexer(";")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.SEMICOLON


class TestCompleteStatements:
    """Test tokenization of complete statements"""
    
    def test_declaration(self):
        lexer = Lexer("int x = 10;")
        tokens = lexer.tokenize()
        expected = [TokenType.INT, TokenType.ID, TokenType.ASSIGN, 
                    TokenType.INTNUM, TokenType.SEMICOLON, TokenType.EOF]
        actual = [t.type for t in tokens]
        assert actual == expected
    
    def test_print_statement(self):
        lexer = Lexer("print(x);")
        tokens = lexer.tokenize()
        expected = [TokenType.PRINT, TokenType.LPAREN, TokenType.ID, 
                    TokenType.RPAREN, TokenType.SEMICOLON, TokenType.EOF]
        actual = [t.type for t in tokens]
        assert actual == expected
    
    def test_if_statement(self):
        lexer = Lexer("if (x < y) then print(x);")
        tokens = lexer.tokenize()
        expected = [TokenType.IF, TokenType.LPAREN, TokenType.ID, 
                    TokenType.LT, TokenType.ID, TokenType.RPAREN,
                    TokenType.THEN, TokenType.PRINT, TokenType.LPAREN,
                    TokenType.ID, TokenType.RPAREN, TokenType.SEMICOLON,
                    TokenType.EOF]
        actual = [t.type for t in tokens]
        assert actual == expected
    
    def test_complex_expression(self):
        lexer = Lexer("x + y * 2 - z / 3")
        tokens = lexer.tokenize()
        expected = [TokenType.ID, TokenType.PLUS, TokenType.ID, 
                    TokenType.MULTIPLY, TokenType.INTNUM, TokenType.MINUS,
                    TokenType.ID, TokenType.DIVIDE, TokenType.INTNUM, 
                    TokenType.EOF]
        actual = [t.type for t in tokens]
        assert actual == expected


class TestLineTracking:
    """Test line and column tracking"""
    
    def test_line_numbers(self):
        lexer = Lexer("int x = 10;\nfloat y = 20.5;")
        tokens = lexer.tokenize()
        # First line tokens
        assert tokens[0].line == 1  # int
        # Second line tokens
        float_token = [t for t in tokens if t.type == TokenType.FLOAT][0]
        assert float_token.line == 2


class TestSampleProgram:
    """Test complete sample programs"""
    
    def test_full_program(self):
        program = """
        int x = 10;
        float y = 20.5;
        int z = x + y * 2;
        print(z);
        if (x < y) then
            print(x);
        else
            print(y);
        """
        lexer = Lexer(program)
        tokens = lexer.tokenize()
        
        # Should successfully tokenize without errors
        error_tokens = [t for t in tokens if t.type == TokenType.ERROR]
        assert len(error_tokens) == 0
        
        # Should end with EOF
        assert tokens[-1].type == TokenType.EOF
        
        # Should have reasonable number of tokens
        assert len(tokens) > 30


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
