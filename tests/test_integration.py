"""
Integration Tests for SimpleCalc Compiler
==========================================
End-to-end tests for the complete compilation pipeline
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from compiler import compile_program


class TestCompilerIntegration:
    """Test complete compiler pipeline"""
    
    def test_empty_program(self):
        result = compile_program("", verbose=False)
        assert result['success'] is True
        assert len(result['errors']) == 0
    
    def test_simple_declaration(self):
        result = compile_program("int x = 10;", verbose=False)
        assert result['success'] is True
        assert len(result['tokens']) > 0
        assert result['ast'] is not None
        assert result['symbol_table'] is not None
        assert len(result['tac_code']) > 0
    
    def test_multiple_declarations(self):
        program = """
        int x = 10;
        float y = 20.5;
        int z = 30;
        """
        result = compile_program(program, verbose=False)
        assert result['success'] is True
        assert result['symbol_table'].is_declared("x")
        assert result['symbol_table'].is_declared("y")
        assert result['symbol_table'].is_declared("z")
    
    def test_print_statement(self):
        program = """
        int x = 10;
        print(x);
        """
        result = compile_program(program, verbose=False)
        assert result['success'] is True
        assert any("print" in line for line in result['tac_code'])
    
    def test_if_statement(self):
        program = """
        int x = 10;
        int y = 20;
        if (x < y) then
            print(x);
        else
            print(y);
        """
        result = compile_program(program, verbose=False)
        assert result['success'] is True
        assert any("ifFalse" in line for line in result['tac_code'])
    
    def test_complex_expressions(self):
        program = """
        int a = 5;
        int b = 10;
        int c = (a + b) * 2;
        int d = c - a / b;
        print(d);
        """
        result = compile_program(program, verbose=False)
        assert result['success'] is True
        assert result['symbol_table'].is_declared("c")
        assert result['symbol_table'].is_declared("d")
    
    def test_sample_program(self):
        program = """
        // Sample SimpleCalc Program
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
        result = compile_program(program, verbose=False)
        
        # Check all phases completed
        assert len(result['tokens']) > 0
        assert result['ast'] is not None
        assert result['symbol_table'] is not None
        assert len(result['tac_code']) > 0
        
        # Check symbol table
        assert result['symbol_table'].is_declared("x")
        assert result['symbol_table'].is_declared("y")
        assert result['symbol_table'].is_declared("z")
        assert result['symbol_table'].is_declared("result")


class TestCompilerErrors:
    """Test error handling in compiler"""
    
    def test_undeclared_variable(self):
        program = """
        print(undeclared);
        """
        result = compile_program(program, verbose=False)
        assert len(result['errors']) > 0
    
    def test_redeclaration(self):
        program = """
        int x = 10;
        int x = 20;
        """
        result = compile_program(program, verbose=False)
        assert len(result['errors']) > 0
    
    def test_use_before_declare(self):
        program = """
        x = 10;
        """
        result = compile_program(program, verbose=False)
        assert len(result['errors']) > 0


class TestAllOperators:
    """Test all operators work correctly"""
    
    def test_arithmetic_operators(self):
        program = """
        int a = 10;
        int b = 3;
        int sum = a + b;
        int diff = a - b;
        int prod = a * b;
        int quot = a / b;
        int mod = a % b;
        print(sum);
        print(diff);
        print(prod);
        print(quot);
        print(mod);
        """
        result = compile_program(program, verbose=False)
        assert result['success'] is True
        assert "+" in str(result['tac_code'])
        assert "-" in str(result['tac_code'])
        assert "*" in str(result['tac_code'])
        assert "/" in str(result['tac_code'])
        assert "%" in str(result['tac_code'])
    
    def test_relational_operators(self):
        program = """
        int x = 10;
        int y = 20;
        if (x < y) then print(x);
        if (x > y) then print(x);
        if (x <= y) then print(x);
        if (x >= y) then print(x);
        if (x == y) then print(x);
        if (x != y) then print(x);
        """
        result = compile_program(program, verbose=False)
        assert result['success'] is True


class TestTypeHandling:
    """Test type handling"""
    
    def test_int_type(self):
        program = "int x = 10;"
        result = compile_program(program, verbose=False)
        assert result['symbol_table'].get_type("x") == "int"
    
    def test_float_type(self):
        program = "float y = 3.14;"
        result = compile_program(program, verbose=False)
        assert result['symbol_table'].get_type("y") == "float"
    
    def test_mixed_types(self):
        program = """
        int x = 10;
        float y = 20.5;
        float z = x + y;
        """
        result = compile_program(program, verbose=False)
        assert result['symbol_table'].get_type("x") == "int"
        assert result['symbol_table'].get_type("y") == "float"
        assert result['symbol_table'].get_type("z") == "float"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
