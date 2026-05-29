TOOL_EXAMPLES = {
    "Expand Example": {
        "operation": "Expand",
        "expression": "(x+1)(x+2)",
        "left": "",
        "right": "",
        "purpose": "Expand a polynomial product."
    },
    "Simplify Example": {
        "operation": "Simplify",
        "expression": "3x+2x-x",
        "left": "",
        "right": "",
        "purpose": "Combine like terms."
    },
    "Factor Example": {
        "operation": "Factor",
        "expression": "x^2-1",
        "left": "",
        "right": "",
        "purpose": "Factor a difference of squares."
    },
    "Multiply Example": {
        "operation": "Multiply",
        "expression": "",
        "left": "a+b",
        "right": "a-b",
        "purpose": "Multiply two algebraic expressions."
    },
    "Custom Tool Input": {
        "operation": "Expand",
        "expression": "",
        "left": "",
        "right": "",
        "purpose": "Use your own expression."
    }
}


NOTEBOOK_EXAMPLES = {
    "Full Correct Solution": {
        "purpose": "A complete correct algebra solution.",
        "steps": """2(x+3)=10
2x+6=10
2x=4
x=2"""
    },
    "Contains Distribution Error": {
        "purpose": "A solution containing an incorrect expansion step.",
        "steps": """2(x+3)=10
2x+3=10
2x=4
x=2"""
    },
    "Contains Division Error": {
        "purpose": "A solution containing an incorrect division step.",
        "steps": """2x=4
x=3"""
    },
    "Missing Solution Case": {
        "purpose": "A solution that misses one answer.",
        "steps": """x^2=9
x=3"""
    },
    "SymPy Expression Notebook": {
        "purpose": "Expression equivalence checking.",
        "steps": """3x+2x-x
4x"""
    },
    "SymPy Equation Notebook": {
        "purpose": "Equation equivalence checking.",
        "steps": """x+x=4
2x=4
x=2"""
    },
    "Custom Notebook": {
        "purpose": "Write your own multi-step algebra solution.",
        "steps": ""
    }
}
