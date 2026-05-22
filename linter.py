#!/usr/bin/env python3
"""
Docker Compose Linter — Lint docker-compose files for best practices.
"""

import sys
import argparse
import yaml
from pathlib import Path


RULES = [
    ("no_latest_tag", "Avoid using 'latest' tag in images"),
    ("has_restart_policy", "Services should have restart policy"),
    ("no_privileged", "Avoid privileged mode"),
    ("has_healthcheck", "Services should define healthcheck"),
    ("no_host_network", "Avoid host network mode"),
    ("has_resource_limits", "Services should have resource limits"),
    ("no_hardcoded_ports", "Consider using port ranges or env vars"),
]


def lint_service(name, config):
    """Lint a single service."""
    warnings = []

    image = config.get("image", "")
    if image.endswith(":latest") or (image and ":" not in image):
        warnings.append(("no_latest_tag", f"Service '{name}' uses latest/untagged image: {image}"))

    if "restart" not in config:
        warnings.append(("has_restart_policy", f"Service '{name}' has no restart policy"))

    if config.get("privileged"):
        warnings.append(("no_privileged", f"Service '{name}' runs in privileged mode"))

    if "healthcheck" not in config:
        warnings.append(("has_healthcheck", f"Service '{name}' has no healthcheck"))

    network_mode = config.get("network_mode", "")
    if network_mode == "host":
        warnings.append(("no_host_network", f"Service '{name}' uses host network"))

    deploy = config.get("deploy", {})
    resources = deploy.get("resources", {})
    if not resources.get("limits"):
        warnings.append(("has_resource_limits", f"Service '{name}' has no resource limits"))

    return warnings


def lint_compose(filepath):
    """Lint entire docker-compose file."""
    content = Path(filepath).read_text()
    try:
        data = yaml.safe_load(content)
    except yaml.YAMLError as e:
        return [("parse_error", f"YAML parse error: {e}")]

    if not data or "services" not in data:
        return [("no_services", "No services defined")]

    all_warnings = []
    services = data.get("services", {})

    for name, config in services.items():
        if config:
            all_warnings.extend(lint_service(name, config))

    return all_warnings


def main():
    parser = argparse.ArgumentParser(description="Lint docker-compose files")
    parser.add_argument("file", nargs="?", default="docker-compose.yml", help="Compose file")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on any warning")
    parser.add_argument("--ignore", nargs="*", default=[], help="Rules to ignore")
    args = parser.parse_args()

    if not Path(args.file).exists():
        sys.exit(f"File not found: {args.file}")

    warnings = lint_compose(args.file)
    warnings = [w for w in warnings if w[0] not in args.ignore]

    print(f"\n🐳 Docker Compose Lint — {args.file}\n")

    if not warnings:
        print("✅ No issues found!")
    else:
        for rule, msg in warnings:
            print(f"  ⚠️  [{rule}] {msg}")
        print(f"\n  Total: {len(warnings)} warnings")

    if args.strict and warnings:
        sys.exit(1)


if __name__ == "__main__":
    main()
