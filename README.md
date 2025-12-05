# SimpleCalc Mini Compiler

A complete educational compiler implementation for the **SimpleCalc** programming language, demonstrating all major compilation phases.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Compiler Phases](#compiler-phases)
- [Language Specification](#language-specification)
- [Testing](#testing)
- [Documentation](#documentation)

## 🎯 Overview

SimpleCalc is a minimal programming language designed for educational purposes in compiler construction courses. This project implements a complete compiler with four phases:

1. **Lexical Analysis** - Tokenization of source code
2. **Syntax Analysis** - Parsing and AST generation
3. **Semantic Analysis** - Type checking and symbol table management
4. **Intermediate Code Generation** - Three-Address Code (TAC) generation

## ✨ Features

- **Variable declarations** with `int` and `float` types
- **Arithmetic expressions** with proper operator precedence
- **Relational operators** for comparisons
- **Print statements** for output
- **If-else control flow** with proper scope handling
- **Comments** (single-line `//` and multi-line `/* */`)
- **Comprehensive error reporting** with line numbers
- **Symbol table** with scope management
- **Three-Address Code** generation for intermediate representation

## 📁 Project Structure

```
Compiler Construction/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── compiler.py           # Main compiler orchestrator
│   ├── lexicalanalyzer.py    # Phase 1: Lexical analysis
│   ├── syntaxanalyzer.py     # Phase 2: Syntax analysis (Parser)
│   ├── semanticanalyzer.py   # Phase 3: Semantic analysis
│   └── codegen.py            # Phase 4: Code generation
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Pytest configuration
│   ├── test_lexer.py         # Lexer tests
│   ├── test_parser.py        # Parser tests
│   ├── test_semantic.py      # Semantic analyzer tests
│   ├── test_codegen.py       # Code generator tests
│   └── test_integration.py   # End-to-end tests
├── docs/
│   ├── grammar.md            # Grammar specification
│   └── language_spec.md      # Language documentation
├── samples/
│   └── *.sc                  # Sample programs
├── requirements.txt          # Dependencies
├── pyproject.toml           # Project configuration (for uv)
└── README.md                # This file
```

## 🚀 Installation

### Using uv (Recommended)

```bash
# Install uv if you haven't
pip install uv

# Create virtual environment and install dependencies
uv venv
uv pip install -r requirements.txt

# For development dependencies
uv pip install -e ".[dev]"
```

### Using pip

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

## 💻 Usage

### Running the Compiler

```bash
cd src
python compiler.py
```

This will:
1. Compile a sample program demonstrating all features
2. Display tokens, AST, symbol table, and generated code
3. Offer interactive mode for custom programs

### Interactive Mode

```
>>> int x = 10;
>>> float y = 20.5;
>>> print(x + y);
>>> END
```

Type `END` to compile your program, `QUIT` to exit.

### Programmatic Usage

```python
from compiler import compile_program

source = """
int x = 10;
float y = 20.5;
print(x + y);
"""

result = compile_program(source, verbose=True)

# Access results
print(result['tokens'])      # List of tokens
print(result['ast'])         # Abstract Syntax Tree
print(result['symbol_table']) # Symbol table
print(result['tac_code'])    # Three-Address Code
print(result['errors'])      # Any errors
```

## 🔧 Compiler Phases

### Phase 1: Lexical Analysis (`lexicalanalyzer.py`)

Converts source code into tokens:

```
Input:  "int x = 10;"
Output: [INT, ID(x), ASSIGN, INTNUM(10), SEMICOLON, EOF]
```

**Features:**
- Keyword recognition
- Identifier and literal parsing
- Operator tokenization
- Comment handling
- Line/column tracking for errors

### Phase 2: Syntax Analysis (`syntaxanalyzer.py`)

Parses tokens into an Abstract Syntax Tree:

```
Input:  [INT, ID(x), ASSIGN, INTNUM(10), SEMICOLON]
Output: Declaration(type='int', name='x', expr=Number(10))
```

**Features:**
- Recursive descent parsing
- LL(1) grammar implementation
- Left recursion elimination
- Operator precedence handling

### Phase 3: Semantic Analysis (`semanticanalyzer.py`)

Performs type checking and builds symbol table:

```
Input:  AST
Output: Symbol Table + Type-checked AST
```

**Features:**
- Symbol table with scope management
- Variable declaration tracking
- Type compatibility checking
- Undeclared variable detection
- Redeclaration detection

### Phase 4: Code Generation (`codegen.py`)

Generates Three-Address Code:

```
Input:  int z = x + y * 2;
Output: t1 = y * 2
        t2 = x + t1
        z = t2
```

**Features:**
- Temporary variable generation
- Label generation for control flow
- Expression flattening
- Conditional jump generation

## 📖 Language Specification

### Keywords
`int`, `float`, `print`, `if`, `else`, `then`

### Operators
- Arithmetic: `+`, `-`, `*`, `/`, `%`
- Relational: `<`, `>`, `<=`, `>=`, `==`, `!=`
- Assignment: `=`

### Sample Program

```c
// Variable declarations
int x = 10;
float y = 20.5;

// Expression with precedence
int z = x + y * 2;

// Output
print(z);

// Control flow
if (x < y) then
    print(x);
else
    print(y);
```

## 🧪 Testing

### Run All Tests

```bash
# Using pytest
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

### Run Specific Test Files

```bash
pytest tests/test_lexer.py -v      # Lexer tests
pytest tests/test_parser.py -v     # Parser tests
pytest tests/test_semantic.py -v   # Semantic tests
pytest tests/test_codegen.py -v    # CodeGen tests
pytest tests/test_integration.py -v # Integration tests
```

### Test Categories

| Test File | Phase | Tests |
|-----------|-------|-------|
| `test_lexer.py` | 1 | Token recognition, keywords, operators |
| `test_parser.py` | 2 | AST generation, precedence, statements |
| `test_semantic.py` | 3 | Symbol table, type checking, errors |
| `test_codegen.py` | 4 | TAC generation, temps, labels |
| `test_integration.py` | All | Complete compilation pipeline |

## 📚 Documentation

- **[Language Specification](docs/language_spec.md)** - Complete language reference
- **[Grammar Specification](docs/grammar.md)** - Formal grammar with FIRST/FOLLOW sets

## 🔍 Example Output

```
======================================================================
MINI COMPILER - SimpleCalc Language
======================================================================

[PHASE 1: LEXICAL ANALYSIS]
----------------------------------------------------------------------
Tokens Generated:
  Token(INT, int, Line 1)
  Token(ID, x, Line 1)
  Token(ASSIGN, =, Line 1)
  Token(INTNUM, 10, Line 1)
  Token(SEMICOLON, ;, Line 1)

[PHASE 2: SYNTAX ANALYSIS]
----------------------------------------------------------------------
Abstract Syntax Tree generated successfully!
Number of statements: 1

[PHASE 3: SEMANTIC ANALYSIS]
----------------------------------------------------------------------
Symbol Table:
  Name            Type       Scope      Initialized 
  --------------- ---------- ---------- ------------ 
  x               int        global     True        

[PHASE 4: INTERMEDIATE CODE GENERATION]
----------------------------------------------------------------------
Three-Address Code (TAC):
    1. x = 10

======================================================================
COMPILATION SUCCESSFUL
======================================================================
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📸 Screenshots

### Compilation Output
The compiler generates detailed output for each phase showing:
- Token stream from lexical analysis
- AST structure from syntax analysis  
- Symbol table from semantic analysis
- Three-Address Code from code generation

### AST Tree Visualization
When you run the compiler, it automatically generates an `ast_tree.png` image file showing the Abstract Syntax Tree structure with:
- Color-coded node types (declarations, operations, identifiers, etc.)
- Tree hierarchy showing expression nesting
- Operator precedence visualization

![AST Tree](ast_tree.png)

## 🙏 Acknowledgments

- Designed for Compiler Construction educational courses
- Based on principles from "Compilers: Principles, Techniques, and Tools" (Dragon Book)

---

*SimpleCalc Mini Compiler v1.0.0*
