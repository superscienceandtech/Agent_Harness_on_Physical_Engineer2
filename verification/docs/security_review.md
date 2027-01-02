# Security review of the verifier (1 Jan 2027)

Scope: the `verification/` folder only. Method: text search for risky calls and
secret-like words, plus reading the code. This is not a professional audit.

## Checked

| Question | Result |
|---|---|
| Passwords, tokens or private keys in the files | None found by text search |
| `eval`, `exec`, `pickle`, `subprocess`, `os.system`, `yaml.load` | None found |
| Network access in the code | None seen |
| Data used | Synthetic only |
| Huge or deeply nested input | Huge numbers and deep JSON give FAIL or UNKNOWN. Files over 5 MB are not loaded |
| Repeated JSON keys and NaN | Rejected by `check_deliverable` |

## Open risks

| Risk | Severity | Suggested action |
|---|---|---|
| Report messages repeat input values, so private data in an input would be copied into reports | Medium | Use synthetic data only, or hide values before sharing |
| Size limit applies to files only, not to data passed directly in Python | Low | Limit size in the caller |
| Dependency versions are not fixed and were not scanned for known weaknesses | Medium | Pin versions and run an audit tool |
| File and report paths are trusted as given | Low | Callers must not pass paths from untrusted input |
