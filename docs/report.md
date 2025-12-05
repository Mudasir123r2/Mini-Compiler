# SimpleCalc Compiler - Project Report

## 1. Executive Summary

This report documents the design and implementation of a complete mini compiler for the **SimpleCalc** programming language. The compiler implements all four major compilation phases:

1. **Lexical Analysis** - Tokenizes source code
2. **Syntax Analysis** - Parses and generates Abstract Syntax Trees
3. **Semantic Analysis** - Performs type checking and symbol table management
4. **Intermediate Code Generation** - Produces Three-Address Code

The compiler is implemented in Python and includes comprehensive test suites with 131 passing tests.

---

## 2. Language Design

### 2.1 Language Purpose

SimpleCalc is designed for mathematical computations with variables, supporting:
- Variable declarations with type annotations
- Arithmetic and relational expressions
- Print statements for output
- Conditional execution with if-else statements

### 2.2 Lexical Elements

| Category | Elements |
|----------|----------|
| Keywords | `int`, `float`, `print`, `if`, `else`, `then` |
| Operators | `+`, `-`, `*`, `/`, `%`, `<`, `>`, `<=`, `>=`, `==`, `!=`, `=` |
| Delimiters | `(`, `)`, `;` |
| Literals | Integer (`123`), Float (`3.14`) |
| Identifiers | `[a-zA-Z_][a-zA-Z0-9_]*` |
| Comments | Single-line (`//`), Multi-line (`/* */`) |

### 2.3 Data Types

| Type | Description | Examples |
|------|-------------|----------|
| `int` | Integer numbers | `10`, `-5`, `0` |
| `float` | Floating-point numbers | `3.14`, `0.5`, `20.0` |

---

## 3. Grammar Specification

### 3.1 Original Grammar (with issues)

```bnf
Program       → StatementList
StatementList → Statement | Statement StatementList
Statement     → Declaration | Assignment | PrintStmt | IfStmt
Declaration   → Type ID = Expr ;
Assignment    → ID = Expr ;
PrintStmt     → print ( Expr ) ;
IfStmt        → if ( Expr ) then Statement 
              | if ( Expr ) then Statement else Statement
Type          → int | float
Expr          → Expr + Term | Expr - Term | Term
Term          → Term * Factor | Term / Factor | Term % Factor | Factor
Factor        → ( Expr ) | ID | NUM
```

### 3.2 Grammar Issues Identified

1. **Left Recursion**: `Expr → Expr + Term` causes infinite recursion in recursive descent parsers
2. **Dangling Else Ambiguity**: `if-else` construct is ambiguous
3. **Non-determinism**: `StatementList` has overlapping productions

### 3.3 Transformed Grammar (LL(1) Compatible)

```bnf
Program        → StatementList

StatementList  → Statement StatementList'
StatementList' → Statement StatementList' | ε

Statement      → Declaration | Assignment | PrintStmt | IfStmt

Declaration    → Type ID = Expr ;
Assignment     → ID = Expr ;
PrintStmt      → print ( Expr ) ;

IfStmt         → if ( Expr ) then Statement ElsePart
ElsePart       → else Statement | ε

Type           → int | float

Expr           → Term Expr'
Expr'          → + Term Expr' | - Term Expr' | RelOp Term Expr' | ε

RelOp          → < | > | <= | >= | == | !=

Term           → Factor Term'
Term'          → * Factor Term' | / Factor Term' | % Factor Term' | ε

Factor         → ( Expr ) | ID | NUM
NUM            → INTNUM | FLOATNUM
```

### 3.4 Transformations Applied

| Issue | Solution | Pattern |
|-------|----------|---------|
| Left Recursion | Elimination | `A → Aα \| β` → `A → βA'`, `A' → αA' \| ε` |
| Dangling Else | Explicit ElsePart | Associate `else` with nearest `if` |
| Non-determinism | Left Factoring | Factor common prefixes |

---

## 4. Compiler Implementation

### 4.1 Phase 1: Lexical Analysis

**File**: `lexicalanalyzer.py`

**Components**:
- `TokenType` (Enum): Defines all token types
- `Token` (Dataclass): Represents a token with type, value, line, column
- `Lexer` (Class): Main tokenizer

**Key Features**:
- Regular expression-based pattern matching
- Line and column tracking for error reporting
- Comment handling (single-line and multi-line)
- Keyword recognition
- Numeric literal parsing (int and float)

**Token Specification Table**:

| Token Type | Regular Expression | Example |
|------------|-------------------|---------|
| INTNUM | `[0-9]+` | `123`, `0`, `42` |
| FLOATNUM | `[0-9]+\.[0-9]+` | `3.14`, `0.5` |
| ID | `[a-zA-Z_][a-zA-Z0-9_]*` | `myVar`, `count` |
| COMMENT | `//[^\n]*` or `/\*.*?\*/` | `// note` |

**Example Output**:
```
Input:  "int x = 10;"
Output: [INT, ID(x), ASSIGN, INTNUM(10), SEMICOLON, EOF]
```

### 4.2 Phase 2: Syntax Analysis

**File**: `syntaxanalyzer.py`

**Components**:
- AST Node Classes: `Program`, `Declaration`, `Assignment`, `PrintStmt`, `IfStmt`, `BinaryOp`, `Number`, `Identifier`
- `Parser` (Class): Recursive descent parser

**Parser Selection Justification**:
We chose **Recursive Descent (LL(1)) parsing** because:
1. **Simplicity**: Easy to implement and understand
2. **Grammar compatibility**: Our transformed grammar is LL(1) compliant
3. **Error handling**: Natural support for panic mode error recovery
4. **Readability**: Parser code mirrors the grammar structure
5. **Efficiency**: O(n) time complexity where n is the number of tokens

**Error Recovery**:
The parser implements **Panic Mode Error Recovery**:
- Synchronization tokens: `INT`, `FLOAT`, `PRINT`, `IF`, `SEMICOLON`, `EOF`
- On error, skip tokens until a synchronization point is found
- Continue parsing to detect multiple errors in one pass

**Example AST**:
```
Declaration: int x
  └── Number: 10 (int)
```

### 4.3 Phase 3: Semantic Analysis

**File**: `semanticanalyzer.py`

**Components**:
- `SymbolTable` (Class): Manages variable declarations and scopes
- `SemanticAnalyzer` (Class): Performs semantic checks

**Key Features**:
- Symbol table with scope stack
- Variable declaration tracking
- Type checking with implicit coercion
- Undeclared variable detection
- Redeclaration detection

**Semantic Rules**:

| Rule | Description | Error |
|------|-------------|-------|
| R1 | Variables must be declared before use | "Undeclared variable 'x'" |
| R2 | No duplicate declarations in same scope | "Variable 'x' already declared" |
| R3 | Type compatibility in expressions | "Type mismatch" |
| R4 | Modulo requires integer operands | "Modulo requires int operands" |

**Symbol Table Example**:
```
Name            Type       Scope      Initialized
x               int        global     True
y               float      global     True
```

### 4.4 Phase 4: Code Generation

**File**: `codegen.py`

**Components**:
- `IntermediateCodeGenerator` (Class): Generates Three-Address Code

**Key Features**:
- Temporary variable generation (t1, t2, ...)
- Label generation for control flow (L1, L2, ...)
- Expression flattening
- Conditional jump generation

---

## 5. Syntax-Directed Translation Schemes

This section documents the translation schemes used to generate Three-Address Code (TAC) from the Abstract Syntax Tree.

### 5.1 Translation Scheme Notation

```
Production                  → Semantic Action
```

### 5.2 Declaration Translation

**Production**: `Declaration → Type ID = Expr ;`

**Translation Scheme**:
```
Declaration.code = Expr.code || gen(ID.name '=' Expr.place)
```

**Example**:
```
Source:   int x = 5 + 3;
TAC:      t1 = 5 + 3
          x = t1
```

### 5.3 Assignment Translation

**Production**: `Assignment → ID = Expr ;`

**Translation Scheme**:
```
Assignment.code = Expr.code || gen(ID.name '=' Expr.place)
```

**Example**:
```
Source:   x = a * b;
TAC:      t1 = a * b
          x = t1
```

### 5.4 Expression Translation (Binary Operations)

**Production**: `Expr → Expr1 op Expr2`

**Translation Scheme**:
```
Expr.place = newtemp()
Expr.code = Expr1.code || Expr2.code || 
            gen(Expr.place '=' Expr1.place op Expr2.place)
```

**Example**:
```
Source:   x + y * z
TAC:      t1 = y * z     (multiply first - higher precedence)
          t2 = x + t1    (then add)
```

### 5.5 Print Statement Translation

**Production**: `PrintStmt → print ( Expr ) ;`

**Translation Scheme**:
```
PrintStmt.code = Expr.code || gen('print' Expr.place)
```

**Example**:
```
Source:   print(x + 5);
TAC:      t1 = x + 5
          print t1
```

### 5.6 If-Else Statement Translation

**Production**: `IfStmt → if ( Expr ) then Stmt1 else Stmt2`

**Translation Scheme**:
```
L1 = newlabel()
L2 = newlabel()
IfStmt.code = Expr.code || 
              gen('ifFalse' Expr.place 'goto' L1) ||
              Stmt1.code ||
              gen('goto' L2) ||
              gen(L1 ':') ||
              Stmt2.code ||
              gen(L2 ':')
```

**Flow Control Diagram**:
```
        ┌─────────────────┐
        │ Evaluate Expr   │
        └────────┬────────┘
                 │
        ┌────────▼────────┐
        │ ifFalse → L1    │
        └────────┬────────┘
                 │ (true)
        ┌────────▼────────┐
        │ Then Statement  │
        └────────┬────────┘
                 │
        ┌────────▼────────┐
        │ goto L2         │
        └────────┬────────┘
                 │
        ┌────────▼────────┐
        │ L1:             │
        └────────┬────────┘
                 │
        ┌────────▼────────┐
        │ Else Statement  │
        └────────┬────────┘
                 │
        ┌────────▼────────┐
        │ L2:             │
        └─────────────────┘
```

**Example**:
```
Source:   if (x < y) then
              print(x);
          else
              print(y);

TAC:      t1 = x < y
          ifFalse t1 goto L1
          print x
          goto L2
          L1:
          print y
          L2:
```

### 5.7 Relational Expression Translation

**Production**: `Expr → Expr1 RelOp Expr2`

**Translation Scheme**:
```
Expr.place = newtemp()
Expr.code = Expr1.code || Expr2.code || 
            gen(Expr.place '=' Expr1.place RelOp Expr2.place)
```

**Example**:
```
Source:   x < y
TAC:      t1 = x < y    (result is 0 or 1)
```

### 5.8 Nested Expression Translation

**Example with operator precedence**:
```
Source:   int z = (a + b) * (c - d);

TAC:      t1 = a + b       (evaluate first parenthesis)
          t2 = c - d       (evaluate second parenthesis)
          t3 = t1 * t2     (multiply results)
          z = t3           (assign to z)
```

---

## 6. Sample Program Compilation

### 6.1 Source Code

```c
int x = 10;
float y = 20.5;
int z = x + y * 2;
print(z);

if (x < y) then
    print(x);
else
    print(y);
```

### 6.2 Token Stream (Phase 1)

```
Token(INT, int, Line 1)
Token(ID, x, Line 1)
Token(ASSIGN, =, Line 1)
Token(INTNUM, 10, Line 1)
Token(SEMICOLON, ;, Line 1)
Token(FLOAT, float, Line 2)
Token(ID, y, Line 2)
...
```

### 6.3 Abstract Syntax Tree (Phase 2)

```
Program
├── Declaration: int x
│   └── Number: 10 (int)
├── Declaration: float y
│   └── Number: 20.5 (float)
├── Declaration: int z
│   └── BinaryOp: +
│       ├── Identifier: x
│       └── BinaryOp: *
│           ├── Identifier: y
│           └── Number: 2 (int)
├── PrintStmt
│   └── Identifier: z
└── IfStmt
    ├── Condition: BinaryOp(<)
    ├── Then: PrintStmt(x)
    └── Else: PrintStmt(y)
```

### 6.4 Symbol Table (Phase 3)

| Name | Type | Scope | Initialized |
|------|------|-------|-------------|
| x | int | global | True |
| y | float | global | True |
| z | int | global | True |

### 6.5 Three-Address Code (Phase 4)

```
 1. x = 10
 2. y = 20.5
 3. t1 = y * 2
 4. t2 = x + t1
 5. z = t2
 6. print z
 7. t3 = x < y
 8. ifFalse t3 goto L1
 9. print x
10. goto L2
11. L1:
12. print y
13. L2:
```

---

## 7. Testing

### 7.1 Test Suite Overview

| Test File | Phase | Test Count |
|-----------|-------|------------|
| `test_lexer.py` | Lexical Analysis | 28 |
| `test_parser.py` | Syntax Analysis | 34 |
| `test_semantic.py` | Semantic Analysis | 24 |
| `test_codegen.py` | Code Generation | 25 |
| `test_integration.py` | End-to-End | 20 |
| **Total** | | **131** |

### 7.2 Test Categories

**Lexer Tests**:
- Keyword recognition
- Identifier parsing
- Number literals (int and float)
- Operator tokenization
- Comment handling
- Line tracking

**Parser Tests**:
- Declaration parsing
- Assignment parsing
- Print statement parsing
- If-else statement parsing
- Expression parsing
- Operator precedence

**Semantic Tests**:
- Symbol table operations
- Variable declaration
- Redeclaration detection
- Type checking
- Undeclared variable detection

**Code Generation Tests**:
- Declaration code generation
- Assignment code generation
- Print statement code generation
- If-else code generation
- Expression flattening
- Temporary and label generation

**Integration Tests**:
- Complete compilation pipeline
- Error handling
- All operators
- Type handling

### 7.3 Test Results

```
======= 131 passed in 10.21s =======
```

All 131 tests pass successfully.

---

## 8. Error Handling

### 8.1 Lexical Errors

- Invalid characters
- Malformed literals

Example:
```
Lexical Error at Line 1, Column 5: Unexpected character '@'
```

### 8.2 Syntax Errors

- Missing semicolons
- Unbalanced parentheses
- Missing keywords

Example:
```
Syntax Error at Line 3: Expected SEMICOLON, got IF
```

### 8.3 Semantic Errors

- Undeclared variable usage
- Variable redeclaration
- Type incompatibility

Example:
```
Semantic Error: Variable 'x' already declared in current scope
Semantic Error: Undeclared variable 'y'
```

---

## 9. Project Structure

```
Compiler Construction/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── compiler.py           # Main orchestrator
│   ├── lexicalanalyzer.py    # Phase 1
│   ├── syntaxanalyzer.py     # Phase 2
│   ├── semanticanalyzer.py   # Phase 3
│   └── codegen.py            # Phase 4
├── tests/
│   ├── test_lexer.py
│   ├── test_parser.py
│   ├── test_semantic.py
│   ├── test_codegen.py
│   └── test_integration.py
├── docs/
│   ├── grammar.md
│   ├── language_spec.md
│   └── report.md
├── samples/
│   ├── arithmetic.sc
│   ├── floats.sc
│   ├── conditionals.sc
│   ├── expressions.sc
│   └── complete_demo.sc
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## 10. Installation and Usage

### 10.1 Using uv (Recommended)

```bash
uv venv
uv pip install -r requirements.txt
```

### 10.2 Running the Compiler

```bash
cd src
python compiler.py
```

### 10.3 Running Tests

```bash
python -m pytest tests/ -v
```

---

## 11. Future Enhancements

Potential extensions to the language and compiler:

1. **Loop Constructs**: `while` and `for` loops
2. **Functions**: User-defined functions with parameters
3. **Arrays**: Array declarations and indexing
4. **String Type**: String literals and operations
5. **Logical Operators**: `&&`, `||`, `!`
6. **Code Optimization**: Constant folding, dead code elimination
7. **Target Code Generation**: Assembly or bytecode generation
8. **Interactive REPL**: Read-Eval-Print Loop

---

## 12. Screenshots of Working System

### 12.1 Compiler Execution Output

When running `python compiler.py`, the compiler produces detailed output for all four phases:

```
======================================================================
MINI COMPILER - SimpleCalc Language
======================================================================

[PHASE 1: LEXICAL ANALYSIS]
----------------------------------------------------------------------
Tokens Generated:
  Token(INT, int, Line 5)
  Token(ID, x, Line 5)
  Token(ASSIGN, =, Line 5)
  Token(INTNUM, 10, Line 5)
  Token(SEMICOLON, ;, Line 5)
  Token(FLOAT, float, Line 6)
  Token(ID, y, Line 6)
  ...

Total tokens: 96 (excluding EOF)

[PHASE 2: SYNTAX ANALYSIS]
----------------------------------------------------------------------
Abstract Syntax Tree generated successfully!
Number of statements: 11

AST Structure:
    Program
      Declaration: int x
        Number: 10 (int)
      Declaration: float y
        Number: 20.5 (float)
      Declaration: int z
        BinaryOp: +
          Identifier: x
          BinaryOp: *
            Identifier: y
            Number: 2 (int)
      PrintStmt
        Identifier: z
      IfStmt
        Condition:
          BinaryOp: <
            Identifier: x
            Identifier: y
        Then:
          PrintStmt
            Identifier: x
        Else:
          PrintStmt
            Identifier: y
      ...

  Generating AST tree visualization...
  ✓ AST tree image saved to: ast_tree.png

[PHASE 3: SEMANTIC ANALYSIS]
----------------------------------------------------------------------

Symbol Table:
  Name            Type       Scope      Initialized
  --------------- ---------- ---------- ------------
  x               int        global     True
  y               float      global     True
  z               int        global     True
  result          int        global     True
  a               int        global     True
  complex         float      global     True

[PHASE 4: INTERMEDIATE CODE GENERATION]
----------------------------------------------------------------------
Three-Address Code (TAC):
    1. x = 10
    2. y = 20.5
    3. t1 = y * 2
    4. t2 = x + t1
    5. z = t2
    6. print z
    7. t3 = x < y
    8. ifFalse t3 goto L1
    9. print x
   10. goto L2
   11. L1:
   12. print y
   13. L2:
   ...

======================================================================
COMPILATION SUCCESSFUL
======================================================================
```

### 12.2 AST Tree Visualization

The compiler generates a visual representation of the Abstract Syntax Tree (`ast_tree.png`):

![AST Tree Visualization](../ast_tree.png)

The tree visualization shows:
- **Green**: Program root node
- **Blue**: Declaration nodes
- **Purple**: Print statements
- **Orange**: If-Else control flow
- **Red**: Binary operations
- **Light Green**: Number literals
- **Cyan**: Identifier references

### 12.3 Test Suite Results

Running `python -m pytest tests/ -v` shows all 131 tests passing:

```
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.0.1
rootdir: D:\Compiler Construction
collected 131 items

tests/test_codegen.py .........................                          [ 19%]
tests/test_integration.py ...............                                [ 30%]
tests/test_lexer.py ................................                     [ 54%]
tests/test_parser.py ................................                    [ 79%]
tests/test_semantic.py ...........................                       [100%]

===================================== 131 passed in 2.13s =====================
```

### 12.4 Error Handling Demonstration

**Lexical Error:**
```
Input: int x = @10;
Output: Lexical Error at Line 1, Column 9: Unexpected character '@'
```

**Syntax Error:**
```
Input: int x = 10
Output: Syntax Error at Line 1: Expected SEMICOLON, got EOF
```

**Semantic Error:**
```
Input: y = 10;  // y not declared
Output: Semantic Error: Variable 'y' used before declaration
```

---

## 13. Conclusion

This project successfully implements a complete mini compiler for the SimpleCalc language, demonstrating all major compilation phases. The modular design allows for easy extension and modification. The comprehensive test suite ensures reliability and correctness of the implementation.

The compiler serves as an excellent educational tool for understanding compiler construction concepts including:
- Lexical analysis with regular expressions
- Recursive descent parsing
- Abstract Syntax Tree construction
- Symbol table management
- Type checking
- Intermediate code generation

---

*SimpleCalc Mini Compiler - Compiler Construction Course Project*
*Version 1.0.0*
