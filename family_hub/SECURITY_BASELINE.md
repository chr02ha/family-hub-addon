# Add-on security baseline and AppArmor rollout

Audit date: 2026-12-28  
Reviewed add-on ref: `main` at `c9fed54460a51bb1d257b3df6cb649b9055012b1`  
Scope: static review of add-on manifest, Dockerfile, build configuration and CI. No HAOS runtime trace has been captured.

## Current deployment contract

- Architectures: `aarch64`, `amd64`.
- Supervisor API access: `homeassistant_api: true`.
- Supervisor service access: `mqtt:want`.
- Read-only mounts: HA media and SSL.
- Persistent state: `/data` (SQLite, settings, plans, secrets and backups).
- Temporary photo cache: Node OS temp directory, currently `/tmp`.
- Listeners: Ingress on 8099; direct HTTP mapped to host 8100; optional HTTPS 8443 mapped to host 8143.
- Runtime identity: root.
- AppArmor: no `family_hub/apparmor.txt` exists at the reviewed ref.
- Source build: matching Family Hub tag; optional source commit pin is currently empty by default.

## AppArmor access inventory — source-derived hypothesis

| Resource | Expected access | Reason |
| --- | --- | --- |
| `/app/**` | read | Application, web build and dependencies |
| Node executable and runtime libraries | execute/read/map | Node runtime and native modules |
| `/data/**` | read/write/create/delete | SQLite, settings, plans, secrets and backups |
| `/media/family-photos/**` | read only | Photo frame source images |
| `/ssl/**` | read only, only with TLS enabled | Certificate and private key |
| `/tmp/family-hub-frame/**` | read/write/create/delete | Rendered slides and photo cache |
| system certificates, locale and timezone files | read only if accessed | TLS validation and formatting |
| network | inbound 8099/8443; outbound HA, Supervisor, MQTT and DNS as configured | Service connectivity |
| capabilities | none identified from source so far | Validate at runtime |

This is not an AppArmor policy. Confirm resolved paths, symlink targets, runtime library paths and socket behavior from HAOS audit logs before writing an enforced profile.

## Important boundaries

1. The Supervisor token is injected when Home Assistant API access is enabled. Application-layer allowlists do not make a compromised process harmless; AppArmor cannot scope this token's API authority.
2. MQTT credentials are retrieved from Supervisor and held in memory. Never log the response or credentials.
3. Media and SSL mounts must remain read-only in both the manifest and AppArmor policy.
4. Direct HTTP kiosk access is separate from authenticated Ingress and is intended for a trusted LAN.
5. Root runtime is a separate hardening item; AppArmor is not a substitute for non-root execution.

## AppArmor rollout gates

- [ ] Capture AppArmor/audit events on HAOS ARM64 and AMD64.
- [ ] Exercise cold start, restart, watchdog, Ingress, direct kiosk, optional HTTPS, HA reconnect and MQTT reconnect.
- [ ] Exercise SQLite/WAL, migrations, backup, restore and recovery.
- [ ] Exercise photo indexing, EXIF date extraction, image rendering, cache cleanup and missing media folder.
- [ ] Exercise TLS certificate reads and failure paths with TLS enabled and disabled.
- [ ] Derive an allowlist profile from observed access; no blanket `file,` or `capability,` rule in final policy.
- [ ] Confirm no writes to `/media` or `/ssl`, and no writes outside `/data` and the photo cache.
- [ ] Confirm no unexplained denials during a full regression pass on both architectures.
- [ ] Enable the profile in the manifest only after these gates pass.

## Non-root rollout gates

Do not change Dockerfile `USER` until a UID/GID strategy is proven on HAOS. Test Supervisor-owned `/data`, SQLite database and WAL files, directory creation, backups, restores, plan image writes, upgrades from existing root-owned installations and rollback. Avoid broad recursive permission changes on every startup.
