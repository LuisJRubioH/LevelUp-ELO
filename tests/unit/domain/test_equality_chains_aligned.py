"""Equality chains in lessons go one step per line, aligned at the = (owner, 2026-12-24).

A formula with several = written in one run («$f'(x)=2x\\cdot 2=4x$») is hard to follow and, on a
phone, runs past the screen. The lesson writes it as `\\begin{aligned}…\\end{aligned}`, one step
per line with the = under each other; the frontend draws it as a block of its own
(`MathText`, D5). A few formulas with two = are not steps and stay on one line: they are listed
here with the reason.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LESSON_FILES = sorted((ROOT / "Implementacion" / "fichas_10_11").glob("*.md")) + sorted(
    (ROOT / "src" / "domain" / "learning" / "nodes").glob("*.py")
)

# Not a chain of steps: two names for one thing, a proportion, a substitution, or an answer
# option (an option is one line, like the options beside it).
NOT_STEPS = {
    ("C11.P4_movimiento_y_razon_de_cambio.md", "a(t)=v'(t)=s''(t)"),
    ("T10.I4_angulo_doble_y_medio.md", "A=B=x"),
    ("T10.O0_cuando_no_hay_angulo_recto.md", "c=AB=100"),
    ("T10.O0_cuando_no_hay_angulo_recto.md", r"\frac{a}{\operatorname{sen}A}"),
    ("T10.O1_ley_del_seno.md", r"\frac{a}{\operatorname{sen}A}"),
    ("l03_traduccion.py", r"c=8\Rightarrow"),
    ("r01_razones.py", r"4\cdot 9=6\cdot 6=36"),
    ("r01_razones.py", r"5\cdot 24=8\cdot 15=120"),
}

_MATH = re.compile(r"\$\$(.+?)\$\$|(?<!\\)\$((?:\\\$|[^$])+?)(?<!\\)\$")


def _top_level_equals(math: str) -> int:
    """The = at depth 0, outside braces, brackets, \\left…\\right and \\text{…}."""
    math = re.sub(r"\\text\{[^}]*\}", "", math)
    math = math.replace(r"\left", "(").replace(r"\right", ")")
    depth = count = 0
    for ch in math:
        if ch in "{([":
            depth += 1
        elif ch in "})]":
            depth -= 1
        elif ch == "=" and depth == 0:
            count += 1
    return count


def _several_equations(math: str) -> bool:
    """`x=2,\\ y=5` or `s=r\\theta \\qquad A=…`: separate equations, not one chain."""
    if r"\qquad" in math:
        return True
    depth = 0
    for i, ch in enumerate(math):
        if ch in "{([":
            depth += 1
        elif ch in "})]":
            depth -= 1
        elif ch == "," and depth == 0 and (i == 0 or math[i - 1] != "\\") and "=" in math[i:]:
            return True
    return False


def test_equality_chains_are_aligned_one_step_per_line():
    run_on = []
    for path in LESSON_FILES:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in _MATH.finditer(line):
                math = match.group(1) if match.group(1) is not None else match.group(2)
                if r"\begin{" in math or _top_level_equals(math) < 2:
                    continue
                if _several_equations(math.rstrip(" .,;")):
                    continue
                if any(path.name == name and part in math for name, part in NOT_STEPS):
                    continue
                run_on.append(f"{path.name}:{number}: ${math}$")
    assert not run_on, "write these with \\begin{aligned}, one step per line:\n" + "\n".join(run_on)


def test_an_aligned_line_never_starts_with_a_letter_right_after_the_break():
    """`\\\\x` would reach the student as `\\x`: the frontend reads a doubled backslash before a
    letter as a JSON escape and drops one (`normalizeLatex`). Write `\\\\ x`."""
    glued = []
    for path in LESSON_FILES:
        text = path.read_text(encoding="utf-8")
        for block in re.findall(r"\\begin\{aligned\}.*?\\end\{aligned\}", text):
            if re.search(r"\\\\[A-Za-z]", block):
                glued.append(f"{path.name}: {block}")
    assert not glued, "\n".join(glued)
