#!/usr/bin/env python3
"""Unit tests for add-on manifest validation, including invalid HA contracts."""
from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import yaml

import validate_addon


def manifests() -> dict[str, dict]:
    return {
        "repository.yaml": {
            "name": "Family Hub add-ons",
            "url": "https://github.com/chr02ha/family-hub-addon",
            "maintainer": "chr02ha",
        },
        "family_hub/config.yaml": {
            "name": "Family Hub",
            "version": "0.6.0",
            "slug": "family_hub",
            "arch": ["aarch64", "amd64"],
            "ingress": True,
            "ingress_port": 8099,
            "ports": {"8099/tcp": 8100, "8443/tcp": 8143},
            "ports_description": {
                "8099/tcp": "Wall screen",
                "8443/tcp": "Wall screen over HTTPS",
            },
            "watchdog": "http://[HOST]:[PORT:8099]/api/health",
            "homeassistant_api": True,
            "options": {"ssl": False, "pin_max_attempts": 10},
            "schema": {"ssl": "bool", "pin_max_attempts": "int(3,50)"},
        },
        "family_hub/build.yaml": {
            "args": {
                "FAMILY_HUB_REPO": "https://github.com/chr02ha/family-hub.git",
                "FAMILY_HUB_COMMIT": "",
            }
        },
    }


class ManifestValidationTests(unittest.TestCase):
    def validate_fixture(self, data: dict[str, dict] | None = None) -> None:
        original_root = validate_addon.ROOT
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative, value in (data or manifests()).items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(yaml.safe_dump(value, sort_keys=False), encoding="utf-8")
            validate_addon.ROOT = root
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    validate_addon.validate()
            finally:
                validate_addon.ROOT = original_root

    def assert_invalid(self, mutate) -> None:
        data = manifests()
        mutate(data)
        with self.assertRaises(ValueError):
            self.validate_fixture(data)

    def test_valid_manifests_pass(self) -> None:
        self.validate_fixture()

    def test_rejects_non_stable_or_malformed_version(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/config.yaml"].update(version="0.6.0-rc.1"))

    def test_rejects_non_string_or_duplicate_architectures(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/config.yaml"].update(arch=["aarch64", "aarch64"]))
        self.assert_invalid(lambda d: d["family_hub/config.yaml"].update(arch=["aarch64", 64]))

    def test_rejects_unknown_architecture(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/config.yaml"].update(arch=["aarch64", "riscv64"]))

    def test_rejects_options_schema_mismatch(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/config.yaml"]["schema"].pop("ssl"))

    def test_rejects_default_outside_integer_schema_range(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/config.yaml"]["options"].update(pin_max_attempts=99))

    def test_rejects_invalid_port_mapping(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/config.yaml"]["ports"].update({"70000/tcp": 8100}))

    def test_requires_descriptions_for_published_ports(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/config.yaml"]["ports_description"].pop("8443/tcp"))

    def test_watchdog_port_must_be_mapped(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/config.yaml"].update(watchdog="http://[HOST]:[PORT:9999]/api/health"))

    def test_build_source_must_be_https(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/build.yaml"]["args"].update(FAMILY_HUB_REPO="http://github.com/chr02ha/family-hub.git"))

    def test_optional_source_commit_must_be_full_sha(self) -> None:
        self.assert_invalid(lambda d: d["family_hub/build.yaml"]["args"].update(FAMILY_HUB_COMMIT="deadbeef"))


if __name__ == "__main__":
    unittest.main()
