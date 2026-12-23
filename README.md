# Family Hub add-on repository

Home Assistant add-on repository for [Family Hub](https://github.com/chr02ha/family-hub), a family dashboard for a wall
touchscreen.

## Install

1. Settings → Add-ons → Add-on Store → ⋮ → **Repositories**, add `https://github.com/chr02ha/family-hub-addon`.
2. Install **Family Hub** (the image is built on your device from the matching release of the application; this takes a
   few minutes on a Raspberry Pi).
3. Start it, open **Family Hub** from the sidebar and create the parent PIN.

Supported architectures: `aarch64`, `amd64`.

## Releasing a new version

Create a stable `v<version>` tag in the application repository. This repository checks for new stable tags hourly and
updates the add-on manifest automatically, so Home Assistant can offer the new version after refreshing the add-on
repository. You can also run the **Sync Family Hub release** workflow manually.

## Licence

[MIT](LICENSE)
