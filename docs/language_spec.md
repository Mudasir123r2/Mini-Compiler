# SimpleCalc Language Specification
## Version 1.0

## Table of Contents
1. [Introduction](#introduction)
2. [Lexical Elements](#lexical-elements)
3. [Data Types](#data-types)
4. [Operators](#operators)
5. [Statements](#statements)
6. [Control Flow](#control-flow)
7. [Example Programs](#example-programs)

---

## Introduction

**SimpleCalc** is a minimal programming language designed for educational purposes in compiler construction courses. It supports mathematical computations with variables, allowing users to:

- Declare variables with types
- Perform arithmetic operations
- Display results using print statements
- Make decisions using if-else statements

### Design Goals
- **Simplicity**: Easy to parse with a predictable grammar
- **Educational**: Demonstrates all major compiler phases
- **Practical**: Supports real mathematical computations

---

## Lexical Elements

### Keywords
The following words are reserved and cannot be used as identifiers:

| Keyword | Description |
|---------|-------------|
| `int`   | Integer type declaration |
| `float` | Floating-point type declaration |
| `print` | Output statement |
| `if`    | Conditional statement |
| `else`  | Alternative branch |
| `then`  | Marks the beginning of if-body |

### Identifiers
Identifiers are used for variable names and must follow these rules:
- Start with a letter (a-z, A-Z) or underscore (_)
- Followed by any combination of letters, digits (0-9), or underscores
- Case-sensitive (`myVar` and `myvar` are different)
- Cannot be a reserved keyword

**Valid Examples:** `x`, `count`, `myVariable`, `_temp`, `value123`

**Invalid Examples:** `123abc`, `my-var`, `if`, `float`

### Literals

#### Integer Literals
- Sequence of digits: `0-9`
- No leading zeros (except for `0` itself)
- Examples: `0`, `42`, `12345`

#### Floating-Point Literals
- Digits with a decimal point
- Must have digits on both sides of the decimal point
- Examples: `3.14`, `0.5`, `123.456`

### Comments

#### Single-Line Comments
```
// This is a single-line comment
int x = 10; // Inline comment
```

#### Multi-Line Comments
```
/* This is a
   multi-line comment */
```

### Whitespace
- Spaces, tabs, and newlines are ignored (except within strings)
- Used to separate tokens

---

## Data Types

### Integer (`int`)
- Whole numbers without decimal points
- Range: Implementation-dependent (typically 32-bit signed)
- Examples: `-100`, `0`, `42`, `1000`

### Floating-Point (`float`)
- Numbers with decimal points
- Range: Implementation-dependent (typically IEEE 754 double)
- Examples: `3.14`, `-0.5`, `100.0`

### Type Coercion
SimpleCalc supports implicit type coercion:

| From | To | Behavior |
|------|-----|----------|
| `int` | `float` | Automatic widening (safe) |
| `float` | `int` | Automatic narrowing (may lose precision) |

---

## Operators

### Arithmetic Operators

| Operator | Description | Example | Result Type |
|----------|-------------|---------|-------------|
| `+` | Addition | `5 + 3` | int or float |
| `-` | Subtraction | `5 - 3` | int or float |
| `*` | Multiplication | `5 * 3` | int or float |
| `/` | Division | `5 / 3` | int or float |
| `%` | Modulo | `5 % 3` | int |

**Type Rules:**
- If either operand is `float`, the result is `float`
- Both operands `int` produces `int` result
- Modulo (`%`) requires both operands to be `int`

### Relational Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `<`  | Less than | `x < 5` |
| `>`  | Greater than | `x > 5` |
| `<=` | Less than or equal | `x <= 5` |
| `>=` | Greater than or equal | `x >= 5` |
| `==` | Equal to | `x == 5` |
| `!=` | Not equal to | `x != 5` |

**Result:** All relational operators return an integer (0 for false, non-zero for true)

### Assignment Operator

| Operator | Description | Example |
|----------|-------------|---------|
| `=` | Assignment | `x = 10` |

---

## Statements

### Variable Declaration
```
Type Identifier = Expression ;
```

**Examples:**
```
int x = 10;
float pi = 3.14159;
int sum = a + b;
```

### Variable Assignment
```
Identifier = Expression ;
```

**Examples:**
```
x = 20;
result = x + y * 2;
```

**Note:** Variable must be declared before assignment.

### Print Statement
```
print ( Expression ) ;
```

**Examples:**
```
print(x);
print(x + y);
print(42);
```

---

## Control Flow

### If Statement
```
if ( Condition ) then
    Statement
else
    Statement
```

**Examples:**
```
// Simple if
if (x > 0) then
    print(x);

// If-else
if (x < y) then
    print(x);
else
    print(y);
```

**Notes:**
- The `then` keyword is required after the condition
- The `else` clause is optional
- Currently supports single statement in each branch

---

## Example Programs

### Example 1: Basic Arithmetic
```
// Calculate sum and product
int a = 10;
int b = 5;
int sum = a + b;
int product = a * b;
print(sum);
print(product);
```

### Example 2: Mixed Types
```
// Working with floats
int x = 10;
float y = 20.5;
float result = x + y * 2;
print(result);
```

### Example 3: Conditional Logic
```
// Find maximum of two numbers
int a = 15;
int b = 20;
if (a > b) then
    print(a);
else
    print(b);
```

### Example 4: Complex Expression
```
// Compound calculations
int base = 100;
float rate = 0.05;
float interest = base * rate;
float total = base + interest;
print(total);
```

### Example 5: Modulo Operation
```
// Check if number is even
int num = 42;
int remainder = num % 2;
if (remainder == 0) then
    print(0);
else
    print(1);
```

---

## Error Handling

### Lexical Errors
- Invalid characters in source code
- Malformed number literals

### Syntax Errors
- Missing semicolons
- Unbalanced parentheses
- Missing keywords (then, etc.)

### Semantic Errors
- Undeclared variable usage
- Redeclaration of variable in same scope
- Type incompatibility (logged as warning)

---

## Future Extensions (Not Yet Implemented)
- While loops
- For loops
- Functions
- Arrays
- String type
- Logical operators (&&, ||, !)

---

*SimpleCalc Language Specification v1.0 - Compiler Construction Course*
