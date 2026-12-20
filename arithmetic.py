"""Restricted arithmetic; never uses eval or exec."""
import ast
import operator
import math

OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv,
       ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
       ast.Pow: operator.pow}
UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def calculate(expression):
    if len(expression) > 500:
        raise ValueError("Expression too long.")
    tree = ast.parse(expression, mode="eval")

    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = node.value
        elif isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
            value = UNARY[type(node.op)](walk(node.operand))
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            a, b = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Pow) and (abs(b) > 100 or abs(a) > 1e9):
                raise ValueError("Exponent too large.")
            value = OPS[type(node.op)](a, b)
        else:
            raise ValueError("Only numeric arithmetic operators are allowed.")
        if not isinstance(value, (int, float)) or abs(value) > 1e100 or not math.isfinite(value):
            raise ValueError("Result outside numeric bounds.")
        return value

    return str(walk(tree.body))
