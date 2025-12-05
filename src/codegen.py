"""
Intermediate Code Generator for SimpleCalc Language
====================================================
Phase 4 of the compiler - generates Three-Address Code (TAC)
from the Abstract Syntax Tree.

Three-Address Code Format:
- Assignment: result = operand1 op operand2
- Copy: result = operand
- Conditional jump: if condition goto label
- Unconditional jump: goto label
- Label: label:
- Print: print operand
"""

from typing import List
from syntaxanalyzer import (
    Program, Declaration, Assignment, PrintStmt, IfStmt,
    BinaryOp, Number, Identifier, ASTNode
)


class IntermediateCodeGenerator:
    """
    Generates Three-Address Code (TAC) from an AST.
    
    TAC is an intermediate representation where each instruction
    has at most three operands and one operator.
    """
    
    def __init__(self):
        self.code: List[str] = []
        self.temp_count: int = 0
        self.label_count: int = 0
    
    def generate(self, ast: Program) -> List[str]:
        """Generate three-address code"""
        for stmt in ast.statements:
            self._gen_statement(stmt)
        return self.code
    
    def _new_temp(self) -> str:
        """Generate new temporary variable"""
        self.temp_count += 1
        return f"t{self.temp_count}"
    
    def _new_label(self) -> str:
        """Generate new label"""
        self.label_count += 1
        return f"L{self.label_count}"
    
    def _gen_statement(self, stmt: ASTNode):
        if isinstance(stmt, Declaration):
            temp = self._gen_expr(stmt.expr)
            self.code.append(f"{stmt.var_name} = {temp}")
        
        elif isinstance(stmt, Assignment):
            temp = self._gen_expr(stmt.expr)
            self.code.append(f"{stmt.var_name} = {temp}")
        
        elif isinstance(stmt, PrintStmt):
            temp = self._gen_expr(stmt.expr)
            self.code.append(f"print {temp}")
        
        elif isinstance(stmt, IfStmt):
            # Generate condition
            cond_temp = self._gen_expr(stmt.condition)
            label_else = self._new_label()
            label_end = self._new_label()
            
            # if not condition goto else
            self.code.append(f"ifFalse {cond_temp} goto {label_else}")
            
            # then block
            self._gen_statement(stmt.then_stmt)
            self.code.append(f"goto {label_end}")
            
            # else block
            self.code.append(f"{label_else}:")
            if stmt.else_stmt:
                self._gen_statement(stmt.else_stmt)
            
            self.code.append(f"{label_end}:")
    
    def _gen_expr(self, expr: ASTNode) -> str:
        """Generate code for expression and return result temp"""
        if isinstance(expr, Number):
            return str(expr.value)
        
        elif isinstance(expr, Identifier):
            return expr.name
        
        elif isinstance(expr, BinaryOp):
            left = self._gen_expr(expr.left)
            right = self._gen_expr(expr.right)
            temp = self._new_temp()
            self.code.append(f"{temp} = {left} {expr.op} {right}")
            return temp
        
        return "0"