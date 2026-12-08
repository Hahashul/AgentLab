"""Tools for AgentLab. Each returns {"ok": bool, "result" or "error": ...}."""
import ast
import math
import operator
import os

import pandas as pd

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow,
       ast.USub: operator.neg}


def _eval(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return float(node.value)  # floats stop huge-integer freezes
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsupported expression")


def calculator(expression: str) -> dict:
    """Evaluate arithmetic such as '(2+3)*4'. Use ** for powers."""
    try:
        value = _eval(ast.parse(expression, mode="eval").body)
        if isinstance(value, complex) or not math.isfinite(value):
            raise ValueError("result is not a finite real number")
        return {"ok": True, "result": value}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# factor = size of one unit in the base unit (metre, kilogram)
UNITS = {
    "length": {"m": 1, "km": 1000, "cm": 0.01, "mm": 0.001, "mile": 1609.344,
               "ft": 0.3048, "inch": 0.0254},
    "mass": {"kg": 1, "g": 0.001, "lb": 0.45359237},
}


def unit_converter(value: float, from_unit: str, to_unit: str) -> dict:
    """Convert length (m, km, cm, mm, mile, ft, inch) or mass (kg, g, lb)."""
    aliases = {"miles": "mile", "inches": "inch", "feet": "ft", "foot": "ft",
               "meters": "m", "metres": "m", "kilometers": "km",
               "kilometres": "km", "pounds": "lb", "lbs": "lb", "grams": "g"}
    from_unit = aliases.get(from_unit.lower(), from_unit.lower())
    to_unit = aliases.get(to_unit.lower(), to_unit.lower())
    for table in UNITS.values():
        if from_unit in table and to_unit in table:
            return {"ok": True, "result": value * table[from_unit] / table[to_unit]}
    return {"ok": False, "error": f"cannot convert {from_unit} to {to_unit}"}


def csv_summary(filename: str, column: str) -> dict:
    """Count, mean, min, max and sum of a numeric column in data/."""
    try:
        data = pd.read_csv(os.path.join("data", os.path.basename(filename)))[column]
        stats = data.agg(["count", "mean", "min", "max", "sum"])
        return {"ok": True, "result": {k: float(v) for k, v in stats.items()}}
    except Exception as e:
        return {"ok": False, "error": str(e)}


if __name__ == "__main__":
    print(calculator("384*27"))
    print(unit_converter(5, "km", "mile"))
    print(calculator("1/0"))
    print(unit_converter(1, "kg", "m"))