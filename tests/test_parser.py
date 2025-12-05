"""
Test Suite for SimpleCalc Syntax Analyzer
==========================================
Tests for Phase 2 of the compiler - parsing
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from lexicalanalyzer import Lexer
from syntaxanalyzer import (
    Parser, Program, Declaration, Assignment, PrintStmt, IfStmt,
    BinaryOp, Number, Identifier
)


class TestParserBasics:
    """Test basic parser functionality"""
    
    def test_empty_program(self):
        """Test parsing empty program"""
        lexer = Lexer("")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        assert isinstance(ast, Program)
        assert len(ast.statements) == 0
    
    def test_single_declaration(self):
        """Test parsing single declaration"""
        lexer = Lexer("int x = 10;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        assert len(ast.statements) == 1
        assert isinstance(ast.statements[0], Declaration)


class TestDeclarations:
    """Test declaration parsing"""
    
    def test_int_declaration(self):
        lexer = Lexer("int x = 10;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        decl = ast.statements[0]
        
        assert isinstance(decl, Declaration)
        assert decl.var_type == "int"
        assert decl.var_name == "x"
        assert isinstance(decl.expr, Number)
        assert decl.expr.value == 10
    
    def test_float_declaration(self):
        lexer = Lexer("float y = 3.14;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        decl = ast.statements[0]
        
        assert isinstance(decl, Declaration)
        assert decl.var_type == "float"
        assert decl.var_name == "y"
        assert isinstance(decl.expr, Number)
        assert decl.expr.value == 3.14
    
    def test_declaration_with_expression(self):
        lexer = Lexer("int z = x + 5;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        decl = ast.statements[0]
        
        assert isinstance(decl, Declaration)
        assert isinstance(decl.expr, BinaryOp)
        assert decl.expr.op == "+"


class TestAssignments:
    """Test assignment parsing"""
    
    def test_simple_assignment(self):
        lexer = Lexer("x = 20;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assert len(ast.statements) == 1
        assert isinstance(ast.statements[0], Assignment)
        assert ast.statements[0].var_name == "x"
    
    def test_assignment_with_expression(self):
        lexer = Lexer("x = a + b * c;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assign = ast.statements[0]
        assert isinstance(assign.expr, BinaryOp)


class TestPrintStatements:
    """Test print statement parsing"""
    
    def test_print_identifier(self):
        lexer = Lexer("print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assert len(ast.statements) == 1
        assert isinstance(ast.statements[0], PrintStmt)
        assert isinstance(ast.statements[0].expr, Identifier)
    
    def test_print_number(self):
        lexer = Lexer("print(42);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        stmt = ast.statements[0]
        assert isinstance(stmt.expr, Number)
        assert stmt.expr.value == 42
    
    def test_print_expression(self):
        lexer = Lexer("print(x + y);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        stmt = ast.statements[0]
        assert isinstance(stmt.expr, BinaryOp)


class TestIfStatements:
    """Test if statement parsing"""
    
    def test_simple_if(self):
        lexer = Lexer("if (x < 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assert len(ast.statements) == 1
        assert isinstance(ast.statements[0], IfStmt)
        assert ast.statements[0].else_stmt is None
    
    def test_if_else(self):
        lexer = Lexer("if (x < y) then print(x); else print(y);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        if_stmt = ast.statements[0]
        assert isinstance(if_stmt, IfStmt)
        assert if_stmt.else_stmt is not None
        assert isinstance(if_stmt.then_stmt, PrintStmt)
        assert isinstance(if_stmt.else_stmt, PrintStmt)
    
    def test_if_condition(self):
        lexer = Lexer("if (a == b) then print(a);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        if_stmt = ast.statements[0]
        assert isinstance(if_stmt.condition, BinaryOp)
        assert if_stmt.condition.op == "=="


class TestExpressions:
    """Test expression parsing"""
    
    def test_single_number(self):
        lexer = Lexer("int x = 42;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assert isinstance(ast.statements[0].expr, Number)
    
    def test_single_identifier(self):
        lexer = Lexer("x = y;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assert isinstance(ast.statements[0].expr, Identifier)
    
    def test_addition(self):
        lexer = Lexer("int x = a + b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        expr = ast.statements[0].expr
        assert isinstance(expr, BinaryOp)
        assert expr.op == "+"
    
    def test_subtraction(self):
        lexer = Lexer("int x = a - b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        expr = ast.statements[0].expr
        assert isinstance(expr, BinaryOp)
        assert expr.op == "-"
    
    def test_multiplication(self):
        lexer = Lexer("int x = a * b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        expr = ast.statements[0].expr
        assert isinstance(expr, BinaryOp)
        assert expr.op == "*"
    
    def test_division(self):
        lexer = Lexer("int x = a / b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        expr = ast.statements[0].expr
        assert isinstance(expr, BinaryOp)
        assert expr.op == "/"
    
    def test_modulo(self):
        lexer = Lexer("int x = a % b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        expr = ast.statements[0].expr
        assert isinstance(expr, BinaryOp)
        assert expr.op == "%"


class TestOperatorPrecedence:
    """Test operator precedence in parsing"""
    
    def test_mult_before_add(self):
        """Multiplication should have higher precedence than addition"""
        lexer = Lexer("int x = a + b * c;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        expr = ast.statements[0].expr
        # Should parse as: a + (b * c)
        assert isinstance(expr, BinaryOp)
        assert expr.op == "+"
        assert isinstance(expr.right, BinaryOp)
        assert expr.right.op == "*"
    
    def test_div_before_sub(self):
        """Division should have higher precedence than subtraction"""
        lexer = Lexer("int x = a - b / c;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        expr = ast.statements[0].expr
        # Should parse as: a - (b / c)
        assert isinstance(expr, BinaryOp)
        assert expr.op == "-"
        assert isinstance(expr.right, BinaryOp)
        assert expr.right.op == "/"
    
    def test_parentheses_override(self):
        """Parentheses should override precedence"""
        lexer = Lexer("int x = (a + b) * c;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        expr = ast.statements[0].expr
        # Should parse as: (a + b) * c
        assert isinstance(expr, BinaryOp)
        assert expr.op == "*"
        assert isinstance(expr.left, BinaryOp)
        assert expr.left.op == "+"


class TestRelationalOperators:
    """Test relational operator parsing"""
    
    def test_less_than(self):
        lexer = Lexer("if (x < 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        assert ast.statements[0].condition.op == "<"
    
    def test_greater_than(self):
        lexer = Lexer("if (x > 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        assert ast.statements[0].condition.op == ">"
    
    def test_less_equal(self):
        lexer = Lexer("if (x <= 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        assert ast.statements[0].condition.op == "<="
    
    def test_greater_equal(self):
        lexer = Lexer("if (x >= 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        assert ast.statements[0].condition.op == ">="
    
    def test_equal(self):
        lexer = Lexer("if (x == 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        assert ast.statements[0].condition.op == "=="
    
    def test_not_equal(self):
        lexer = Lexer("if (x != 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        assert ast.statements[0].condition.op == "!="


class TestMultipleStatements:
    """Test parsing multiple statements"""
    
    def test_two_declarations(self):
        lexer = Lexer("int x = 10; int y = 20;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assert len(ast.statements) == 2
        assert all(isinstance(s, Declaration) for s in ast.statements)
    
    def test_mixed_statements(self):
        program = """
        int x = 10;
        float y = 20.5;
        x = x + 1;
        print(x);
        """
        lexer = Lexer(program)
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assert len(ast.statements) == 4
        assert isinstance(ast.statements[0], Declaration)
        assert isinstance(ast.statements[1], Declaration)
        assert isinstance(ast.statements[2], Assignment)
        assert isinstance(ast.statements[3], PrintStmt)


class TestComplexProgram:
    """Test parsing complete programs"""
    
    def test_sample_program(self):
        program = """
        int x = 10;
        float y = 20.5;
        int z = x + y * 2;
        print(z);
        if (x < y) then
            print(x);
        else
            print(y);
        int result = (x + y) * (z - 5);
        print(result);
        """
        lexer = Lexer(program)
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        assert isinstance(ast, Program)
        assert len(ast.statements) == 7
        
        # Verify statement types
        assert isinstance(ast.statements[0], Declaration)
        assert isinstance(ast.statements[1], Declaration)
        assert isinstance(ast.statements[2], Declaration)
        assert isinstance(ast.statements[3], PrintStmt)
        assert isinstance(ast.statements[4], IfStmt)
        assert isinstance(ast.statements[5], Declaration)
        assert isinstance(ast.statements[6], PrintStmt)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
