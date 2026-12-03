"""Julga as soluções contra os testes e sincroniza as caixas de status do mapeamento.md.

Convenções:
  solução: <ano>/<ano>_<LETRA>.<ext>       (ex.: 2026/2026_F.cpp)
  testes:  <ano>/tests/<LETRA>/<k>.in e <k>.out

Uma linha da tabela fica [x] só quando a solução existe e passa em todos os testes.
Sai com código 1 se alguma solução falhar ou não tiver testes.
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAPEAMENTO = ROOT / "mapeamento.md"
SOLUTION = re.compile(r"^(\d{4})_([A-Z])\.(c|cpp|py|java)$")
ROW = re.compile(r"^\| \[( |x)\] \| (\d{4})[^|]*\| \*\*([A-Z])\*\* \|")
TIME_LIMIT = 10  # segundos por teste


def build(src: Path, workdir: Path) -> list[str]:
    """Compila a solução (se preciso) e devolve o comando para executá-la."""
    ext = src.suffix
    if ext == ".cpp":
        exe = workdir / "sol"
        subprocess.run(["g++", "-std=c++20", "-O2", "-o", str(exe), str(src)], check=True)
        return [str(exe)]
    if ext == ".c":
        exe = workdir / "sol"
        subprocess.run(["gcc", "-std=c17", "-O2", "-o", str(exe), str(src), "-lm"], check=True)
        return [str(exe)]
    if ext == ".py":
        return [sys.executable, str(src)]
    if ext == ".java":
        code = src.read_text(encoding="utf-8")
        m = re.search(r"public\s+class\s+(\w+)", code)
        cls = m.group(1) if m else "Main"
        (workdir / f"{cls}.java").write_text(code, encoding="utf-8")
        subprocess.run(["javac", "-d", str(workdir), str(workdir / f"{cls}.java")], check=True)
        return ["java", "-cp", str(workdir), cls]
    raise ValueError(f"extensão não suportada: {ext}")


def same(expected: str, actual: str) -> bool:
    """Compara por tokens, ignorando espaços e quebras de linha extras."""
    return expected.split() == actual.split()


def judge(src: Path, tests: Path) -> tuple[bool, str]:
    cases = sorted(tests.glob("*.in"), key=lambda p: (len(p.stem), p.stem)) if tests.is_dir() else []
    if not cases:
        return False, f"sem testes em {tests.relative_to(ROOT)}"
    with tempfile.TemporaryDirectory() as tmp:
        try:
            cmd = build(src, Path(tmp))
        except subprocess.CalledProcessError:
            return False, "erro de compilação"
        except FileNotFoundError as e:
            return False, f"compilador não encontrado ({e})"
        for case in cases:
            expected = case.with_suffix(".out").read_text(encoding="utf-8")
            try:
                run = subprocess.run(cmd, input=case.read_text(encoding="utf-8"),
                                     capture_output=True, text=True, timeout=TIME_LIMIT)
            except subprocess.TimeoutExpired:
                return False, f"teste {case.stem}: tempo limite excedido"
            if run.returncode != 0:
                return False, f"teste {case.stem}: erro de execução (código {run.returncode})"
            if not same(expected, run.stdout):
                return False, (f"teste {case.stem}: resposta errada\n"
                               f"  esperado: {expected.split()}\n  obtido:   {run.stdout.split()}")
    return True, f"{len(cases)} teste(s) ok"


def main() -> int:
    passed: set[tuple[str, str]] = set()
    failed = False
    for src in sorted(ROOT.glob("[0-9][0-9][0-9][0-9]/*")):
        m = SOLUTION.match(src.name)
        if not m or m.group(1) != src.parent.name:
            continue
        year, letter = m.group(1), m.group(2)
        ok, msg = judge(src, src.parent / "tests" / letter)
        print(f"{'PASS' if ok else 'FAIL'} {src.relative_to(ROOT).as_posix()}: {msg}")
        if ok:
            passed.add((year, letter))
        else:
            failed = True

    text = MAPEAMENTO.read_text(encoding="utf-8")
    lines = text.split("\n")
    for i, line in enumerate(lines):
        m = ROW.match(line)
        if m:
            mark = "x" if (m.group(2), m.group(3)) in passed else " "
            lines[i] = f"| [{mark}]" + line[len("| [ ]"):]
    new = "\n".join(lines)
    if new != text:
        MAPEAMENTO.write_text(new, encoding="utf-8", newline="")
        print("mapeamento.md atualizado")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
