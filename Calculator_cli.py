#!/usr/bin/env python3
"""
Scientific Calculator with GUI (Tkinter)
- Frontend styled like a real calculator
- Memory keys, scientific functions, numeric keypad
"""

import tkinter as tk
from tkinter import messagebox
import math, ast, operator as op

# ---------------- SAFE EVALUATOR BACKEND ----------------
_allowed_binops = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
                   ast.Div: op.truediv, ast.FloorDiv: op.floordiv,
                   ast.Mod: op.mod, ast.Pow: op.pow}
_allowed_unaryops = {ast.UAdd: lambda x: x, ast.USub: lambda x: -x}
_safe_funcs = {
    'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
    'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
    'sqrt': math.sqrt, 'log': math.log, 'log10': math.log10,
    'exp': math.exp, 'abs': abs, 'floor': math.floor, 'ceil': math.ceil,
    'pow': pow, 'fact': math.factorial,
    'deg': math.degrees, 'rad': math.radians
}
_namespace = {'pi': math.pi, 'e': math.e, **_safe_funcs}

class SafeEvaluator(ast.NodeVisitor):
    def __init__(self, names=None):
        self.names = dict(_namespace if names is None else names)
    def visit(self, node):
        if isinstance(node, ast.Expression): return self.visit(node.body)
        return super().visit(node)
    def visit_BinOp(self, node): return _allowed_binops[type(node.op)](self.visit(node.left), self.visit(node.right))
    def visit_UnaryOp(self, node): return _allowed_unaryops[type(node.op)](self.visit(node.operand))
    def visit_Constant(self, node): return node.value
    def visit_Name(self, node): return self.names[node.id]
    def visit_Call(self, node):
        func = self.names[node.func.id]
        return func(*[self.visit(a) for a in node.args])
    def generic_visit(self, node): raise TypeError("Unsupported expression")

def safe_eval(expr):
    tree = ast.parse(expr, mode='eval')
    return SafeEvaluator().visit(tree)

# ---------------- GUI APP ----------------
class CalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Scientific Calculator")
        self.memory = 0.0

        self.entry = tk.Entry(root, font=("Arial", 20), borderwidth=5, relief="ridge", justify="right")
        self.entry.grid(row=0, column=0, columnspan=6, ipady=10, padx=5, pady=5, sticky="we")

        # --- Buttons Layout ---
        buttons = [
            # Memory row
            [("MC", self.mem_clear), ("MR", self.mem_recall), ("MS", self.mem_store), ("M+", self.mem_add), ("C", self.clear), ("DEL", self.delete)],
            # Scientific row
            [("sin",), ("cos",), ("tan",), ("asin",), ("acos",), ("atan",)],
            [("sqrt",), ("log",), ("log10",), ("exp",), ("fact",), ("pow",)],
            [("pi",), ("e",), ("deg",), ("rad",), ("(",), (")",)],
            # Digits + operators
            [("7",), ("8",), ("9",), ("/",), ("%",)],
            [("4",), ("5",), ("6",), ("*",), ("//",)],
            [("1",), ("2",), ("3",), ("-",)],
            [("0",), (".",), ("+",), ("=", self.evaluate)],
        ]

        for r, row in enumerate(buttons, 1):
            for c, item in enumerate(row):
                text = item[0]
                cmd = item[1] if len(item) > 1 else lambda val=text: self.on_button(val)
                tk.Button(root, text=text, width=6, height=2,
                          font=("Arial", 12), bg="#f0f0f0",
                          command=cmd).grid(row=r, column=c, padx=2, pady=2, sticky="nsew")

    # ---------- Button Handlers ----------
    def on_button(self, char):
        if char in ("pi","e"):
            self.entry.insert(tk.END, str(_namespace[char]))
        else:
            self.entry.insert(tk.END, char)

    def evaluate(self):
        try:
            expr = self.entry.get()
            result = safe_eval(expr)
            self.entry.delete(0, tk.END)
            self.entry.insert(tk.END, str(result))
        except Exception as e:
            messagebox.showerror("Error", f"Invalid Expression\n{e}")

    def clear(self):
        self.entry.delete(0, tk.END)

    def delete(self):
        self.entry.delete(len(self.entry.get())-1, tk.END)

    # ---------- Memory Handlers ----------
    def mem_clear(self): self.memory = 0.0
    def mem_recall(self): self.entry.insert(tk.END, str(self.memory))
    def mem_store(self):
        try: self.memory = float(self.entry.get())
        except: self.memory = 0.0
    def mem_add(self):
        try: self.memory += float(self.entry.get())
        except: pass

if __name__ == "__main__":
    root = tk.Tk()
    app = CalculatorApp(root)
    root.mainloop()
