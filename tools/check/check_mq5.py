#!/usr/bin/env python3
"""Static checks for .mq5 files. This is NOT a compiler."""
import pathlib, re, sys

TOKEN = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.S)

def check(path):
    errors = []
    src = path.read_text(encoding="utf-8-sig")
    code = TOKEN.sub(" ", src)
    stack, pairs = [], {")": "(", "]": "[", "}": "{"}
    for ch in code:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs and (not stack or stack.pop() != pairs[ch]):
            errors.append(f"unbalanced '{ch}'")
            break
    else:
        if stack:
            errors.append(f"unclosed {stack[-3:]}")
    name = re.search(r"_v(\d+)_(\d+)$", path.stem)
    prop = re.search(r'^\s*#property\s+version\s+"(\d+)\.(\d+)"', src, re.M)
    if not name:
        errors.append("file name lacks _vX_YY")
    elif not prop:
        errors.append("missing #property version")
    elif name.groups() != prop.groups():
        errors.append(f"name v{'.'.join(name.groups())} != property {'.'.join(prop.groups())}")
    return errors

def main():
    root = pathlib.Path(__file__).resolve().parents[2]
    files = sorted(root.rglob("*.mq5"))
    failed = 0
    for f in files:
        errs = check(f)
        failed += bool(errs)
        print(("FAIL " if errs else "ok   ") + str(f.relative_to(root)) + ("  " + "; ".join(errs) if errs else ""))
    print(f"{len(files)} files, {failed} failed")
    return 1 if failed or not files else 0

if __name__ == "__main__":
    sys.exit(main())
