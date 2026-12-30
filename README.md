# Family Hub app repository

Home Assistant app repository for [Family Hub](https://github.com/chr02ha/family-hub), a family dashboard for a wall touchscreen.

## Install

1. In Home Assistant, open **Settings → Apps → App store → ⋮ → Repositories**.
2. Add `https://github.com/chr02ha/family-hub-addon`.
3. Install **Family Hub**. The app image is built on your device from the application release matching the app version; the first build can take several minutes, especially on a Raspberry Pi.
4. Start the app, open **Family Hub** from the sidebar and create the parent PIN.
5. Pair each wall screen or phone that uses the direct wall-screen address. Home Assistant Ingress is a separate access path.

Supported architectures: `aarch64` and `amd64`.

Read [the app documentation](family_hub/DOCS.md) before exposing direct access or enabling optional HTTPS.

## Updates and recovery

- The app repository checks for new stable application tags hourly and synchronizes the app version and changelog. You can also run the **Sync Family Hub release** workflow manually.
- Before a significant update, create a Home Assistant backup and include the **Family Hub** app. Verify that the backup completed before updating.
- The app uses Supervisor cold backups so its SQLite database is not copied while the process is running and a WAL file may be changing.
- After updating, start Family Hub and check that the dashboard loads and the expected family data is present.
- If an update causes a problem, restore the Home Assistant backup made before the update, ensuring the Family Hub app data is selected for restoration. Do not try to downgrade by editing the installed app version manually.
- Keep a separate copy of important household data according to your normal Home Assistant backup policy.

## Build and supply-chain checks

Pull requests and scheduled CI runs validate the app manifests, test release synchronization, lint the Dockerfile, scan for secrets and workflow risks, build the image, and scan it for HIGH/CRITICAL vulnerabilities.

The image build also produces a CycloneDX SBOM. CI stores it as a workflow artifact for 30 days; it is a build record, not an independently signed attestation or a guarantee that the image is vulnerability-free.

## Releasing a new version

Create a stable `v<version>` tag in the application repository. This repository checks for new stable tags hourly and updates the app manifest automatically, so Home Assistant can offer the new version after refreshing the app repository. You can also run the **Sync Family Hub release** workflow manually.

## Licence

[MIT](LICENSE)
