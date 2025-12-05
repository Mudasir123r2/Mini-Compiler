"""
Test Suite for SimpleCalc Semantic Analyzer
============================================
Tests for Phase 3 of the compiler - semantic analysis
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from lexicalanalyzer import Lexer
from syntaxanalyzer import Parser
from semanticanalyzer import SemanticAnalyzer, SymbolTable


class TestSymbolTable:
    """Test symbol table functionality"""
    
    def test_empty_symbol_table(self):
        st = SymbolTable()
        assert len(st.symbols) == 0
        assert st.current_scope() == 'global'
    
    def test_declare_variable(self):
        st = SymbolTable()
        result = st.declare("x", "int")
        assert result is True
        assert st.is_declared("x")
    
    def test_redeclare_variable(self):
        st = SymbolTable()
        st.declare("x", "int")
        result = st.declare("x", "float")
        assert result is False  # Should fail
    
    def test_lookup_variable(self):
        st = SymbolTable()
        st.declare("x", "int", line=5)
        info = st.lookup("x")
        assert info is not None
        assert info['type'] == 'int'
    
    def test_lookup_undeclared(self):
        st = SymbolTable()
        info = st.lookup("undeclared")
        assert info is None
    
    def test_get_type(self):
        st = SymbolTable()
        st.declare("x", "int")
        st.declare("y", "float")
        assert st.get_type("x") == "int"
        assert st.get_type("y") == "float"
        assert st.get_type("z") is None
    
    def test_scope_enter_exit(self):
        st = SymbolTable()
        assert st.current_scope() == 'global'
        
        st.enter_scope('if_then')
        assert st.current_scope() == 'if_then'
        
        st.exit_scope()
        assert st.current_scope() == 'global'


class TestSemanticAnalyzerBasics:
    """Test basic semantic analyzer functionality"""
    
    def test_empty_program(self):
        lexer = Lexer("")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        symbol_table, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
        assert len(symbol_table.symbols) == 0
    
    def test_single_declaration(self):
        lexer = Lexer("int x = 10;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        symbol_table, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
        assert symbol_table.is_declared("x")
        assert symbol_table.get_type("x") == "int"


class TestDeclarationChecks:
    """Test declaration-related semantic checks"""
    
    def test_int_declaration(self):
        lexer = Lexer("int x = 10;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
        assert st.get_type("x") == "int"
    
    def test_float_declaration(self):
        lexer = Lexer("float y = 3.14;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
        assert st.get_type("y") == "float"
    
    def test_multiple_declarations(self):
        lexer = Lexer("int x = 10; float y = 20.5; int z = 30;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
        assert st.is_declared("x")
        assert st.is_declared("y")
        assert st.is_declared("z")
    
    def test_redeclaration_error(self):
        lexer = Lexer("int x = 10; int x = 20;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) > 0
        assert any("already declared" in err.lower() for err in errors)


class TestAssignmentChecks:
    """Test assignment-related semantic checks"""
    
    def test_valid_assignment(self):
        lexer = Lexer("int x = 10; x = 20;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
    
    def test_undeclared_variable_assignment(self):
        lexer = Lexer("x = 10;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) > 0
        assert any("before declaration" in err.lower() or "undeclared" in err.lower() for err in errors)


class TestExpressionTypeChecking:
    """Test expression type checking"""
    
    def test_int_expression(self):
        lexer = Lexer("int x = 10 + 20;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
    
    def test_float_expression(self):
        lexer = Lexer("float x = 10.5 + 20.3;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
    
    def test_undeclared_in_expression(self):
        lexer = Lexer("int x = y + 10;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) > 0
        assert any("undeclared" in err.lower() for err in errors)
    
    def test_valid_variable_reference(self):
        lexer = Lexer("int y = 5; int x = y + 10;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0


class TestPrintStatementChecks:
    """Test print statement semantic checks"""
    
    def test_print_declared_variable(self):
        lexer = Lexer("int x = 10; print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
    
    def test_print_undeclared_variable(self):
        lexer = Lexer("print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) > 0
    
    def test_print_literal(self):
        lexer = Lexer("print(42);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0


class TestIfStatementChecks:
    """Test if statement semantic checks"""
    
    def test_if_valid_condition(self):
        lexer = Lexer("int x = 10; if (x < 20) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0
    
    def test_if_undeclared_in_condition(self):
        lexer = Lexer("if (x < 20) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) > 0
    
    def test_if_else(self):
        lexer = Lexer("int x = 10; int y = 20; if (x < y) then print(x); else print(y);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        assert len(errors) == 0


class TestComplexProgram:
    """Test semantic analysis of complete programs"""
    
    def test_valid_program(self):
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
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        # Should have warnings for type coercion but no errors
        # Note: type coercion generates warnings, not errors
        assert st.is_declared("x")
        assert st.is_declared("y")
        assert st.is_declared("z")
    
    def test_program_with_errors(self):
        program = """
        int x = 10;
        print(undeclared);
        y = 20;
        """
        lexer = Lexer(program)
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        st, errors = analyzer.analyze(ast)
        
        # Should have errors for undeclared variables
        assert len(errors) >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
