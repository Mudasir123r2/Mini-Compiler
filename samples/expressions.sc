// Sample Program 4: Complex Expressions
// Demonstrates operator precedence and parentheses

int a = 10;
int b = 5;
int c = 3;

// Multiplication before addition
int result1 = a + b * c;
print(result1);

// Parentheses override precedence
int result2 = (a + b) * c;
print(result2);

// Complex nested expression
int result3 = (a + b) * (c - 1) / 2;
print(result3);

// Mixed operations
float x = 10.5;
float y = 2.0;
float result4 = (x + y) / (x - y);
print(result4);
