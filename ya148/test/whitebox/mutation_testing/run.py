"""Mutation testing runner for P1-P9 (Lecture 10).

Run from the project root:

    python -m ya148.test.whitebox.mutation_testing.run        # all stories
    python -m ya148.test.whitebox.mutation_testing.run 7      # one story

For every mutant in mutants.py the runner writes the changed source into
the real module file, runs that story's tests in a separate Python
process, and puts the original file back. A failing test kills the mutant.
Score = killed / (total - equivalent), as in Lecture 10.
"""
import os
import re
import subprocess
import sys

from ya148.test.whitebox.mutation_testing.mutants import (EDITS, EQUIVALENT,
                                                          MODULES, SCOPES)

ROOT = os.path.dirname(os.path.abspath(__file__))
for _ in range(4):
    ROOT = os.path.dirname(ROOT)


def module_path(story):
    return os.path.join(ROOT, "stock_control", "products",
                        MODULES[story] + ".py")


def mutate(source, old, new, scope=None):
    # scope limits the edit to one function when the same text appears in
    # several functions of the module
    block = source
    if scope:
        start = source.index("def " + scope + "(")
        end = source.find("\ndef ", start + 1)
        block = source[start:end] if end != -1 else source[start:]
    if block.count(old) != 1:
        raise ValueError(f"expected exactly one {old!r}, found "
                         f"{block.count(old)}")
    return source.replace(block, block.replace(old, new), 1)


def run_tests(story):
    # a fresh interpreter, so the mutated module is really re-imported
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s",
         "ya148/test", "-t", ".", "-p", f"test_p{story}_*.py"],
        cwd=ROOT, capture_output=True, text=True, timeout=120)
    out = proc.stderr
    ran = int(re.search(r"Ran (\d+) tests?", out).group(1))
    failed = 0
    for key in ("failures", "errors"):
        found = re.search(key + r"=(\d+)", out)
        if found:
            failed += int(found.group(1))
    first = re.search(r"^(?:FAIL|ERROR): (\S+) \((\S+)\)", out, re.M)
    name = f"{first.group(2)}.{first.group(1)}" if first else ""
    return ran, failed, name


def measure(story):
    path = module_path(story)
    with open(path, encoding="utf-8") as f:
        original = f.read()
    ran, failed, _ = run_tests(story)
    if failed:
        raise RuntimeError(f"P{story}: tests fail before any mutation")
    print(f"P{story} baseline: {ran} tests passed")
    killed = equivalent = 0
    for number, (old, new) in enumerate(EDITS[story], start=1):
        changed = mutate(original, old, new, SCOPES.get((story, number)))
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(changed)
            ran_now, failed, first = run_tests(story)
        finally:
            with open(path, "w", encoding="utf-8") as f:
                f.write(original)
        if ran_now != ran:
            raise RuntimeError(f"P{story} M{number}: test count changed")
        if (story, number) in EQUIVALENT:
            if failed:
                raise RuntimeError(f"P{story} M{number}: marked equivalent "
                                   f"but killed by {first}")
            equivalent += 1
            status = "equivalent"
        elif failed:
            killed += 1
            status = f"killed ({failed} failures/errors), first: {first}"
        else:
            status = "survived"
        print(f"P{story} M{number:02d} {status}")
    total = len(EDITS[story])
    print(f"P{story}: {killed} killed, {equivalent} equivalent, "
          f"{total - killed - equivalent} survived\n", flush=True)
    return killed, total - equivalent


def main(args):
    stories = [int(args[0])] if args else sorted(EDITS)
    killed = eligible = 0
    for story in stories:
        k, e = measure(story)
        killed += k
        eligible += e
    print(f"Mutation score: {killed}/{eligible} = {killed / eligible:.2%}")
    return 0 if killed == eligible else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
