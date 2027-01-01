"""Isolated regression checks. Never change the published study or use real observations."""
from pathlib import Path
import shutil
import tempfile
import unittest

import verify_release as verify


class ArchiveChecks(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        names = [line.split('  ', 1)[1] for line in
                 (verify.ROOT / verify.MANIFEST).read_text().splitlines()]
        for name in (verify.PAPER, verify.MANIFEST, *names):
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(verify.ROOT / name, dest)

    def test_only_archived_files_are_run(self):
        # A local test outside the manifest should never enter the temporary replay.
        (self.root / 'replication/test_extra.py').write_text('raise RuntimeError()')
        result = verify.verify(self.root)
        self.assertEqual(result['manifest_files'], 24)
        self.assertEqual(len(result['identical_tables']), 7)
        self.assertFalse((self.root / 'replication/reproduced').exists())

    def test_edited_observations_fail_before_replay(self):
        fixture = self.root / 'replication/observations.csv'
        fixture.write_bytes(fixture.read_bytes() + b'synthetic\n')
        with self.assertRaisesRegex(verify.Mismatch, 'observations.csv'):
            verify.verify(self.root)

    def test_missing_paper_is_detected(self):
        (self.root / verify.PAPER).unlink()
        with self.assertRaisesRegex(verify.Mismatch, 'Missing'):
            verify.verify(self.root)

    def test_manifest_is_checked_before_paths_are_used(self):
        (self.root / verify.MANIFEST).write_text('invalid')
        with self.assertRaisesRegex(verify.Mismatch, 'Checksum mismatch'):
            verify.verify(self.root)

    def test_byte_change_missing_and_extra_table_are_detected(self):
        output = self.root / 'reproduced'
        output.mkdir()
        expected = {'one.csv': b'1\n'}
        with self.assertRaisesRegex(verify.Mismatch, 'set of regenerated'):
            verify.compare(output, expected)
        (output / 'one.csv').write_bytes(b'2\n')
        with self.assertRaisesRegex(verify.Mismatch, 'one.csv'):
            verify.compare(output, expected)
        (output / 'one.csv').write_bytes(b'1\n')
        (output / 'extra.csv').write_bytes(b'')
        with self.assertRaisesRegex(verify.Mismatch, 'set of regenerated'):
            verify.compare(output, expected)


if __name__ == '__main__':
    unittest.main()
