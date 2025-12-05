"""
SimpleCalc Mini Compiler
=========================
A complete educational compiler implementation demonstrating all phases:
1. Lexical Analysis (Tokenization)
2. Syntax Analysis (Parsing)
3. Semantic Analysis (Type Checking)
4. Intermediate Code Generation (Three-Address Code)

Author: Compiler Construction Course
Version: 1.0.0
"""

import sys
import os

# Add src directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# For AST tree visualization
try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

from lexicalanalyzer import Lexer, Token, TokenType
from syntaxanalyzer import Parser, Program, Declaration, Assignment, PrintStmt, IfStmt, BinaryOp, Identifier, Number
from semanticanalyzer import SemanticAnalyzer, SymbolTable
from codegen import IntermediateCodeGenerator


class CompilationError(Exception):
    """Custom exception for compilation errors"""
    def __init__(self, phase: str, message: str, line: int = None):
        self.phase = phase
        self.message = message
        self.line = line
        super().__init__(f"{phase} Error: {message}" + (f" at line {line}" if line else ""))


def compile_program(source_code: str, verbose: bool = True) -> dict:
    """
    Main compiler function that orchestrates all compilation phases.
    
    Args:
        source_code: The SimpleCalc source code to compile
        verbose: If True, prints detailed output for each phase
        
    Returns:
        A dictionary containing compilation results:
        - success: bool indicating if compilation succeeded
        - tokens: list of tokens from lexical analysis
        - ast: Abstract Syntax Tree from parsing
        - symbol_table: Symbol table from semantic analysis
        - tac_code: Three-Address Code from code generation
        - errors: list of any errors encountered
    """
    results = {
        'success': True,
        'tokens': [],
        'ast': None,
        'symbol_table': None,
        'tac_code': [],
        'errors': []
    }
    
    if verbose:
        print("=" * 70)
        print("MINI COMPILER - SimpleCalc Language")
        print("=" * 70)
    
    try:
        # ====================================================================
        # Phase 1: Lexical Analysis
        # ====================================================================
        if verbose:
            print("\n[PHASE 1: LEXICAL ANALYSIS]")
            print("-" * 70)
        
        lexer = Lexer(source_code)
        tokens = lexer.tokenize()
        results['tokens'] = tokens
        
        if verbose:
            print("Tokens Generated:")
            for token in tokens:
                if token.type != TokenType.EOF:
                    print(f"  {token}")
            print(f"\nTotal tokens: {len(tokens) - 1} (excluding EOF)")
        
        # Check for lexical errors
        error_tokens = [t for t in tokens if t.type == TokenType.ERROR]
        if error_tokens:
            for err in error_tokens:
                results['errors'].append(f"Lexical Error at line {err.line}: {err.value}")
            if verbose:
                print(f"\n⚠ Found {len(error_tokens)} lexical error(s)")
        
        # ====================================================================
        # Phase 2: Syntax Analysis
        # ====================================================================
        if verbose:
            print("\n[PHASE 2: SYNTAX ANALYSIS]")
            print("-" * 70)
        
        parser = Parser(tokens)
        ast = parser.parse()
        results['ast'] = ast
        
        if verbose:
            print("Abstract Syntax Tree generated successfully!")
            print(f"Number of statements: {len(ast.statements)}")
            print("\nAST Structure:")
            _print_ast(ast, indent=2)
            
            # Generate AST tree image
            print("\n  Generating AST tree visualization...")
            output_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            output_path = os.path.join(output_dir, "ast_tree.png")
            result_path = _generate_ast_image(ast, output_path)
            if result_path:
                print(f"  ✓ AST tree image saved to: {result_path}")
                results['ast_image'] = result_path
        
        # ====================================================================
        # Phase 3: Semantic Analysis
        # ====================================================================
        if verbose:
            print("\n[PHASE 3: SEMANTIC ANALYSIS]")
            print("-" * 70)
        
        semantic_analyzer = SemanticAnalyzer()
        symbol_table, semantic_errors = semantic_analyzer.analyze(ast)
        results['symbol_table'] = symbol_table
        
        if semantic_errors:
            results['errors'].extend(semantic_errors)
            if verbose:
                print(f"⚠ Found {len(semantic_errors)} semantic error(s):")
                for err in semantic_errors:
                    print(f"  - {err}")
        
        if verbose:
            print("\nSymbol Table:")
            print(f"  {'Name':<15} {'Type':<10} {'Scope':<10} {'Initialized':<12}")
            print(f"  {'-'*15} {'-'*10} {'-'*10} {'-'*12}")
            for name, info in symbol_table.symbols.items():
                print(f"  {name:<15} {info['type']:<10} {info.get('scope', 'global'):<10} {str(info.get('initialized', True)):<12}")
        
        # ====================================================================
        # Phase 4: Intermediate Code Generation
        # ====================================================================
        if verbose:
            print("\n[PHASE 4: INTERMEDIATE CODE GENERATION]")
            print("-" * 70)
        
        code_gen = IntermediateCodeGenerator()
        tac_code = code_gen.generate(ast)
        results['tac_code'] = tac_code
        
        if verbose:
            print("Three-Address Code (TAC):")
            for i, instruction in enumerate(tac_code, 1):
                print(f"  {i:3d}. {instruction}")
        
        # ====================================================================
        # Compilation Summary
        # ====================================================================
        if verbose:
            print("\n" + "=" * 70)
            if results['errors']:
                print(f"COMPILATION COMPLETED WITH {len(results['errors'])} ERROR(S)")
                results['success'] = False
            else:
                print("COMPILATION SUCCESSFUL")
            print("=" * 70)
        
    except Exception as e:
        results['success'] = False
        results['errors'].append(str(e))
        if verbose:
            print(f"\n❌ Compilation failed: {e}")
    
    return results


def _print_ast(node, indent=0):
    """Helper function to print AST structure"""
    prefix = "  " * indent
    
    if isinstance(node, Program):
        print(f"{prefix}Program")
        for stmt in node.statements:
            _print_ast(stmt, indent + 1)
    elif isinstance(node, Declaration):
        print(f"{prefix}Declaration: {node.var_type} {node.var_name}")
        _print_ast(node.expr, indent + 1)
    elif isinstance(node, Assignment):
        print(f"{prefix}Assignment: {node.var_name}")
        _print_ast(node.expr, indent + 1)
    elif isinstance(node, PrintStmt):
        print(f"{prefix}PrintStmt")
        _print_ast(node.expr, indent + 1)
    elif isinstance(node, IfStmt):
        print(f"{prefix}IfStmt")
        print(f"{prefix}  Condition:")
        _print_ast(node.condition, indent + 2)
        print(f"{prefix}  Then:")
        _print_ast(node.then_stmt, indent + 2)
        if node.else_stmt:
            print(f"{prefix}  Else:")
            _print_ast(node.else_stmt, indent + 2)
    elif isinstance(node, BinaryOp):
        print(f"{prefix}BinaryOp: {node.op}")
        _print_ast(node.left, indent + 1)
        _print_ast(node.right, indent + 1)
    elif isinstance(node, Number):
        print(f"{prefix}Number: {node.value} ({node.num_type})")
    elif isinstance(node, Identifier):
        print(f"{prefix}Identifier: {node.name}")


def _generate_ast_image(ast, output_path="ast_tree.png"):
    """
    Generate a visual tree image of the AST using matplotlib.
    Saves the image to the specified path.
    """
    if not HAS_MATPLOTLIB:
        print("  ⚠ matplotlib not installed. Skipping tree image generation.")
        print("  Run: pip install matplotlib")
        return None
    
    # Build tree structure
    nodes = []  # List of (id, label, color)
    edges = []  # List of (parent_id, child_id)
    node_counter = [0]  # Use list to allow mutation in nested function
    
    def get_node_info(node):
        """Get label and color for a node"""
        if isinstance(node, Program):
            return "Program", "#4CAF50"  # Green
        elif isinstance(node, Declaration):
            return f"Decl\n{node.var_type} {node.var_name}", "#2196F3"  # Blue
        elif isinstance(node, Assignment):
            return f"Assign\n{node.var_name}", "#03A9F4"  # Light Blue
        elif isinstance(node, PrintStmt):
            return "Print", "#9C27B0"  # Purple
        elif isinstance(node, IfStmt):
            return "If-Else", "#FF9800"  # Orange
        elif isinstance(node, BinaryOp):
            return f"Op\n{node.op}", "#F44336"  # Red
        elif isinstance(node, Number):
            return f"{node.value}\n({node.num_type})", "#8BC34A"  # Light Green
        elif isinstance(node, Identifier):
            return f"ID\n{node.name}", "#00BCD4"  # Cyan
        else:
            return str(type(node).__name__), "#9E9E9E"  # Gray
    
    def build_tree(node, parent_id=None):
        """Recursively build the tree structure"""
        current_id = node_counter[0]
        node_counter[0] += 1
        
        label, color = get_node_info(node)
        nodes.append((current_id, label, color))
        
        if parent_id is not None:
            edges.append((parent_id, current_id))
        
        # Process children based on node type
        if isinstance(node, Program):
            for stmt in node.statements:
                build_tree(stmt, current_id)
        elif isinstance(node, Declaration):
            build_tree(node.expr, current_id)
        elif isinstance(node, Assignment):
            build_tree(node.expr, current_id)
        elif isinstance(node, PrintStmt):
            build_tree(node.expr, current_id)
        elif isinstance(node, IfStmt):
            build_tree(node.condition, current_id)
            build_tree(node.then_stmt, current_id)
            if node.else_stmt:
                build_tree(node.else_stmt, current_id)
        elif isinstance(node, BinaryOp):
            build_tree(node.left, current_id)
            build_tree(node.right, current_id)
        
        return current_id
    
    # Build the tree
    build_tree(ast)
    
    # Calculate tree layout
    def calculate_layout(nodes, edges):
        """Calculate x, y positions for each node in tree layout"""
        # Build adjacency list
        children = {i: [] for i in range(len(nodes))}
        for parent, child in edges:
            children[parent].append(child)
        
        positions = {}
        x_offset = [0]  # Track x position
        
        def calculate_subtree_width(node_id):
            """Calculate the width of a subtree"""
            if not children[node_id]:
                return 1
            return sum(calculate_subtree_width(c) for c in children[node_id])
        
        def position_node(node_id, depth, x_start):
            """Position a node and its children"""
            if not children[node_id]:
                positions[node_id] = (x_start + 0.5, -depth)
                return 1
            
            total_width = 0
            child_positions = []
            current_x = x_start
            
            for child_id in children[node_id]:
                width = position_node(child_id, depth + 1, current_x)
                child_positions.append(positions[child_id][0])
                current_x += width
                total_width += width
            
            # Parent is centered above children
            x_pos = sum(child_positions) / len(child_positions)
            positions[node_id] = (x_pos, -depth)
            
            return total_width
        
        position_node(0, 0, 0)
        return positions
    
    positions = calculate_layout(nodes, edges)
    
    # Create the figure
    fig, ax = plt.subplots(1, 1, figsize=(max(14, len(nodes) * 1.5), max(10, len(nodes) * 0.5)))
    ax.set_aspect('equal')
    
    # Draw edges first (so they're behind nodes)
    for parent_id, child_id in edges:
        x1, y1 = positions[parent_id]
        x2, y2 = positions[child_id]
        ax.plot([x1, x2], [y1, y2], 'k-', linewidth=1.5, zorder=1)
    
    # Draw nodes
    for node_id, label, color in nodes:
        x, y = positions[node_id]
        
        # Draw circle/ellipse for node
        circle = plt.Circle((x, y), 0.35, color=color, ec='black', linewidth=2, zorder=2)
        ax.add_patch(circle)
        
        # Add label
        ax.text(x, y, label, ha='center', va='center', fontsize=8, 
                fontweight='bold', color='white', zorder=3)
    
    # Set axis properties
    all_x = [pos[0] for pos in positions.values()]
    all_y = [pos[1] for pos in positions.values()]
    
    ax.set_xlim(min(all_x) - 1, max(all_x) + 1)
    ax.set_ylim(min(all_y) - 1, max(all_y) + 1)
    ax.axis('off')
    
    # Add title
    ax.set_title('Abstract Syntax Tree (AST) - Syntax Analysis Phase', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Add legend
    legend_elements = [
        mpatches.Patch(color='#4CAF50', label='Program'),
        mpatches.Patch(color='#2196F3', label='Declaration'),
        mpatches.Patch(color='#9C27B0', label='Print Statement'),
        mpatches.Patch(color='#FF9800', label='If-Else'),
        mpatches.Patch(color='#F44336', label='Binary Operation'),
        mpatches.Patch(color='#8BC34A', label='Number'),
        mpatches.Patch(color='#00BCD4', label='Identifier'),
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=8)
    
    # Save the figure
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    plt.close()
    
    return output_path


def run_interactive_mode():
    """Run the compiler in interactive mode"""
    print("\n" + "=" * 70)
    print("SIMPLECALC INTERACTIVE COMPILER")
    print("=" * 70)
    print("Enter your SimpleCalc program (type 'END' on a new line to compile):")
    print("Type 'QUIT' to exit")
    print("-" * 70)
    
    while True:
        lines = []
        print("\n>>> ", end="")
        
        while True:
            try:
                line = input()
                if line.strip().upper() == 'END':
                    break
                if line.strip().upper() == 'QUIT':
                    print("\nGoodbye!")
                    return
                lines.append(line)
            except EOFError:
                return
        
        if lines:
            user_program = '\n'.join(lines)
            print("\n")
            compile_program(user_program)


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    # Sample program demonstrating all features
    sample_program = """
    // Sample SimpleCalc Program
    // Demonstrates variables, expressions, and control flow
    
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
    
    // Test more operators
    int a = 15 % 4;
    print(a);
    
    // Nested expressions
    float complex = (x + y) / (z - a) * 2;
    print(complex);
    """
    
    # Run with sample program
    compile_program(sample_program)
    
    # Ask if user wants interactive mode
    print("\n\nWould you like to enter interactive mode? (y/n): ", end="")
    try:
        response = input().strip().lower()
        if response == 'y':
            run_interactive_mode()
    except EOFError:
        pass
