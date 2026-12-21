"""Run from the repository root after building the examples."""

import argparse
import difflib
import json
from importlib.metadata import version as package_version
import re
import shlex
import subprocess
import sys
from pathlib import Path


def compare(label, expected, actual):
    if expected != actual:
        diff = difflib.unified_diff(expected.splitlines(), actual.splitlines(),
                                    'expected', 'actual', lineterm='')
        sys.exit(f"{label}\n" + "\n".join(diff))
    print(f"OK  {label}")


def declarations(text):
    # The reference omits CAPSTONE_EXPORT and wraps long declarations.
    pattern = r"^([\w *]+CAPSTONE_API\s+cs_\w+\([^;]+\);)"
    signatures = [re.sub(r"\s+", "", s) for s in re.findall(pattern, text, re.M)]
    return "\n".join(sorted(signatures))


def header_rows(header, x86):
    """Parameter names and field declarations covered by reference tables."""
    rows = {}
    fields = {}
    signatures = r'CAPSTONE_API\s+\*?(cs_\w+)\)?\(([^;]*)\);'
    for name, args in re.findall(signatures, header):
        if args.strip() == 'void':
            continue
        rows[name] = [re.search(r'\w+$', arg.strip())[0] for arg in args.split(',')]

    declarations = re.sub(r'//[^\n]*|/\*.*?\*/', '', header + '\n' + x86, flags=re.S)
    # These structs use one declarator per field, including anonymous union members.
    field = re.compile(r'^\s*((?:(?:const|unsigned|struct)\s+)?\w+)\s+'
                       r'(\*?)\s*(\w+)\s*(\[\w+\])?\s*;', re.M)
    for name in ('cs_insn', 'cs_detail', 'cs_opt_mnem', 'cs_opt_skipdata', 'cs_opt_mem',
                 'cs_x86', 'cs_x86_op', 'x86_op_mem', 'cs_x86_encoding'):
        body = re.search(rf'typedef struct {name}\s*{{(.*?)}}\s*{name};', declarations, re.S)
        if not body:
            sys.exit(f"Missing declaration for {name}")
        rows[name] = re.findall(r'(\w+)\s*(?:\[\w+\])?\s*;', body[1])
        fields[name] = {member: ctype + (' *' if pointer else '') + size
                        for ctype, pointer, member, size in field.findall(body[1])}
        if sorted(fields[name]) != sorted(rows[name]):
            sys.exit(f"Could not parse every field type in {name}: {rows[name]} / {fields[name]}")
    return rows, fields


def check_tables(root, reference, rows, fields):
    sections = re.split(r'^#{2,3} ((?:cs_|x86_)\w+)[^\n]*\n', reference, flags=re.M)
    sections = dict(zip(sections[1::2], sections[2::2]))
    for name, expected in rows.items():
        section = sections.get(name, '')
        names = re.findall(r'^\| `([a-z_]\w*)` \|', section, re.M)
        if name == 'cs_detail':
            names += re.findall(r'^\| `CS_ARCH_\w+` \| `(\w+)` \|', section, re.M)
        if sorted(names) != sorted(expected):
            sys.exit(f"{root}/{name}: expected {expected}, found {names}")
        if name in fields:
            types = dict(re.findall(r'^\| `(\w+)` \| `([^`]+)` \|', section, re.M))
            if name == 'cs_detail':
                types.update(re.findall(r'^\| `CS_ARCH_\w+` \| `(\w+)` \| \[`(\w+)`\]', section, re.M))
            for member, ctype in fields[name].items():
                if types.get(member) != ctype:
                    sys.exit(f"{root}/{name}.{member}: expected {ctype}, found {types.get(member)}")
    print(f"OK  {root} parameters, field names and types")


def pages(root):
    return {p.relative_to(root) for section in ('guide', 'api', 'python')
            for p in (root / section).rglob('*.md')}


parser = argparse.ArgumentParser()
parser.add_argument("prefix", type=Path, help="Capstone installation prefix")
versions = json.loads(subprocess.check_output(['node', 'scripts/site.mjs', 'versions']))
parser.add_argument('edition', choices=versions, nargs='?', default='v5')
args = parser.parse_args()
prefix = args.prefix.resolve()
stage = Path('build') / args.edition
subprocess.run(['node', 'scripts/site.mjs', 'prepare', args.edition], check=True)
header = (prefix / 'include/capstone/capstone.h').read_text()
# Check the default names, without opt-in compatibility typedefs.
header = re.sub(r'#ifdef CAPSTONE_(?:AARCH64|SYSTEMZ)_COMPAT_HEADER[^#]*#else([^#]*)#endif', r'\1', header)
expected = declarations(header)
rows, fields = header_rows(header, (prefix / 'include/capstone/x86.h').read_text())
if not expected:
    sys.exit("No public declarations found in capstone.h")

docs = stage / "docs"
entry = versions[args.edition]
numbers = [re.search(rf'^#define {key}\s+(\d+)', header, re.M)[1]
           for key in ('CS_API_MAJOR', 'CS_API_MINOR', 'CS_VERSION_EXTRA')]
compare("Header version", entry['headerVersion'], '.'.join(numbers))
compare("Python package", entry['pythonVersion'], package_version('capstone'))
for page in docs.rglob('*.md'):
    text = page.read_text()
    if any(v["tag"] in text for v in versions.values()):
        sys.exit(f"Use @capstone-tag@ instead of pinning {page}")

compare("Translated pages", "\n".join(map(str, sorted(pages(docs)))),
        "\n".join(map(str, sorted(pages(docs / 'zh')))))
for root in (docs, docs / 'zh'):
    reference = "\n".join(p.read_text() for p in (root / 'api').glob('*.md'))
    compare(f"{root}/api declarations", expected, declarations(reference))
    check_tables(root, reference, rows, fields)


def check_example(command, output):
    actual = subprocess.check_output(command, text=True)
    compare(str(command[-1]), output.read_text(), actual)


for program, output in [('decode', 'decode'), ('iterate', 'decode'), ('skipdata', 'skipdata')]:
    check_example([stage / "bin" / program], stage / f"examples/{output}.txt")

for script in sorted((stage / 'examples').rglob('*.py')):
    check_example([sys.executable, script], script.with_suffix('.txt'))


# Compare adjacent command/output blocks. Run only cstool, without a shell.
transcript = re.compile(r"```sh\n((?:cstool [^\n]+\n)+)```\s*```text\n(.*?)```", re.S)
for path in docs.rglob('*.md'):
    for commands, output in transcript.findall(path.read_text()):
        lines = []
        for command in commands.splitlines():
            args = shlex.split(command)[1:]
            proc = subprocess.run([prefix / "bin/cstool", *args], text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if proc.returncode and not output.startswith("ERROR:"):
                sys.exit(f"{command}\n{proc.stdout}")
            lines.append(proc.stdout)
        compare(f"{path} {commands.strip()}", " ".join(output.split()),
                " ".join(" ".join(lines).split()))
