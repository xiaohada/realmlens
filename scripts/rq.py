#!/usr/bin/env python3
"""RealmQuality client: turn repository evidence into a reviewable score, then submit it.

The on-chain realm stores assessments. This tool supplies the off-chain half:
it counts what is actually in a repository, prints the evidence next to each
proposed dimension, and produces the exact gnokey command needed to record the
review. The proposed numbers are a starting point for a human reviewer, not a
verdict: the realm has no access to repository contents and cannot check them.

Usage:
    python scripts/rq.py inspect . --subject gno.land/r/demo/counter
    python scripts/rq.py fingerprint gno.land/r/demo/counter g1... 80 70 90 100 "note"
    python scripts/rq.py query
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

REGISTRY = "gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry"
RPC = "https://rpc.onyx.testnets.gno.land:443"
CHAIN_ID = "onyx-1"


@dataclass
class Evidence:
    test_files: list[str]
    test_funcs: int
    ci_test: bool
    readme_lines: int
    limits_section: bool
    fenced_commands: int
    git_remote: str
    ci_workflows: int
    readme_mentions_gno_test: bool
    pkgpaths: list[str]

    @property
    def test_dirs(self) -> int:
        return len({str(Path(p).parent) for p in self.test_files})


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _git_remote(root: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=5,
        )
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def scan_repo(root: Path) -> Evidence:
    """Collect countable signals from a local repository. No network access."""
    test_files: list[str] = []
    test_funcs = 0
    for p in sorted(root.rglob("*_test.gno")):
        if ".git" in p.parts:
            continue
        test_files.append(str(p.relative_to(root)).replace("\\", "/"))
        test_funcs += len(re.findall(r"(?m)^func\s+Test\w*\s*\(", _read(p)))

    workflows = sorted((root / ".github" / "workflows").glob("*.y*ml"))
    workflow_text = "\n".join(_read(p) for p in workflows)
    ci_test = bool(re.search(r"(?m)gno[\"']?\s+test\b", workflow_text))

    readme = ""
    for name in ("README.md", "readme.md", "README.MD"):
        if (root / name).exists():
            readme = _read(root / name)
            break

    return Evidence(
        test_files=test_files,
        test_funcs=test_funcs,
        ci_test=ci_test,
        readme_lines=len(readme.splitlines()),
        limits_section=bool(re.search(r"(?mi)^#{1,3}\s+limits?\b", readme)),
        fenced_commands=len(re.findall(r"(?ms)^```(?:sh|bash|shell)\n.*?^```", readme)),
        git_remote=_git_remote(root),
        ci_workflows=len(workflows),
        readme_mentions_gno_test="gno test" in readme,
        pkgpaths=sorted(set(re.findall(r"gno\.land/[rp]/[\w/~.-]+", readme))),
    )


def propose_scores(ev: Evidence) -> dict[str, int]:
    """Deterministic, documented rules. Each rule maps to an observable signal."""
    tests = 0
    if ev.test_files:
        tests += 40
        if ev.test_funcs >= 5:
            tests += 15
        if ev.test_funcs >= 10:
            tests += 15
        if ev.ci_test:
            tests += 15
        if ev.test_dirs >= 2:
            tests += 15

    docs = 0
    if ev.readme_lines:
        docs += 40
        if ev.readme_lines >= 80:
            docs += 20
        if ev.limits_section:
            docs += 20
        if ev.fenced_commands:
            docs += 20

    repro = 0
    if ev.git_remote:
        repro += 40
    if ev.ci_workflows:
        repro += 30
    if ev.readme_mentions_gno_test:
        repro += 30

    deployment = 50 if ev.pkgpaths else 0

    return {
        "tests": min(tests, 100),
        "docs": min(docs, 100),
        "repro": min(repro, 100),
        "deployment": min(deployment, 100),
    }


def canonical_field(key: str, value: str) -> str:
    # Gno's len(string) counts UTF-8 bytes; match it explicitly.
    return f"{key}={len(value.encode('utf-8'))}:{value}|"


def canonical(subject: str, reviewer: str, tests: int, docs: int,
              repro: int, deployment: int, note: str) -> str:
    """Byte-for-byte identical to score.gno's canonical()."""
    return "".join([
        canonical_field("subject", subject),
        canonical_field("reviewer", reviewer),
        canonical_field("tests", str(tests)),
        canonical_field("docs", str(docs)),
        canonical_field("repro", str(repro)),
        canonical_field("deployment", str(deployment)),
        canonical_field("note", note),
    ])


def fingerprint(subject: str, reviewer: str, tests: int, docs: int,
                repro: int, deployment: int, note: str) -> str:
    data = canonical(subject, reviewer, tests, docs, repro, deployment, note)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def total(tests: int, docs: int, repro: int, deployment: int) -> int:
    return (tests * 30 + docs * 15 + repro * 25 + deployment * 30) // 100


def render_evidence(ev: Evidence, scores: dict[str, int], subject: str,
                    reviewer: str, note: str) -> str:
    fp = fingerprint(subject, reviewer, scores["tests"], scores["docs"],
                     scores["repro"], scores["deployment"], note)
    sc = total(scores["tests"], scores["docs"], scores["repro"], scores["deployment"])
    lines = [
        f"subject  {subject}",
        f"reviewer {reviewer or '(set from your gnokey key at submit time)'}",
        "",
        "dimension    score  evidence",
        "tests        " + f"{scores['tests']:>3}" + f"   {len(ev.test_files)} test files, {ev.test_funcs} test funcs, {ev.test_dirs} package(s), CI={ev.ci_test}",
        "docs         " + f"{scores['docs']:>3}" + f"   README {ev.readme_lines} lines, Limits={ev.limits_section}, command blocks={ev.fenced_commands}",
        "repro        " + f"{scores['repro']:>3}" + f"   remote={'yes' if ev.git_remote else 'no'}, CI={ev.ci_workflows}, gno test in README={ev.readme_mentions_gno_test}",
        "deployment   " + f"{scores['deployment']:>3}" + f"   pkgpath in README={bool(ev.pkgpaths)}",
        "",
        f"proposed total  {sc}/100",
        f"fingerprint     {fp}",
        "",
        "Submit with gnokey (one -args per argument):",
        "  gnokey maketx call \\",
        f'    -pkgpath "{REGISTRY}" -func Submit \\',
        f'    -args "{subject}" -args {scores["tests"]} -args {scores["docs"]} \\',
        f'    -args {scores["repro"]} -args {scores["deployment"]} \\',
        f'    -args "{note}" \\',
        f"    -gas-fee 20000ugnot -gas-wanted 15000000 -chainid {CHAIN_ID} \\",
        f"    -remote {RPC} <key-name>",
        "",
        "The fingerprint above uses the reviewer string shown at the top. If you",
        "submit from a different key, recompute it with that key's g1 address.",
        "These scores are proposed from repository signals; a reviewer should",
        "read the code before submitting.",
    ]
    return "\n".join(lines)


def query() -> str:
    try:
        out = subprocess.run(
            ["gnokey", "query", "vm/qrender", "-data", f"{REGISTRY}:", "-remote", RPC],
            capture_output=True,
            text=True,
            timeout=40,
        )
        return (out.stdout or out.stderr).strip()
    except (OSError, subprocess.SubprocessError) as exc:
        return f"query failed: {exc}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("inspect", help="scan a local repo and print proposed scores")
    p.add_argument("path", nargs="?", default=".")
    p.add_argument("--subject", required=True, help="pkgpath of the realm under review")
    p.add_argument("--reviewer", default="", help="g1 address of the reviewer")
    p.add_argument("--note", default="repository signals checked with rq.py")

    p = sub.add_parser("fingerprint", help="compute the same SHA-256 as score.gno")
    p.add_argument("subject")
    p.add_argument("reviewer")
    p.add_argument("tests", type=int)
    p.add_argument("docs", type=int)
    p.add_argument("repro", type=int)
    p.add_argument("deployment", type=int)
    p.add_argument("note")

    sub.add_parser("query", help="read the live leaderboard from Onyx")

    args = ap.parse_args()
    if args.cmd == "inspect":
        root = Path(args.path).resolve()
        if not root.is_dir():
            raise SystemExit(f"not a directory: {root}")
        ev = scan_repo(root)
        print(render_evidence(ev, propose_scores(ev), args.subject, args.reviewer, args.note))
    elif args.cmd == "fingerprint":
        print(fingerprint(args.subject, args.reviewer, args.tests, args.docs,
                          args.repro, args.deployment, args.note))
    else:
        print(query())


if __name__ == "__main__":
    main()
