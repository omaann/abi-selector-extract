# abi-selector-extract

Extract function selectors and event topics from an Ethereum ABI JSON file.

```sh
python -m abiextract.cli token.abi.json --selectors
```

Example output:

```text
Functions:
  transfer(address,uint256)  0xa9059cbb
  approve(address,uint256)  0x095ea7b3
```

## How it works

The CLI reads an ABI array (or an object with an `abi` field), canonicalizes each function and event signature, and hashes it with Keccak-256. Function selectors are the first four bytes of the digest; event topics are the full 32-byte digest.

Canonicalization follows Solidity ABI rules for the common cases:

- `uint` and `int` are expanded to `uint256` and `int256`.
- Tuples use their component types in parentheses.
- Array suffixes are preserved, including tuple arrays.

## Options

| Flag | Effect |
| --- | --- |
| `--selectors` | Print function selectors. |
| `--events` | Print event topics. |
| `--json` | Emit structured JSON instead of text. |

With no selection flag, `--selectors` is assumed. Use both flags to print both sections.

## Output format

Text output groups signatures under `Functions:` and `Events:`. JSON output uses the same rows:

```json
{
  "functions": [
    {
      "name": "transfer",
      "signature": "transfer(address,uint256)",
      "selector": "0xa9059cbb"
    }
  ],
  "events": []
}
```

## Project layout

- `abiextract/keccak.py` implements the Keccak-256 digest.
- `abiextract/core.py` parses ABI entries and canonical signatures.
- `abiextract/cli.py` handles arguments and output.
- `tests/` contains `unittest` coverage.

## Development and tests

Clone the repository and run the stdlib test suite:

```sh
git clone https://github.com/omaann/abi-selector-extract
cd abi-selector-extract
python -m unittest discover -s tests
```

The package has no third-party runtime dependencies.

## Limitations

The extractor handles standard function and event entries. It does not resolve contract inheritance, fetch ABIs from a chain, or validate Solidity source code.
