import ast
import json
import operator
import os
from pathlib import Path
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)
MODEL = "openai/gpt-oss-20b"
NOTES_DIR = Path("notes").resolve()
MAX_STEPS = 6  # agent ek sawal par is se zyada tool rounds nahi chalayega

SYSTEM_PROMPT = (
    "You are a helpful study assistant. You can list and read the user's notes "
    "and do calculations. Use tools when you need them. "
    "Before you say that a topic is not in the notes, you must read every "
    "relevant note file with the read_file tool. Never claim something about "
    "a file you have not read in this conversation. "
    "Do not add units or details that the user did not give. "
    "If the notes do not contain the answer, say so instead of guessing."
) 

# ---------- Tools ----------
def list_files():
    files = sorted(p.name for p in NOTES_DIR.iterdir() if p.is_file())
    return "\n".join(files) if files else "The notes folder is empty."


def read_file(filename):
    path = (NOTES_DIR / filename).resolve()
    if NOTES_DIR not in path.parents:
        return "Error: access denied."
    if not path.is_file():
        return f"Error: file '{filename}' not found."
    return path.read_text(encoding="utf-8")


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}


def _evaluate(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_evaluate(node.operand))
    raise ValueError("unsupported expression")


def calculator(expression):
    try:
        return str(_evaluate(ast.parse(expression, mode="eval").body))
    except Exception as error:
        return f"Error: {error}"


TOOL_FUNCTIONS = {
    "list_files": list_files,
    "read_file": read_file,
    "calculator": calculator,
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List all note files in the notes folder",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a note file from the notes folder",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "For example python.md"}
                },
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a math expression using + - * / and numbers",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "For example (12 + 8) * 3"}
                },
                "required": ["expression"],
            },
        },
    },
]


# ---------- Agent loop ----------
def run_agent(messages):
    for _ in range(MAX_STEPS):
        response = client.chat.completions.create(
            model=MODEL, messages=messages, tools=tools
        )
        msg = response.choices[0].message

        # Tool ki zaroorat nahi: ye final jawab hai
        if not msg.tool_calls:
            messages.append({"role": "assistant", "content": msg.content})
            return msg.content

        # Agent ne tools maange hain
        messages.append(
            {
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [
                    {
                        "id": c.id,
                        "type": "function",
                        "function": {
                            "name": c.function.name,
                            "arguments": c.function.arguments,
                        },
                    }
                    for c in msg.tool_calls
                ],
            }
        )
        for call in msg.tool_calls:
            name = call.function.name
            args = {}
            try:
                args = json.loads(call.function.arguments or "{}")
                result = TOOL_FUNCTIONS[name](**args)
            except Exception as error:
                result = f"Error: {error}"
            print(f"  [tool] {name} {args}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "Sorry, I could not finish this in the allowed number of steps."


def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("Notes Agent ready. Type 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in ("exit", "quit"):
            break
        if not question:
            continue
        messages.append({"role": "user", "content": question})
        print("Agent:", run_agent(messages))


if __name__ == "__main__":
    main()