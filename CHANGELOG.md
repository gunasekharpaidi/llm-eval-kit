# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] — 2026-07-20

### Added
- `EvalCase`, `EvalSuite`, `EvalResult` dataclasses
- YAML and JSON suite loader
- Six built-in metrics: `exact_match`, `contains`, `contains_all`, `regex_match`, `similarity`, `llm_judge`
- `run_case` / `run_suite` runners
- HTML report generator (`render_html`, `write_report`)
- pytest plugin for automatic `*.eval.yaml` discovery
- `parametrize_from_yaml` helper for fixture-injected providers
