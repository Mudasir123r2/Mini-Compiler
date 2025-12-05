"""
Test Suite for SimpleCalc Code Generator
=========================================
Tests for Phase 4 of the compiler - intermediate code generation
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from lexicalanalyzer import Lexer
from syntaxanalyzer import Parser
from codegen import IntermediateCodeGenerator


class TestCodeGenBasics:
    """Test basic code generation functionality"""
    
    def test_empty_program(self):
        lexer = Lexer("")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert len(code) == 0
    
    def test_single_declaration(self):
        lexer = Lexer("int x = 10;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert len(code) == 1
        assert "x = 10" in code[0]


class TestDeclarationCodeGen:
    """Test code generation for declarations"""
    
    def test_int_literal(self):
        lexer = Lexer("int x = 42;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert "x = 42" in code[0]
    
    def test_float_literal(self):
        lexer = Lexer("float y = 3.14;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert "y = 3.14" in code[0]
    
    def test_simple_expression(self):
        lexer = Lexer("int z = x + 5;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should generate temp for expression
        assert any("t1" in line for line in code)
        assert any("z =" in line for line in code)


class TestAssignmentCodeGen:
    """Test code generation for assignments"""
    
    def test_simple_assignment(self):
        lexer = Lexer("x = 20;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert "x = 20" in code[0]
    
    def test_expression_assignment(self):
        lexer = Lexer("x = a + b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert len(code) >= 2
        assert any("+" in line for line in code)


class TestPrintCodeGen:
    """Test code generation for print statements"""
    
    def test_print_variable(self):
        lexer = Lexer("print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert "print x" in code[0]
    
    def test_print_literal(self):
        lexer = Lexer("print(42);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert "print 42" in code[0]
    
    def test_print_expression(self):
        lexer = Lexer("print(x + y);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should compute expression first, then print
        assert len(code) >= 2
        assert any("print" in line for line in code)


class TestIfCodeGen:
    """Test code generation for if statements"""
    
    def test_simple_if(self):
        lexer = Lexer("if (x < 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should have condition, ifFalse, goto, label
        assert any("ifFalse" in line for line in code)
        assert any("goto" in line for line in code)
        assert any("L" in line and ":" in line for line in code)
    
    def test_if_else(self):
        lexer = Lexer("if (x < y) then print(x); else print(y);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should have two labels
        labels = [line for line in code if ":" in line and "L" in line]
        assert len(labels) >= 2
        
        # Should have both print statements
        prints = [line for line in code if "print" in line]
        assert len(prints) == 2


class TestExpressionCodeGen:
    """Test code generation for expressions"""
    
    def test_addition(self):
        lexer = Lexer("int x = a + b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert any("+" in line for line in code)
    
    def test_subtraction(self):
        lexer = Lexer("int x = a - b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert any("-" in line for line in code)
    
    def test_multiplication(self):
        lexer = Lexer("int x = a * b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert any("*" in line for line in code)
    
    def test_division(self):
        lexer = Lexer("int x = a / b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert any("/" in line for line in code)
    
    def test_modulo(self):
        lexer = Lexer("int x = a % b;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert any("%" in line for line in code)
    
    def test_complex_expression(self):
        lexer = Lexer("int x = a + b * c;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should generate multiple temps
        temps = [line for line in code if "t" in line and "=" in line]
        assert len(temps) >= 2
    
    def test_parenthesized_expression(self):
        lexer = Lexer("int x = (a + b) * c;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should have addition before multiplication
        plus_idx = -1
        mult_idx = -1
        for i, line in enumerate(code):
            if "+" in line:
                plus_idx = i
            if "*" in line:
                mult_idx = i
        assert plus_idx < mult_idx


class TestRelationalCodeGen:
    """Test code generation for relational operators"""
    
    def test_less_than(self):
        lexer = Lexer("if (x < 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert any("<" in line for line in code)
    
    def test_comparison_in_expression(self):
        lexer = Lexer("if (a == b) then print(a);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        assert any("==" in line for line in code)


class TestTempVariables:
    """Test temporary variable generation"""
    
    def test_temp_counter_increment(self):
        lexer = Lexer("int x = a + b + c + d;")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should use multiple temps (t1, t2, t3)
        temps = set()
        for line in code:
            for i in range(1, 10):
                if f"t{i}" in line:
                    temps.add(f"t{i}")
        assert len(temps) >= 3


class TestLabelGeneration:
    """Test label generation"""
    
    def test_labels_in_if(self):
        lexer = Lexer("if (x < 10) then print(x);")
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should have at least 2 labels
        labels = [line for line in code if line.strip().endswith(":")]
        assert len(labels) >= 2
    
    def test_multiple_ifs(self):
        program = """
        if (x < 10) then print(x);
        if (y > 20) then print(y);
        """
        lexer = Lexer(program)
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should have labels for both ifs
        labels = [line for line in code if line.strip().endswith(":")]
        assert len(labels) >= 4


class TestCompleteProgram:
    """Test code generation for complete programs"""
    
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
        """
        lexer = Lexer(program)
        parser = Parser(lexer.tokenize())
        ast = parser.parse()
        
        codegen = IntermediateCodeGenerator()
        code = codegen.generate(ast)
        
        # Should have declarations
        assert any("x = 10" in line for line in code)
        assert any("y = 20.5" in line for line in code)
        
        # Should have expression computation
        assert any("*" in line for line in code)
        assert any("+" in line for line in code)
        
        # Should have print statements
        prints = [line for line in code if "print" in line]
        assert len(prints) >= 3
        
        # Should have control flow
        assert any("ifFalse" in line for line in code)
        assert any("goto" in line for line in code)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
