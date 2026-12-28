# Security policy

Family Hub is a Home Assistant add-on that processes household data and receives access to selected Home Assistant Supervisor services.

Please report suspected vulnerabilities privately through GitHub's private vulnerability reporting feature, if enabled. Otherwise contact the maintainer through the GitHub profile and request a private channel. Do not publish credentials, tokens, personal household data or unredacted logs in public issues.

Include the affected add-on version and architecture, deployment configuration, impact, reproducible steps, and redacted logs.

See [the add-on security baseline and AppArmor rollout gates](family_hub/SECURITY_BASELINE.md). Do not expose the direct HTTP kiosk port to the public Internet; direct kiosk access is intended for a trusted local network.
