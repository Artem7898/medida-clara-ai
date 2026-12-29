"""Run a fixed sample of single-site faults against synthetic tests in fresh directories."""

import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
TESTS = (
    "test_grouping.py",
    "test_splits.py",
    "test_context.py",
    "test_partition.py",
    "test_phrases.py",
    "test_mutations_regressions.py",
)


class Mutation(NamedTuple):
    name: str
    module: str
    before: str
    after: str


MUTATIONS = (
    Mutation("cm_scale", "domain", '"cm": 10,', '"cm": 100,'),
    Mutation("delta_sign", "domain", "total - subtotal", "subtotal - total"),
    Mutation(
        "round_delta", "domain", "delta = total - subtotal", "delta = round(total - subtotal, 0)"
    ),
    Mutation("height_as_total", "domain", 'm.role == "total"', 'm.role in {"total", "other"}'),
    Mutation("conflicts", "domain", "len(totals) > 1", "len(totals) > 2"),
    Mutation(
        "missing_unit",
        "domain",
        "if item.unit is None:",
        'if item.unit is None and item.role == "total":',
    ),
    Mutation("short_list", "domain", "count != len(parts)", "count < len(parts)"),
    Mutation(
        "unverified_list",
        "domain",
        "not facts.complete_partition or",
        "facts.complete_partition is False or",
    ),
    Mutation(
        "sum_positions", "domain", 'm.role == "section"', 'm.role in {"section", "reference"}'
    ),
    Mutation(
        "ignore_value",
        "source",
        "span.value != item.raw_value or span.unit != item.unit",
        "span.unit != item.unit",
    ),
    Mutation(
        "ignore_unit",
        "source",
        "span.value != item.raw_value or span.unit != item.unit",
        "span.value != item.raw_value",
    ),
    Mutation(
        "short_quote", "source", "span.start + len(span.quote) <= m.end()", "span.start < m.end()"
    ),
    Mutation(
        "unmatched_claim",
        "source",
        'raise SourceError("Copia cada número con su unidad literal una sola vez por mención.")',
        "continue",
    ),
    Mutation(
        "omit_unitless",
        "source",
        "not can_skip(text, s) for s in available",
        "s.unit is not None for s in available",
    ),
    Mutation(
        "unchecked_claim",
        "source",
        "facts.partition_evidence, facts.complete_partition,",
        "facts.partition_evidence, partition.complete,",
    ),
    Mutation("trust_model", "context", "label if hint is None else hint", "label"),
    Mutation("edge_as_section", "context", 'hint = "reference"', 'hint = "section"'),
    Mutation(
        "partial_as_full", "partition", "not partial if proof else None", "True if proof else None"
    ),
    Mutation(
        "assume_complete", "layout", "True if proof else None, count, start", "True, count, start"
    ),
    Mutation("uncertain_list", "layout", "if UNCERTAIN_LIST.search(plain):", "if False:"),
    Mutation(
        "negative_list", "layout", "missing.end()], False, count", "missing.end()], True, count"
    ),
    Mutation("document_as_width", "layout", "or DOCUMENT.search(left)", "or False"),
    Mutation("question_as_fact", "grouping", ' or "?" in c or "¿" in c', ""),
    Mutation("sum_excluded_side", "grouping", "EXCLUDED.search(c)", "False"),
    Mutation("split_doubt", "grouping", 'local[i - 1] = "unknown"', 'local[i - 1] = "section"'),
    Mutation(
        "ignore_part_width",
        "grouping",
        'and re.match(r"^\\s*de ancho\\b(?! total)", right)',
        "and False",
    ),
    Mutation("count_already_met", "splits", "sections >= count", "sections > count"),
    Mutation("pending_not_required", "splits", "or not PENDING.search(plain)", "or False"),
    Mutation("ignore_count_doubt", "splits", "or UNCERTAIN_LIST.search(plain)", "or False"),
    Mutation(
        "different_plan", "splits", 'or design.start("count") != observed.count_start', "or False"
    ),
    Mutation(
        "pending_as_partial", "splits", "design.end()], True, count", "design.end()], False, count"
    ),
    Mutation("ignore_list_intro", "splits", r'left = INTRO.sub(r"\1", left)', "left = left"),
    Mutation("ignore_size_label", "splits", 'left = AFTER_VALUE.sub("", left)', "left = left"),
    Mutation(
        "trust_declared_evidence",
        "source",
        "facts.partition_evidence, facts.complete_partition,",
        "partition.evidence, facts.complete_partition,",
    ),
)


def apply(folder: Path, mutation: Mutation) -> str:
    path = folder / "app" / f"{mutation.module}.py"
    original = path.read_text(encoding="utf8")
    if original.count(mutation.before) != 1 or mutation.before == mutation.after:
        raise ValueError("Expected one changed site / Se esperaba un único cambio")
    line = original[: original.index(mutation.before)].count("\n") + 1
    changed = original.replace(mutation.before, mutation.after, 1)
    compile(changed, str(path), "exec")
    path.write_text(changed, encoding="utf8")
    return f"app/{path.name}:{line}"


class Run(NamedTuple):
    site: str
    tests: list[str]
    failed: list[str]


def run(mutation: Mutation | None = None) -> Run:
    with TemporaryDirectory(prefix="medida-") as temp:
        folder = Path(temp)
        shutil.copytree(ROOT / "app", folder / "app", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "pyproject.toml", folder)
        (folder / "tests").mkdir()
        for name in TESTS:
            shutil.copy(ROOT / "tests" / name, folder / "tests")
        site = apply(folder, mutation) if mutation else "-"
        result = subprocess.run(
            [sys.executable, "-IB", "-m", "pytest", "-q", "--junitxml=tests.xml", "tests"],
            cwd=folder,
            env={
                **os.environ,
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                "PYTEST_ADDOPTS": "",
                "PYTEST_PLUGINS": "",
            },
            capture_output=True,
            text=True,
            timeout=45,
        )
        if result.returncode not in (0, 1):
            raise RuntimeError(result.stdout[-1200:] + result.stderr[-1200:])
        cases = ElementTree.parse(folder / "tests.xml").findall(".//testcase")
        tests = [f"{c.attrib['classname']}.{c.attrib['name']}" for c in cases]
        failed = [c.attrib["name"] for c in cases if c.find("failure") is not None]
        if (
            not tests
            or any(c.find("error") is not None or c.find("skipped") is not None for c in cases)
            or bool(failed) != bool(result.returncode)
        ):
            raise RuntimeError("Incomplete test run / Ejecución de pruebas incompleta")
        return Run(site, tests, failed)


ERRORS = (OSError, RuntimeError, ValueError, SyntaxError, ElementTree.ParseError)


def main() -> int:
    print("# Targeted mutation testing / Pruebas de mutación dirigidas\n")
    try:
        baseline = run()
        if baseline.failed:
            raise RuntimeError(", ".join(baseline.failed))
    except (*ERRORS, subprocess.TimeoutExpired) as error:
        print("Baseline failed / Falló la ejecución inicial", error, file=sys.stderr)
        return 2
    print(f"Baseline passed / Pruebas iniciales superadas — {len(baseline.tests)}\n")
    print(
        "| Mutation / Mutación | Site / Ubicación | Result / Resultado |"
        " First failure / Primer fallo |"
    )
    print("|---|---|---|---|")
    killed = survived = invalid = timeouts = 0
    for mutation in MUTATIONS:
        site = failure = "—"
        try:
            result = run(mutation)
            site = result.site
            if result.tests != baseline.tests:
                raise RuntimeError("Test selection changed / Cambió la selección de pruebas")
            if result.failed:
                killed += 1
                status = "Killed / Detectada"
                failure = f"`{result.failed[0].partition('[')[0]}`"
            else:
                survived += 1
                status = "Survived / Sobrevivió"
        except subprocess.TimeoutExpired:
            timeouts += 1
            status = "Timeout / Tiempo agotado"
        except ERRORS as error:
            invalid += 1
            status = "Invalid / Inválida"
            print(mutation.name, error, file=sys.stderr)
        print(f"| `{mutation.name}` | {site} | {status} | {failure} |", flush=True)

    valid = killed + survived
    print(
        f"\nKilled / Detectadas {killed} · Survived / Sobrevivientes {survived} · "
        f"Invalid / Inválidas {invalid} · Timeouts / Tiempos agotados {timeouts}"
    )
    if valid:
        print(
            f"\nScore on valid mutations / Puntuación sobre mutaciones válidas — "
            f"{killed}/{valid} ({killed / valid:.1%})"
        )
    if invalid or timeouts or not valid:
        return 2
    return int(survived > 0)


if __name__ == "__main__":
    sys.exit(main())
