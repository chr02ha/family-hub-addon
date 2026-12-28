import unittest

from sync_family_hub_release import (
    build_changelog,
    latest_stable_version,
    parse_stable_version,
    update_config_version,
)


class StableVersionTests(unittest.TestCase):
    def test_only_exact_stable_tags_are_accepted(self):
        self.assertEqual(parse_stable_version("v1.2.3"), (1, 2, 3))
        for tag in ("1.2.3", "v1.2", "v1.2.3-rc.1", "v01.2.3", "v1.2.3+build"):
            self.assertIsNone(parse_stable_version(tag))

    def test_latest_stable_ignores_prereleases_and_does_not_downgrade(self):
        tags = [
            {"name": "v0.9.0"},
            {"name": "v1.0.0-rc.1"},
            {"name": "v0.10.0"},
            {"name": "v0.8.99"},
        ]
        self.assertEqual(latest_stable_version(tags, "0.9.0"), "0.10.0")
        self.assertEqual(latest_stable_version(tags, "1.0.0"), "1.0.0")

    def test_no_stable_tags_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "No stable"):
            latest_stable_version([{"name": "v1.0.0-rc.1"}], "0.9.0")

    def test_config_version_update_is_exact_and_idempotent(self):
        source = 'name: Demo\nversion: "0.9.0"\nslug: demo\n'
        expected = 'name: Demo\nversion: "1.0.0"\nslug: demo\n'
        self.assertEqual(update_config_version(source, "1.0.0"), expected)
        self.assertEqual(update_config_version(expected, "1.0.0"), expected)
        with self.assertRaisesRegex(ValueError, "exactly one"):
            update_config_version("name: Demo\nslug: demo\n", "1.0.0")

    def test_changelog_filters_draft_prerelease_and_future_releases(self):
        releases = [
            {"tag_name": "v1.0.0", "draft": False, "prerelease": False, "body": "## Changes\nDone"},
            {"tag_name": "v1.1.0", "draft": False, "prerelease": False, "body": "Future"},
            {"tag_name": "v0.9.0-rc.1", "draft": False, "prerelease": True, "body": "RC"},
            {"tag_name": "v0.8.0", "draft": True, "prerelease": False, "body": "Draft"},
            {"tag_name": "v0.2.0", "draft": False, "prerelease": False, "body": ""},
        ]
        actual = build_changelog(releases, "1.0.0")
        self.assertEqual(
            actual,
            "# Changelog\n\n## 1.0.0\n\n### Changes\nDone\n\n## 0.2.0\n\nNo release notes.\n\n## 0.1.0\n\nFirst public release.\n",
        )

    def test_empty_release_list_does_not_request_a_changelog_overwrite(self):
        self.assertIsNone(build_changelog([], "1.0.0"))


if __name__ == "__main__":
    unittest.main()
