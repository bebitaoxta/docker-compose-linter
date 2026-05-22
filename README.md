# Docker Compose Linter

Lint docker-compose files for best practices and common issues.

## Usage

```bash
python3 linter.py
python3 linter.py docker-compose.prod.yml
python3 linter.py --strict --ignore no_latest_tag
```

## Rules

- `no_latest_tag` — Avoid untagged/latest images
- `has_restart_policy` — Services need restart policy
- `no_privileged` — Avoid privileged mode
- `has_healthcheck` — Define healthchecks
- `no_host_network` — Avoid host network
- `has_resource_limits` — Set resource limits

## Requirements

```bash
pip install pyyaml
```
