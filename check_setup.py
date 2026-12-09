from pathlib import Path
import ast
for path in Path("nexus").glob("*.py"):
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
print("Python syntax check passed.")
