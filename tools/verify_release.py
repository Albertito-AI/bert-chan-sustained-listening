"""Verify the 1 January 2027 design snapshot offline without modifying it."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
# The published manifest covers the 24 companion files, excluding the PDF.
MANIFEST = 'SHA256SUMS.txt'
PAPER = 'From_Discovery_to_Sustained_Listening.pdf'
MANIFEST_SHA256 = 'aa0a2946fda234472e865c511316bd627c5d9606ca4e025a45710cb33a074f4b'
PAPER_SHA256 = '1cd83c0335c07e7e85ff14bd7664cc088f92ab217d41e83b76203288a09d7e10'


class Mismatch(ValueError):
    """A release file or a reproduction result differs from the archived one."""


def checked(root: Path, relative: str, expected: str) -> bytes:
    path = root / relative
    if not path.is_file() or path.resolve() != path:
        raise Mismatch(f'Missing or linked file: {relative}')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise Mismatch(f'Checksum mismatch: {relative}')
    return data


def stage(root: Path, work: Path) -> tuple[int, dict[str, bytes]]:
    """Only run code and read observations from the verified design edition."""
    manifest = checked(root, MANIFEST, MANIFEST_SHA256)
    checked(root, PAPER, PAPER_SHA256)
    lines = manifest.decode('utf-8').splitlines()
    tables = {}
    for line in lines:
        digest, name = line.split('  ', 1)
        data = checked(root, name, digest)
        path = Path(name)
        if path.parent == Path('replication'):
            (work / path.name).write_bytes(data)
        elif path.parent == Path('replication/tables'):
            tables[path.name] = data
    return len(lines), tables


def compare(output: Path, tables: dict[str, bytes]) -> None:
    names = {path.name for path in output.iterdir()}
    if names != set(tables):
        raise Mismatch('The set of regenerated tables differs from the archive')
    for name, expected in sorted(tables.items()):
        if (output / name).read_bytes() != expected:
            raise Mismatch(f'Regenerated table differs: {name}')


def verify(root: Path = ROOT) -> dict:
    with tempfile.TemporaryDirectory(prefix='listening-') as temp:
        work = Path(temp)
        count, tables = stage(root.resolve(), work)
        commands = [
            ['-m', 'unittest', 'test_consistency', 'test_protocol', 'test_stress'],
            ['replicate.py', '--out', 'reproduced'],
            ['schedule_stress.py', '--out', 'reproduced'],
        ]
        for args in commands:
            subprocess.run([sys.executable, '-B', '-E', '-s', *args], cwd=work,
                           check=True, stdout=sys.stderr, timeout=60)
        compare(work / 'reproduced', tables)
    return {'edition': '1.0.0', 'manifest_files': count, 'paper_sha256': PAPER_SHA256,
            'protocol_tests': 'passed', 'identical_tables': sorted(tables)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='Output JSON on success')
    args = parser.parse_args()
    try:
        result = verify()
    except (Mismatch, OSError, subprocess.SubprocessError) as error:
        print(f'Verification failed: {error}', file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Edition {result['edition']} verified. PDF and {result['manifest_files']} "
              f"companion files match. All {len(result['identical_tables'])} tables "
              "were reproduced byte for byte.")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
