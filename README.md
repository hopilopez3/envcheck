# envcheck

A lightweight, zero-dependency Python CLI tool that validates `.env` files against `.env.example` so missing, empty, or placeholder environment variables never break production or CI/CD pipelines.

## Features
- Detects missing required variables and empty values
- Flags duplicate keys and malformed lines
- Warns on unchanged placeholder values (`changeme`, `your_api_key`, etc.) and accidental real secrets in `.env.example`
- Supports `--strict` mode and `--json` output for CI/CD pipelines
- Ready for `pre-commit` hooks
- Zero third-party dependencies (Python 3.10+ standard library only)

## Installation

    pip install hopi-envcheck

Or install directly from GitHub:

    pip install git+https://github.com/hopilopez3/envcheck.git

## Usage

    # Basic check (.env vs .env.example)
    envcheck

    # Strict mode + JSON output for CI
    envcheck --env .env.prod --example .env.example --strict --json

## Pre-commit Hook

Add this to your `.pre-commit-config.yaml`:

    repos:
      - repo: https://github.com/hopilopez3/envcheck
        rev: v0.2.1
        hooks:
          - id: envcheck

## Run Tests

    python -m unittest discover -s tests -v

## License
MIT
