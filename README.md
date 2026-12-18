# Family Hub add-on repository

Home Assistant add-on repository for [Family Hub](https://gitlab.com/chr02ha/family-hub), a family dashboard for a wall
touchscreen.

## Install

1. Settings → Add-ons → Add-on Store → ⋮ → **Repositories**, add `https://gitlab.com/chr02ha/family-hub-addon`.
2. Install **Family Hub** (the image is built on your device from the matching release of the application; this takes a
   few minutes on a Raspberry Pi).
3. Start it, open **Family Hub** from the sidebar and create the parent PIN.

Supported architectures: `aarch64`, `amd64`.

## Releasing a new version

1. Tag the application repository `v<version>`.
2. Set `version` in `family_hub/config.yaml` to the same `<version>` and add a `CHANGELOG.md` entry.
3. Optional: pin the tag's commit in `family_hub/build.yaml` (`FAMILY_HUB_COMMIT`).

## Licence

[MIT](LICENSE)
