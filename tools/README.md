# Verify the published listening study

From the repository root, run this command with Python 3.11 or later and a system time-zone database.

```sh
python3 -B tools/verify_release.py
```

The verifier checks the PDF and the 24 files listed in the [companion manifest](../SHA256SUMS.txt) for edition 1.0.0. It runs the 23 protocol tests in a fresh temporary directory, regenerates all seven tables and compares their bytes with the published files. This checks the planned calendar and protocol. The design snapshot contains no measured listening response.

Only verified inputs go into the replay. The original tables stay untouched. Keep new account data outside the repository. Even a single extra row in the published observation template stops this check before any analysis runs.

Use `--json` for a machine-readable success report. Test progress and failures go to standard error. The command exits with a non-zero status on a mismatch or execution error. If your checkout converts line endings, compare it with an unmodified archive before treating a mismatch as a change to the research.

The expected digests in the verifier refer to the repository edition dated 1 January 2027. They detect file drift relative to that edition. A later publication should receive a separate, independently reviewed baseline.

To run the five regression tests for the verifier itself, use

```sh
python3 -B -m unittest discover -s tools -p 'test_verify_release.py'
```
