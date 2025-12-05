# SimpleCalc Grammar Specification

## Overview

This document defines the formal grammar for the SimpleCalc programming language. The grammar has been transformed to be suitable for LL(1) parsing (recursive descent) by eliminating left recursion and applying left factoring.

---

## Table of Contents
1. [Original Grammar](#original-grammar)
2. [Grammar Issues](#grammar-issues)
3. [Transformed Grammar](#transformed-grammar)
4. [Token Definitions](#token-definitions)
5. [FIRST and FOLLOW Sets](#first-and-follow-sets)
6. [Parsing Table](#parsing-table)

---

## Original Grammar

The initial grammar definition (with issues):

```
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

---

## Grammar Issues

### Issue 1: Left Recursion
**Problem:** The `Expr` and `Term` rules have left recursion:
```
Expr → Expr + Term | Expr - Term | Term
Term → Term * Factor | Term / Factor | Term % Factor | Factor
```

**Impact:** Causes infinite recursion in recursive descent parsers.

**Solution:** Apply left recursion elimination to create right-recursive rules.

### Issue 2: Dangling Else Ambiguity
**Problem:** The `IfStmt` rule is ambiguous:
```
IfStmt → if ( Expr ) then Statement 
       | if ( Expr ) then Statement else Statement
```

Consider: `if (a) then if (b) then S1 else S2`
- Does `else S2` belong to the inner or outer `if`?

**Solution:** Introduce `ElsePart` production to resolve ambiguity (associate `else` with nearest `if`).

### Issue 3: Non-Determinism in StatementList
**Problem:** Two productions start the same way:
```
StatementList → Statement | Statement StatementList
```

**Solution:** Apply left factoring to make the grammar predictive.

---

## Transformed Grammar

After applying all transformations:

```bnf
Program        → StatementList

StatementList  → Statement StatementList'

StatementList' → Statement StatementList'
               | ε

Statement      → Declaration 
               | Assignment 
               | PrintStmt 
               | IfStmt

Declaration    → Type ID = Expr ;

Assignment     → ID = Expr ;

PrintStmt      → print ( Expr ) ;

IfStmt         → if ( Expr ) then Statement ElsePart

ElsePart       → else Statement 
               | ε

Type           → int 
               | float

Expr           → Term Expr'

Expr'          → + Term Expr' 
               | - Term Expr' 
               | RelOp Term Expr' 
               | ε

RelOp          → < | > | <= | >= | == | !=

Term           → Factor Term'

Term'          → * Factor Term' 
               | / Factor Term' 
               | % Factor Term' 
               | ε

Factor         → ( Expr ) 
               | ID 
               | NUM

NUM            → INTNUM 
               | FLOATNUM
```

---

## Transformations Applied

### 1. Left Recursion Elimination

**Original:**
```
Expr → Expr + Term | Expr - Term | Term
```

**Transformed:**
```
Expr  → Term Expr'
Expr' → + Term Expr' | - Term Expr' | ε
```

**Pattern Used:**
```
A → Aα | β
becomes
A  → βA'
A' → αA' | ε
```

### 2. Dangling Else Resolution

**Original:**
```
IfStmt → if ( Expr ) then Statement
       | if ( Expr ) then Statement else Statement
```

**Transformed:**
```
IfStmt   → if ( Expr ) then Statement ElsePart
ElsePart → else Statement | ε
```

This associates `else` with the nearest unmatched `if`.

### 3. Left Factoring

**Original:**
```
StatementList → Statement | Statement StatementList
```

**Transformed:**
```
StatementList  → Statement StatementList'
StatementList' → Statement StatementList' | ε
```

---

## Token Definitions

### Terminal Symbols

| Token | Pattern | Description |
|-------|---------|-------------|
| `INT` | `int` | Integer type keyword |
| `FLOAT` | `float` | Float type keyword |
| `PRINT` | `print` | Print keyword |
| `IF` | `if` | If keyword |
| `ELSE` | `else` | Else keyword |
| `THEN` | `then` | Then keyword |
| `ID` | `[a-zA-Z_][a-zA-Z0-9_]*` | Identifier |
| `INTNUM` | `[0-9]+` | Integer literal |
| `FLOATNUM` | `[0-9]+\.[0-9]+` | Float literal |
| `PLUS` | `+` | Addition operator |
| `MINUS` | `-` | Subtraction operator |
| `MULTIPLY` | `*` | Multiplication operator |
| `DIVIDE` | `/` | Division operator |
| `MODULO` | `%` | Modulo operator |
| `ASSIGN` | `=` | Assignment operator |
| `LT` | `<` | Less than |
| `GT` | `>` | Greater than |
| `LE` | `<=` | Less than or equal |
| `GE` | `>=` | Greater than or equal |
| `EQ` | `==` | Equal |
| `NE` | `!=` | Not equal |
| `LPAREN` | `(` | Left parenthesis |
| `RPAREN` | `)` | Right parenthesis |
| `SEMICOLON` | `;` | Statement terminator |

---

## FIRST and FOLLOW Sets

### FIRST Sets

| Non-Terminal | FIRST Set |
|--------------|-----------|
| Program | { INT, FLOAT, ID, PRINT, IF } |
| StatementList | { INT, FLOAT, ID, PRINT, IF } |
| StatementList' | { INT, FLOAT, ID, PRINT, IF, ε } |
| Statement | { INT, FLOAT, ID, PRINT, IF } |
| Declaration | { INT, FLOAT } |
| Assignment | { ID } |
| PrintStmt | { PRINT } |
| IfStmt | { IF } |
| ElsePart | { ELSE, ε } |
| Type | { INT, FLOAT } |
| Expr | { LPAREN, ID, INTNUM, FLOATNUM } |
| Expr' | { PLUS, MINUS, LT, GT, LE, GE, EQ, NE, ε } |
| Term | { LPAREN, ID, INTNUM, FLOATNUM } |
| Term' | { MULTIPLY, DIVIDE, MODULO, ε } |
| Factor | { LPAREN, ID, INTNUM, FLOATNUM } |
| NUM | { INTNUM, FLOATNUM } |
| RelOp | { LT, GT, LE, GE, EQ, NE } |

### FOLLOW Sets

| Non-Terminal | FOLLOW Set |
|--------------|------------|
| Program | { $ } |
| StatementList | { $ } |
| StatementList' | { $ } |
| Statement | { INT, FLOAT, ID, PRINT, IF, ELSE, $ } |
| Declaration | { INT, FLOAT, ID, PRINT, IF, ELSE, $ } |
| Assignment | { INT, FLOAT, ID, PRINT, IF, ELSE, $ } |
| PrintStmt | { INT, FLOAT, ID, PRINT, IF, ELSE, $ } |
| IfStmt | { INT, FLOAT, ID, PRINT, IF, ELSE, $ } |
| ElsePart | { INT, FLOAT, ID, PRINT, IF, ELSE, $ } |
| Type | { ID } |
| Expr | { RPAREN, SEMICOLON } |
| Expr' | { RPAREN, SEMICOLON } |
| Term | { PLUS, MINUS, LT, GT, LE, GE, EQ, NE, RPAREN, SEMICOLON } |
| Term' | { PLUS, MINUS, LT, GT, LE, GE, EQ, NE, RPAREN, SEMICOLON } |
| Factor | { MULTIPLY, DIVIDE, MODULO, PLUS, MINUS, LT, GT, LE, GE, EQ, NE, RPAREN, SEMICOLON } |
| NUM | { MULTIPLY, DIVIDE, MODULO, PLUS, MINUS, LT, GT, LE, GE, EQ, NE, RPAREN, SEMICOLON } |
| RelOp | { LPAREN, ID, INTNUM, FLOATNUM } |

---

## Parsing Table

### LL(1) Parse Table (Partial)

| Non-Terminal | INT | FLOAT | ID | PRINT | IF | ELSE | THEN | + | - | * | / | ... |
|--------------|-----|-------|-----|-------|-----|------|------|---|---|---|---|-----|
| Statement | Declaration | Declaration | Assignment | PrintStmt | IfStmt | - | - | - | - | - | - | ... |
| Declaration | Type ID = Expr ; | Type ID = Expr ; | - | - | - | - | - | - | - | - | - | ... |
| Type | int | float | - | - | - | - | - | - | - | - | - | ... |
| Expr' | - | - | - | - | - | - | - | + Term Expr' | - Term Expr' | - | - | ... |
| Term' | - | - | - | - | - | - | - | ε | ε | * Factor Term' | / Factor Term' | ... |
| ElsePart | ε | ε | ε | ε | ε | else Statement | - | - | - | - | - | ... |

---

## Grammar Properties

### LL(1) Compliance
After transformation, the grammar is LL(1) compliant:
- ✅ No left recursion
- ✅ No ambiguity (dangling else resolved)
- ✅ Predictive (left factoring applied)
- ✅ FIRST sets of alternatives are disjoint

### Operator Precedence (Lowest to Highest)
1. Relational operators: `<`, `>`, `<=`, `>=`, `==`, `!=`
2. Additive operators: `+`, `-`
3. Multiplicative operators: `*`, `/`, `%`

### Operator Associativity
All binary operators are left-associative (handled by the recursive structure).

---

## BNF vs EBNF Comparison

### BNF Notation (Used Above)
```
Expr'  → + Term Expr' | - Term Expr' | ε
Term'  → * Factor Term' | / Factor Term' | % Factor Term' | ε
```

### EBNF Notation (Alternative)
```
Expr  = Term { ("+" | "-" | RelOp) Term }
Term  = Factor { ("*" | "/" | "%") Factor }
```

---

## Railroad Diagrams

### Statement
```
Statement:
    ├─→ Declaration ─→
    ├─→ Assignment ──→
    ├─→ PrintStmt ───→
    └─→ IfStmt ──────→
```

### Declaration
```
Declaration:
    Type ──→ ID ──→ "=" ──→ Expr ──→ ";" ──→
```

### IfStmt
```
IfStmt:
    "if" ─→ "(" ─→ Expr ─→ ")" ─→ "then" ─→ Statement ─┬─→
                                                        │
                                            ┌───────────┘
                                            ▼
                                    ┌─→ "else" ─→ Statement ─→
                                    │
                                    └─→ ε ───────────────────→
```

---

*Grammar Specification v1.0 - Compiler Construction Course*
