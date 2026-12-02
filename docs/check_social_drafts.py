"""Valida estrutura e tamanho dos rascunhos editoriais F5-05."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTS = (
    Path("docs/linkedin/01.md"),
    Path("docs/linkedin/02.md"),
    Path("docs/linkedin-03.md"),
    Path("docs/linkedin-04.md"),
    Path("docs/linkedin-05.md"),
)


def post_body(path: Path) -> str:
    """Extrai texto do post, sem título, metadados e nota de rascunho."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()[1:]
    body: list[str] = []
    for line in lines:
        if line.startswith("**Status:**"):
            continue
        if line.startswith("Rascunho local,"):
            break
        body.append(line)
    return "\n".join(body).strip()


def main() -> int:
    """Verifica posts, carrossel e duração do roteiro."""
    errors: list[str] = []
    for path in POSTS:
        text = post_body(path)
        count = len(text)
        print(f"{path}: {count} caracteres")
        if not 600 <= count <= 1400:
            errors.append(f"{path}: fora da faixa 600–1400 ({count})")
        if "?" not in text:
            errors.append(f"{path}: CTA em forma de pergunta ausente")
        if not re.search(r"^#[\wÀ-ÿ]+(?:\s+#[\wÀ-ÿ]+)*$", text, flags=re.MULTILINE):
            errors.append(f"{path}: linha de hashtags ausente")

    carousel = ROOT / "docs/linkedin-carrossel.md"
    slide_titles = re.findall(
        r"^## Slide \d+", carousel.read_text(encoding="utf-8"), re.MULTILINE
    )
    slide_count = len(slide_titles)
    print(f"carrossel: {slide_count} slides")
    if slide_count != 5:
        errors.append(f"carrossel: esperados 5 slides, encontrados {slide_count}")

    demo = (ROOT / "docs/demo.md").read_text(encoding="utf-8")
    intervals = [tuple(map(int, item)) for item in re.findall(r"\|\s*(\d+)–(\d+) s\s*\|", demo)]
    duration = intervals[-1][1] if intervals else 0
    contiguous = bool(intervals) and intervals[0][0] == 0 and all(
        left[1] == right[0] for left, right in zip(intervals, intervals[1:])
    )
    print(f"roteiro de vídeo: {duration} segundos")
    if not contiguous or not 30 <= duration <= 60:
        errors.append("roteiro: intervalos precisam ser contínuos e somar 30–60 segundos")

    if errors:
        print("\n".join(errors))
        return 1
    print("PASSOU")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
