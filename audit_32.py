import ast
from pathlib import Path

targets = [
    "jarvis.py",
    "modules/legendary_brain.py",
    "modules/auto_gaming.py",
    "modules/game_creator.py",
    "modules/phone_tracker.py",
    "modules/advanced_features.py",
]

for rel in targets:
    p = Path(rel)
    if not p.exists():
        print(f"[MISSING] {rel}")
        continue
    src = p.read_text(encoding="utf-8", errors="ignore")
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        print(f"[SYNTAX ERROR] {rel}: {e}")
        continue

    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    empty_or_stub = []
    for fn in funcs:
        body = fn.body
        # Check if function only has pass, ellipsis, or a single print/return
        if len(body) == 1 and isinstance(body[0], (ast.Pass, ast.Expr)) and (
            isinstance(body[0], ast.Pass) or isinstance(body[0].value, ast.Constant)
        ):
            empty_or_stub.append(fn.name)

    print(f"=== {rel} ===")
    print(f"  Total functions: {len(funcs)} | Minimal/Stub-like functions: {len(empty_or_stub)}")
    if empty_or_stub:
        print(f"  Check these: {', '.join(empty_or_stub[:15])}")
