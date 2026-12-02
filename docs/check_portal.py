"""Verifica links Markdown locais e símbolos autodoc do portal."""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def heading_slugs(path: Path) -> set[str]:
    """Retorna âncoras Markdown geradas a partir dos títulos."""
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        title = re.sub(r"[`*_~]", "", match.group(1)).lower()
        slug = re.sub(r"[^\w\- ]", "", title, flags=re.UNICODE).strip().replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        slugs.add(slug if count == 0 else f"{slug}-{count}")
    return slugs


def check_links() -> tuple[int, list[str]]:
    """Verifica destinos e âncoras em links Markdown locais."""
    pages = [ROOT / "README.md", *ROOT.joinpath("docs").rglob("*.md")]
    errors: list[str] = []
    checked = 0
    for page in pages:
        excluded = page.name in {"learning-notes.md", "plan.md"}
        if excluded or "evidence" in page.relative_to(ROOT).parts:
            continue
        body = page.read_text(encoding="utf-8")
        for raw in re.findall(r"(?<!!)\[[^\]]*\]\(([^)]+)\)", body):
            target = raw.strip().split()[0].strip("<>")
            has_scheme = re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target)
            if not target or has_scheme or target.startswith("//"):
                continue
            path_text, _, fragment = target.partition("#")
            destination = (page.parent / path_text).resolve() if path_text else page
            checked += 1
            if not destination.exists():
                errors.append(f"{page.relative_to(ROOT)}: destino ausente: {target}")
            elif (
                fragment
                and destination.suffix.lower() == ".md"
                and fragment not in heading_slugs(destination)
            ):
                errors.append(f"{page.relative_to(ROOT)}: fragmento ausente: {target}")
    return checked, errors


def check_autodoc() -> tuple[int, list[str]]:
    """Confere existência e docstring dos símbolos listados em api.rst."""
    source = ROOT / "docs/api.rst"
    text = source.read_text(encoding="utf-8")
    blocks = re.findall(r"\.\. automodule:: ([\w.]+)\n((?:\s+:[^\n]*\n)*)", text)
    errors: list[str] = []
    checked = 0
    for module, options in blocks:
        members = re.search(r":members:\s*(.+)", options)
        if not members:
            continue
        module_path = ROOT / "src" / Path(*module.split(".")).with_suffix(".py")
        tree = ast.parse(module_path.read_text(encoding="utf-8"))
        definitions = {
            node.name: node
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        }
        for name in [item.strip() for item in members.group(1).split(",")]:
            node = definitions.get(name)
            if node is None:
                errors.append(f"{module_path.relative_to(ROOT)}: símbolo ausente: {name}")
            elif not ast.get_docstring(node):
                errors.append(f"{module_path.relative_to(ROOT)}: docstring ausente: {name}")
            else:
                checked += 1
    return checked, errors


def main() -> int:
    """Executa as verificações e informa contagens."""
    links, link_errors = check_links()
    symbols, api_errors = check_autodoc()
    errors = link_errors + api_errors
    print(f"links locais/fragments: {links}; símbolos/docstrings autodoc: {symbols}")
    if errors:
        print("\n".join(errors))
        return 1
    print("PASSOU")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
