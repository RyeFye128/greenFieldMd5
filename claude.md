# Project Title

This project is a data integrity solution aimed at verifying the contents of files across file ops.

## Getting Started


### Prerequisites

What things you need to install the software and how to install them.

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Project Structure

```
src/        - Source code (file ops + SHA-256 verification + ADLS Gen2 backend)
helpers/    - Shared utilities. Anything that violates DRY goes here.
tests/      - Test suites, categorized by level (see below)
```

## Running the tests

Tests live in `tests/` and are categorized into four levels:

| Level | Path        | Scope                                                  |
|-------|-------------|--------------------------------------------------------|
| L0    | `tests/L0/` | Unit tests — isolated, fast, mocked dependencies       |
| L1    | `tests/L1/` | Component tests — single module w/ real internal deps  |
| L2    | `tests/L2/` | Integration tests — multiple modules / mocked backends |
| L3    | `tests/L3/` | End-to-end tests — live Azure backend (when funded)    |

Current operation tests (Create/Delete/Read) are in `tests/L0/test_operations.py`.

Run all tests:
```
pytest
```

Run a single level:
```
pytest tests/L0
```

## Contributing

Each commit must be in the format '{Feat | Fix | New |}: {Short 4 to 5 word desc}'
An example is Feat: Added a pet rock
