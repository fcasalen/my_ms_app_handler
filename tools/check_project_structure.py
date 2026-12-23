import sys
from pathlib import Path

# Git repository root
ROOT = Path(__file__).resolve().parent.parent

# Project name is the repository root directory name
project_name = ROOT.name

required_paths = [
    Path("src") / project_name,
    Path("tests"),
    Path("tools/fix_docstring_line_length.py"),
    Path(".gitignore"),
    Path(".pre-commit-config.yaml"),
    Path(".secrets.baseline"),
    Path("LICENSE"),
    Path("README.md"),
    Path("coverage_state.json"),
    Path("poetry.lock"),
    Path("pyproject.toml"),
]

missing = [path for path in required_paths if not (ROOT / path).exists()]

if missing:
    print("\nProject structure validation failed!")
    print("\nMissing files/folders:")

    for path in missing:
        print(f"  - {path}")

    sys.exit(1)

print("Project structure validation passed!")
