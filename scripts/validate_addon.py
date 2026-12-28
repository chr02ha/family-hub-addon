#!/usr/bin/env python3
"""Validate the Home Assistant add-on repository manifests and their cross-file contracts."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml


ROOT = Path(__file__).resolve().parents[1]
KNOWN_ARCHES = {"aarch64", "amd64", "armhf", "armv7", "i386"}
SEMVER = re.compile(r"(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\Z")
SLUG = re.compile(r"[a-z0-9_]+\\Z")


def fail(message: str) -> None:
    raise ValueError(message)


def load_mapping(relative: str) -> dict:
    path = ROOT / relative
    try:
        value = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        fail(f"{relative}: cannot parse YAML: {exc}")
    if not isinstance(value, dict):
        fail(f"{relative}: expected a YAML mapping")
    return value


def validate_schema_value(name: str, spec: object, value: object) -> None:
    """Check Home Assistant add-on schema declarations against their defaults."""
    if isinstance(spec, list):
        if len(spec) != 1 or spec[0] != "str":
            fail(f"schema.{name}: expected a one-item ['str'] array declaration")
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            fail(f"options.{name}: expected a list of strings")
        return

    if not isinstance(spec, str):
        fail(f"schema.{name}: unsupported schema declaration {spec!r}")

    if spec == "bool":
        valid = isinstance(value, bool)
    elif spec == "str":
        valid = isinstance(value, str)
    elif spec == "int":
        valid = isinstance(value, int) and not isinstance(value, bool)
    elif match := re.fullmatch(r"int\\((-?[0-9]+),\\s*(-?[0-9]+)\\)", spec):
        low, high = map(int, match.groups())
        valid = isinstance(value, int) and not isinstance(value, bool) and low <= value <= high
    elif match := re.fullmatch(r"list\\(([^)]+)\\)", spec):
        choices = match.group(1).split("|")
        valid = isinstance(value, str) and value in choices
    else:
        fail(f"schema.{name}: unsupported schema declaration {spec!r}")

    if not valid:
        fail(f"options.{name}: default {value!r} does not satisfy schema {spec!r}")


def validate() -> None:
    repository = load_mapping("repository.yaml")
    config = load_mapping("family_hub/config.yaml")
    build = load_mapping("family_hub/build.yaml")

    for key in ("name", "url", "maintainer"):
        if not isinstance(repository.get(key), str) or not repository[key].strip():
            fail(f"repository.yaml: missing or empty {key!r}")
    if urlparse(repository["url"]).scheme != "https":
        fail("repository.yaml: url must use HTTPS")

    for key in ("name", "version", "slug", "arch"):
        if key not in config:
            fail(f"family_hub/config.yaml: missing required key {key!r}")
    if not isinstance(config["name"], str) or not config["name"].strip():
        fail("family_hub/config.yaml: name must be a non-empty string")
    if not isinstance(config["version"], str) or not SEMVER.fullmatch(config["version"]):
        fail(f"family_hub/config.yaml: version must be stable MAJOR.MINOR.PATCH, got {config['version']!r}")
    if not isinstance(config["slug"], str) or not SLUG.fullmatch(config["slug"]):
        fail("family_hub/config.yaml: slug must contain lowercase letters, digits and underscores")
    arches = config["arch"]
    if not isinstance(arches, list) or not arches or len(arches) != len(set(arches)):
        fail("family_hub/config.yaml: arch must be a non-empty list without duplicates")
    unknown = set(arches) - KNOWN_ARCHES
    if unknown:
        fail(f"family_hub/config.yaml: unsupported architecture(s): {', '.join(sorted(unknown))}")

    options, schema = config.get("options"), config.get("schema")
    if not isinstance(options, dict) or not isinstance(schema, dict):
        fail("family_hub/config.yaml: options and schema must both be mappings")
    if set(options) != set(schema):
        missing = sorted(set(options) - set(schema))
        extra = sorted(set(schema) - set(options))
        fail(f"options/schema keys differ; missing schema={missing}, missing defaults={extra}")
    for key, spec in schema.items():
        validate_schema_value(key, spec, options[key])

    ports = config.get("ports")
    if not isinstance(ports, dict) or not ports:
        fail("family_hub/config.yaml: ports must be a non-empty mapping")
    port_keys = set(ports)
    if config.get("ingress") is True:
        ingress_port = config.get("ingress_port")
        if not isinstance(ingress_port, int) or f"{ingress_port}/tcp" not in port_keys:
            fail("family_hub/config.yaml: ingress_port must have a matching TCP port mapping")
    descriptions = config.get("ports_description", {})
    if not isinstance(descriptions, dict) or not set(descriptions).issubset(port_keys):
        fail("family_hub/config.yaml: ports_description contains an unmapped port")

    watchdog = config.get("watchdog")
    if watchdog is not None and (not isinstance(watchdog, str) or "[PORT:" not in watchdog):
        fail("family_hub/config.yaml: watchdog must use a Supervisor [PORT:...] placeholder")

    args = build.get("args")
    if not isinstance(args, dict):
        fail("family_hub/build.yaml: args must be a mapping")
    source = args.get("FAMILY_HUB_REPO")
    if not isinstance(source, str) or urlparse(source).scheme != "https":
        fail("family_hub/build.yaml: FAMILY_HUB_REPO must be an HTTPS URL")
    commit = args.get("FAMILY_HUB_COMMIT", "")
    if commit and not re.fullmatch(r"[0-9a-f]{40}", str(commit)):
        fail("family_hub/build.yaml: FAMILY_HUB_COMMIT must be empty or a 40-character lowercase commit SHA")

    print(f"Validated repository and add-on manifests (version {config['version']}; {', '.join(arches)})")


if __name__ == "__main__":
    try:
        validate()
    except ValueError as exc:
        print(f"Manifest validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
