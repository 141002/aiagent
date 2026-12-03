"""Tools the agent can call. Each tool = a JSON schema + a Python function."""
import ast
import operator
from datetime import datetime
from pathlib import Path

# File tools are confined to this folder so the agent can't touch anything else.
WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(exist_ok=True)

# ---------- safe calculator ----------
_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.USub: operator.neg, ast.FloorDiv: operator.floordiv,
}

def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("Unsupported expression")

def calculator(expression: str) -> str:
    return str(_eval(ast.parse(expression, mode="eval").body))

# ---------- time ----------
def get_time() -> str:
    return datetime.now().strftime("%A, %B %d, %Y %H:%M:%S")

# ---------- sandboxed files ----------
def _safe_path(name: str) -> Path:
    p = (WORKSPACE / name).resolve()
    if WORKSPACE.resolve() not in p.parents and p != WORKSPACE.resolve():
        raise ValueError("Path is outside the workspace")
    return p

def list_files() -> str:
    files = [f.name for f in WORKSPACE.iterdir() if f.is_file()]
    return "\n".join(files) or "(workspace is empty)"

def read_file(filename: str) -> str:
    return _safe_path(filename).read_text()

def write_file(filename: str, content: str) -> str:
    _safe_path(filename).write_text(content)
    return f"Wrote {len(content)} characters to {filename}"

# ---------- registry ----------
FUNCTIONS = {
    "calculator": calculator,
    "get_time": get_time,
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
}

SCHEMAS = [
    {"name": "calculator",
     "description": "Evaluate a math expression, e.g. '(12 + 8) * 3 / 4'.",
     "input_schema": {"type": "object",
                      "properties": {"expression": {"type": "string"}},
                      "required": ["expression"]}},
    {"name": "get_time",
     "description": "Get the current local date and time.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "list_files",
     "description": "List files in the agent's workspace folder.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "read_file",
     "description": "Read a text file from the workspace.",
     "input_schema": {"type": "object",
                      "properties": {"filename": {"type": "string"}},
                      "required": ["filename"]}},
    {"name": "write_file",
     "description": "Create or overwrite a text file in the workspace.",
     "input_schema": {"type": "object",
                      "properties": {"filename": {"type": "string"},
                                     "content": {"type": "string"}},
                      "required": ["filename", "content"]}},
]

def run_tool(name: str, args: dict) -> tuple[str, bool]:
    """Returns (result_text, is_error)."""
    try:
        return str(FUNCTIONS[name](**args)), False
    except Exception as e:
        return f"Error: {e}", True
