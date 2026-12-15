# envcheck

A lightweight, zero-dependency Python CLI tool that validates `.env` files against `.env.example` so missing or empty environment variables never break production or CI/CD pipelines.

## Features
- Detects missing required variables
- Flags empty values and duplicate keys
- Warns (or fails in `--strict` mode) on undocumented variables
- Zero third-party dependencies (Python 3.10+ standard library only)

## Installation

    pip install git+https://github.com/hopilopez3/envcheck.git

## Usage

    # Basic check (.env vs .env.example)
    envcheck

    # Custom paths + strict mode for CI
    envcheck --env .env.prod --example .env.example --strict

## Run Tests

    python -m unittest discover -s tests -v

## License
MIT
