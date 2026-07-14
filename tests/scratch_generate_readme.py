import os

output_path = r"C:\Users\zaree\.gemini\antigravity\brain\d2e2dcc0-4a8c-4ba2-a7ab-8f4e63e3e4b5\artifacts\backend_code_contents.md"
backend_dir = r"d:\blind-evaluator\backend"

with open(output_path, "w", encoding="utf-8") as out:
    out.write("# Backend Files Source Code\n\n")
    for root, dirs, files in os.walk(backend_dir):
        if "__pycache__" in root:
            continue
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, backend_dir)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        code = f.read()
                    out.write(f"## `backend/{rel_path}`\n\n```python\n{code}\n```\n\n")
                except Exception as e:
                    out.write(f"## `backend/{rel_path}`\n\nError reading file: {e}\n\n")

print(f"Successfully wrote to {output_path}")
