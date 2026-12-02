"""Protege a independência das regras de domínio."""

import ast
import sys
from importlib.util import resolve_name
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[2] / "src" / "climatewatch"


def test_domain_imports_only_standard_library_or_domain() -> None:
    """Rejeita imports das outras camadas e dependências externas no domínio."""
    violations = []
    for path in sorted((PACKAGE / "domain").rglob("*.py")):
        package = ".".join(("climatewatch", *path.parent.relative_to(PACKAGE).parts))
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    relative = "." * node.level + (node.module or "")
                    module = resolve_name(relative, package)
                else:
                    module = node.module or ""
                names = (
                    [f"climatewatch.{alias.name}" for alias in node.names]
                    if module == "climatewatch"
                    else [module]
                )
            else:
                continue
            for name in names:
                if name == "climatewatch.domain" or name.startswith("climatewatch.domain."):
                    continue
                if name.split(".")[0] not in sys.stdlib_module_names:
                    violations.append(f"{path.relative_to(PACKAGE)}:{node.lineno}: {name}")
    assert not violations, "\n".join(violations)
