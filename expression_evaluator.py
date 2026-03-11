import re
import math

import utils.transport
import utils.session
class ExpressionEvaluator:
    def __init__(self):
        self.variables = {}
        self.functions = {
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'sqrt': math.sqrt,
            'log': math.log10,
            'ln': math.log,
            'abs': abs,
            'pow': pow,
            'max': max,
            'min': min
        }
        self.precedence = {'+': 1, '-': 1, '*': 2, '/': 2, '%': 2, '^': 3}
        
    def tokenize(self, expression):
        """Tokenize the expression"""
        tokens = []
        pattern = r'(\d+\.?\d*|[a-zA-Z_]\w*|[+\-*/%^()])'
        matches = re.findall(pattern, expression.replace(' ', ''))
        
        i = 0
        while i < len(matches):
            token = matches[i]
            
            # Handle negative numbers
            if token == '-' and (i == 0 or matches[i-1] in '(+-*/^%'):
                if i + 1 < len(matches) and matches[i+1].replace('.', '').isdigit():
                    tokens.append('-' + matches[i+1])
                    i += 2
                    continue
            
            tokens.append(token)
            
            # Add implicit multiplication
            if i + 1 < len(matches):
                next_token = matches[i + 1]
                # number/closing_paren followed by opening_paren/function
                if ((token.replace('.','').replace('-','').isdigit() or token == ')') and 
                    (next_token == '(' or (next_token.isalpha() and next_token in self.functions))):
                    tokens.append('*')
            
            i += 1
        
        return tokens
    
    def infix_to_postfix(self, expression):
        """Convert infix expression to postfix notation"""
        tokens = self.tokenize(expression)
        output = []
        stack = []
        
        for token in tokens:
            # Number
            if token.replace('.', '').replace('-', '').isdigit():
                output.append(token)
            
            # Variable
            elif token.isalpha() and token not in self.functions:
                output.append(token)
            
            # Function
            elif token in self.functions:
                stack.append(token)
            
            # Left parenthesis
            elif token == '(':
                stack.append(token)
            
            # Right parenthesis
            elif token == ')':
                while stack and stack[-1] != '(':
                    output.append(stack.pop())
                if stack:
                    stack.pop()  # Remove '('
                if stack and stack[-1] in self.functions:
                    output.append(stack.pop())
            
            # Operator
            elif token in self.precedence:
                while (stack and stack[-1] != '(' and 
                       stack[-1] in self.precedence and
                       self.precedence[stack[-1]] >= self.precedence[token]):
                    output.append(stack.pop())
                stack.append(token)
        
        while stack:
            output.append(stack.pop())
        
        return output
    
    def evaluate_postfix(self, postfix):
        """Evaluate postfix expression"""
        stack = []
        
        for token in postfix:
            # Number
            if token.replace('.', '').replace('-', '').isdigit():
                stack.append(float(token))
            
            # Variable
            elif token.isalpha() and token not in self.functions:
                if token in self.variables:
                    stack.append(self.variables[token])
                else:
                    raise ValueError(f"Undefined variable: {token}")
            
            # Function
            elif token in self.functions:
                if not stack:
                    raise ValueError(f"Missing argument for function: {token}")
                
                func = self.functions[token]
                if token in ['pow', 'max', 'min']:
                    if len(stack) < 2:
                        raise ValueError(f"Function {token} requires 2 arguments")
                    b = stack.pop()
                    a = stack.pop()
                    stack.append(func(a, b))
                else:
                    arg = stack.pop()
                    stack.append(func(arg))
            
            # Operator
            elif token in self.precedence:
                if len(stack) < 2:
                    raise ValueError(f"Invalid expression")
                
                b = stack.pop()
                a = stack.pop()
                
                if token == '+':
                    stack.append(a + b)
                elif token == '-':
                    stack.append(a - b)
                elif token == '*':
                    stack.append(a * b)
                elif token == '/':
                    if b == 0:
                        raise ValueError("Division by zero")
                    stack.append(a / b)
                elif token == '%':
                    stack.append(a % b)
                elif token == '^':
                    stack.append(a ** b)
        
        if len(stack) != 1:
            raise ValueError("Invalid expression")
        
        return stack[0]
    
    def evaluate(self, expression):
        """Evaluate infix expression"""
        postfix = self.infix_to_postfix(expression)
        return self.evaluate_postfix(postfix)
    
    def set_variable(self, name, value):
        """Set variable value"""
        self.variables[name] = value
    
    def get_variable(self, name):
        """Get variable value"""
        return self.variables.get(name)
    
    def list_variables(self):
        """List all variables"""
        return self.variables
    
    def list_functions(self):
        """List all available functions"""
        return list(self.functions.keys())

def main():
    print("=== Expression Evaluator ===\n")
    
    evaluator = ExpressionEvaluator()
    
    print("Commands:")
    print("  eval <expression>     - Evaluate expression")
    print("  postfix <expression>  - Convert to postfix")
    print("  set <var> <value>     - Set variable")
    print("  vars                  - List variables")
    print("  funcs                 - List functions")
    print("  help                  - Show examples")
    print("  exit                  - Quit\n")
    
    while True:
        try:
            cmd = input("expr> ").strip()
            
            if not cmd:
                continue
            
            parts = cmd.split(maxsplit=1)
            command = parts[0]
            
            if command == 'exit':
                break
            
            elif command == 'eval' and len(parts) > 1:
                expression = parts[1]
                result = evaluator.evaluate(expression)
                print(f"Result: {result}\n")
            
            elif command == 'postfix' and len(parts) > 1:
                expression = parts[1]
                postfix = evaluator.infix_to_postfix(expression)
                print(f"Postfix: {' '.join(postfix)}\n")
            
            elif command == 'set':
                tokens = cmd.split()
                if len(tokens) >= 3:
                    var_name = tokens[1]
                    var_value = float(tokens[2])
                    evaluator.set_variable(var_name, var_value)
                    print(f"Set {var_name} = {var_value}\n")
                else:
                    print("Usage: set <variable> <value>\n")
            
            elif command == 'vars':
                variables = evaluator.list_variables()
                if variables:
                    print("Variables:")
                    for name, value in variables.items():
                        print(f"  {name} = {value}")
                else:
                    print("No variables defined")
                print()
            
            elif command == 'funcs':
                functions = evaluator.list_functions()
                print("Available functions:")
                for func in functions:
                    print(f"  {func}")
                print()
            
            elif command == 'help':
                print("Examples:")
                print("  eval 2 + 3 * 4")
                print("  eval (2 + 3) * 4")
                print("  eval 2^3 + 5")
                print("  eval sin(0) + cos(0)")
                print("  eval sqrt(16) * 2")
                print("  set x 10")
                print("  eval x * 2 + 5")
                print("  eval pow(2, 3)")
                print("  eval max(5, 10)")
                print("  postfix 2 + 3 * 4")
                print()
            
            else:
                # Try to evaluate directly
                try:
                    result = evaluator.evaluate(cmd)
                    print(f"Result: {result}\n")
                except:
                    print("Invalid command. Type 'help' for examples.\n")
                
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}\n")

if __name__ == '__main__':
    main()
