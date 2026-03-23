# /app/agent/toolbox/calculator.py
# 高精度计算器工具。

import re

# 主要职责:
# 1. 提供一个函数，用于执行精确的数学运算。
# 2. 接收一个字符串格式的数学表达式（例如 "(150-100)/100"）。
# 3. 安全地解析和计算该表达式，并返回浮点数或整数结果。
# 4. 这是为了避免让大语言模型（LLM）直接进行数学计算，因为LLM的计算能力不可靠。

def calculate(expression: str) -> float:
    """
    一个高精度计算器，用于执行数学运算。
    当需要进行任何数学计算（如加、减、乘、除）或解析一个数学表达式时，都应该使用此工具，以确保结果的准确性。
    
    Args:
        expression (str): 一个字符串形式的数学表达式。例如：'(1500-1200)/1200'。
    """
    # 移除所有非数字、非运算符、非括号的字符，增加安全性
    allowed_chars = "0123456789.+-*/() "
    if any(c not in allowed_chars for c in expression):
        raise ValueError(f"Expression contains invalid characters: {expression}")

    # 递归处理括号
    while '(' in expression:
        start = expression.rfind('(')
        end = expression.find(')', start)
        if start == -1 or end == -1:
            raise ValueError("Mismatched parentheses")
        
        # 计算括号内的表达式
        sub_expr = expression[start+1:end]
        result = calculate(sub_expr)
        
        # 将计算结果替换回原表达式
        expression = expression[:start] + str(result) + expression[end+1:]

    # 执行乘法和除法
    tokens = re.split(r'([*/])', expression)
    i = 1
    while i < len(tokens):
        if tokens[i] == '*':
            result = float(tokens[i-1]) * float(tokens[i+1])
            tokens[i-1:i+2] = [str(result)]
            i = 1
        elif tokens[i] == '/':
            denominator = float(tokens[i+1])
            if denominator == 0:
                raise ValueError("Division by zero")
            result = float(tokens[i-1]) / denominator
            tokens[i-1:i+2] = [str(result)]
            i = 1
        else:
            i += 2
            
    # 执行加法和减法
    expression = ''.join(tokens)
    tokens = re.split(r'([+\-])', expression)
    # 处理开头的负号
    if tokens[0] == '':
        tokens[1] = tokens[1] + tokens[2]
        del tokens[0]
        del tokens[1]

    i = 1
    while i < len(tokens):
        if tokens[i] == '+':
            result = float(tokens[i-1]) + float(tokens[i+1])
            tokens[i-1:i+2] = [str(result)]
            i = 1
        elif tokens[i] == '-':
            result = float(tokens[i-1]) - float(tokens[i+1])
            tokens[i-1:i+2] = [str(result)]
            i = 1
        else:
            i += 2

    return float(tokens[0])
