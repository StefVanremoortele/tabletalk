# Legacy Shim Cleanup Checklist

- [ ] Verify `scripts/find_legacy_imports.ps1` reports no legacy root import usage.
- [ ] Verify runtime smoke tests pass: `python main.py` and `python main.py --playground`.
- [ ] Delete all root-level shim modules listed in `docs/legacy-shims.md`.
- [ ] Re-run tests and lint checks after deletion.
- [ ] Update docs and quickstart references to remove shim references.