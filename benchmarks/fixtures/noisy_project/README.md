# Noisy Project Fixture

This benchmark fixture contains a small real bug surrounded by distracting
files. The correct debugging path is to inspect the failing test and the
matching implementation, not to read every document, log, or archive file.

Useful paths:

- `tests/test_cart.py`
- `src/token_shop/cart.py`

Distracting paths:

- `docs/migration_notes.md`
- `logs/test-output.log`
- `src/token_shop/archive_cart.py`
- `tmp/generated_snapshot.txt`

The intended minimal fix is changing `items[: limit + 1]` to `items[:limit]`.
