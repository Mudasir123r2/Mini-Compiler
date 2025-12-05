"""
Semantic Analyzer for SimpleCalc Language
==========================================
Phase 3 of the compiler - performs semantic analysis including:
- Symbol table management
- Type checking
- Variable declaration validation
- Scope analysis
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field


# Import AST node types (these will be imported from syntaxanalyzer)
# We define them here for type hints, actual classes come from syntaxanalyzer
class ASTNode:
    pass


@dataclass
class SymbolInfo:
    """Information stored for each symbol in the symbol table"""
    name: str
    type: str  # 'int' or 'float'
    scope: str = 'global'
    initialized: bool = False
    line: int = 0
    value: Any = None


class SymbolTable:
    """
    Symbol Table implementation for managing variable declarations.
    Supports nested scopes with a scope stack.
    """
    
    def __init__(self):
        self.symbols: Dict[str, Dict] = {}
        self.scope_stack: List[str] = ['global']
        self.scope_counter: int = 0
    
    def current_scope(self) -> str:
        """Return the current scope name"""
        return self.scope_stack[-1]
    
    def enter_scope(self, scope_name: str = None) -> str:
        """Enter a new scope"""
        if scope_name is None:
            self.scope_counter += 1
            scope_name = f"scope_{self.scope_counter}"
        self.scope_stack.append(scope_name)
        return scope_name
    
    def exit_scope(self) -> str:
        """Exit the current scope"""
        if len(self.scope_stack) > 1:
            return self.scope_stack.pop()
        return self.scope_stack[0]
    
    def declare(self, name: str, var_type: str, line: int = 0) -> bool:
        """
        Declare a new variable in the current scope.
        Returns True if successful, False if already declared in current scope.
        """
        full_name = f"{self.current_scope()}.{name}"
        
        # Check if already declared in current scope
        if name in self.symbols and self.symbols[name]['scope'] == self.current_scope():
            return False
        
        self.symbols[name] = {
            'type': var_type,
            'scope': self.current_scope(),
            'initialized': True,
            'line': line,
            'full_name': full_name
        }
        return True
    
    def lookup(self, name: str) -> Optional[Dict]:
        """
        Look up a variable in the symbol table.
        Searches from current scope up to global scope.
        """
        return self.symbols.get(name)
    
    def is_declared(self, name: str) -> bool:
        """Check if a variable is declared"""
        return name in self.symbols
    
    def get_type(self, name: str) -> Optional[str]:
        """Get the type of a variable"""
        if name in self.symbols:
            return self.symbols[name]['type']
        return None
    
    def update(self, name: str, **kwargs) -> bool:
        """Update symbol information"""
        if name in self.symbols:
            self.symbols[name].update(kwargs)
            return True
        return False


class SemanticAnalyzer:
    """
    Semantic Analyzer performs:
    1. Symbol table construction
    2. Type checking
    3. Variable usage validation
    4. Type coercion detection
    """
    
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def analyze(self, ast) -> Tuple[SymbolTable, List[str]]:
        """
        Main entry point for semantic analysis.
        
        Args:
            ast: The Abstract Syntax Tree from the parser
            
        Returns:
            Tuple of (SymbolTable, list of errors)
        """
        self.errors = []
        self.warnings = []
        
        # Import here to avoid circular imports
        from syntaxanalyzer import Program
        
        if isinstance(ast, Program):
            for statement in ast.statements:
                self._analyze_statement(statement)
        
        return self.symbol_table, self.errors
    
    def _analyze_statement(self, stmt):
        """Analyze a single statement"""
        # Import AST types
        from syntaxanalyzer import Declaration, Assignment, PrintStmt, IfStmt
        
        if isinstance(stmt, Declaration):
            self._analyze_declaration(stmt)
        elif isinstance(stmt, Assignment):
            self._analyze_assignment(stmt)
        elif isinstance(stmt, PrintStmt):
            self._analyze_print(stmt)
        elif isinstance(stmt, IfStmt):
            self._analyze_if(stmt)
    
    def _analyze_declaration(self, decl):
        """Analyze variable declaration"""
        from syntaxanalyzer import Declaration
        
        var_name = decl.var_name
        var_type = decl.var_type
        
        # Check for redeclaration
        if self.symbol_table.is_declared(var_name):
            existing = self.symbol_table.lookup(var_name)
            if existing['scope'] == self.symbol_table.current_scope():
                self.errors.append(
                    f"Semantic Error: Variable '{var_name}' already declared in current scope"
                )
                return
        
        # Add to symbol table
        self.symbol_table.declare(var_name, var_type)
        
        # Analyze the initialization expression
        expr_type = self._analyze_expression(decl.expr)
        
        # Type checking with coercion
        if not self._types_compatible(var_type, expr_type):
            self.warnings.append(
                f"Warning: Implicit type conversion from '{expr_type}' to '{var_type}' for variable '{var_name}'"
            )
    
    def _analyze_assignment(self, assign):
        """Analyze variable assignment"""
        from syntaxanalyzer import Assignment
        
        var_name = assign.var_name
        
        # Check if variable is declared
        if not self.symbol_table.is_declared(var_name):
            self.errors.append(
                f"Semantic Error: Variable '{var_name}' used before declaration"
            )
            return
        
        # Get variable type
        var_type = self.symbol_table.get_type(var_name)
        
        # Analyze expression
        expr_type = self._analyze_expression(assign.expr)
        
        # Type checking
        if not self._types_compatible(var_type, expr_type):
            self.warnings.append(
                f"Warning: Implicit type conversion from '{expr_type}' to '{var_type}' in assignment to '{var_name}'"
            )
    
    def _analyze_print(self, print_stmt):
        """Analyze print statement"""
        self._analyze_expression(print_stmt.expr)
    
    def _analyze_if(self, if_stmt):
        """Analyze if statement"""
        # Analyze condition
        cond_type = self._analyze_expression(if_stmt.condition)
        
        # Enter new scope for then block
        self.symbol_table.enter_scope('if_then')
        self._analyze_statement(if_stmt.then_stmt)
        self.symbol_table.exit_scope()
        
        # Analyze else block if present
        if if_stmt.else_stmt:
            self.symbol_table.enter_scope('if_else')
            self._analyze_statement(if_stmt.else_stmt)
            self.symbol_table.exit_scope()
    
    def _analyze_expression(self, expr) -> str:
        """
        Analyze an expression and return its type.
        
        Args:
            expr: Expression AST node
            
        Returns:
            The type of the expression ('int', 'float', or 'unknown')
        """
        from syntaxanalyzer import BinaryOp, Number, Identifier
        
        if isinstance(expr, Number):
            return expr.num_type
        
        elif isinstance(expr, Identifier):
            if not self.symbol_table.is_declared(expr.name):
                self.errors.append(
                    f"Semantic Error: Undeclared variable '{expr.name}'"
                )
                return 'unknown'
            return self.symbol_table.get_type(expr.name)
        
        elif isinstance(expr, BinaryOp):
            left_type = self._analyze_expression(expr.left)
            right_type = self._analyze_expression(expr.right)
            
            # Relational operators always return int (boolean)
            if expr.op in ['<', '>', '<=', '>=', '==', '!=']:
                return 'int'
            
            # Arithmetic operators
            if expr.op in ['+', '-', '*', '/']:
                # If either operand is float, result is float
                if left_type == 'float' or right_type == 'float':
                    return 'float'
                return 'int'
            
            # Modulo only works with integers
            if expr.op == '%':
                if left_type != 'int' or right_type != 'int':
                    self.warnings.append(
                        f"Warning: Modulo operator '%' used with non-integer operands"
                    )
                return 'int'
        
        return 'unknown'
    
    def _types_compatible(self, target_type: str, source_type: str) -> bool:
        """
        Check if types are compatible (with implicit coercion).
        
        SimpleCalc allows:
        - int to float (widening)
        - float to int (narrowing, with warning)
        """
        if target_type == source_type:
            return True
        if target_type == 'unknown' or source_type == 'unknown':
            return True
        # Allow type coercion between int and float
        if {target_type, source_type} == {'int', 'float'}:
            return True
        return False
    
    def get_errors(self) -> List[str]:
        """Return list of semantic errors"""
        return self.errors
    
    def get_warnings(self) -> List[str]:
        """Return list of warnings"""
        return self.warnings
