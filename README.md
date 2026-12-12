Check one saved EUI48 or EUI64 line for six or eight hyphen-separated hex fields.

[![Checks](https://github.com/bde-labs/eui-rr-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/eui-rr-check/actions/workflows/checks.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)
![MIT](https://img.shields.io/badge/license-MIT-blue)

## 30-second quickstart

Run directly with uvx:

```sh
uvx --from git+https://github.com/bde-labs/eui-rr-check eui-rr-check samples/clean.txt
```

Or install with `pipx install git+https://github.com/bde-labs/eui-rr-check` and run `eui-rr-check samples/clean.txt`. From a checkout, use `python3 -B -m eui_rr_check samples/clean.txt`.

For example:

```console
$ python3 -B -m eui_rr_check samples/failing.txt
error bad-separator
```

A clean line prints nothing and exits 0. A finding exits 1. Usage and unreadable paths exit 2 with a message on stderr. The address is never printed.

## What it checks

The file contains one UTF-8 line of at most 4096 bytes. An optional EUI48 or EUI64 type precedes an address with six or eight hyphen-separated hexadecimal pairs. Only spaces and tabs separate tokens. A final LF or CRLF is optional.

## Scope

This offline tool checks saved text only. It does not query DNS, publish zones, validate owner names, TTLs or classes, inspect address assignment or bits, or produce wire format. Colon and dot separators do not pass.

## Contributing

Run `bash check` from the project directory before proposing a change.
