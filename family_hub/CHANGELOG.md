# Changelog

## 0.8.0

Layout fixes for wide screens, and a calmer floor-plan room view.

Layout on the wall

* Scene buttons are no longer cut off.
* The page tabs no longer cover the page on small screens such as 1024×600.
* On Home, two or more floor plans now stack in one column next to the device widgets, so the other columns are wider.
* Device names, the thermostat, family columns and alert messages are easier to read on small screens.
* The tab bar is no longer clipped on low screens, and tabs keep their size in edit mode.

Floor plans

* Swiping up or down to switch between a plan and its devices now works only when the plan is on the whole screen. The button still works everywhere.
* New setting "Devices by room on floor plans" turns the feature on or off.
* On phones, the devices are shown in two columns.

Notes

The default arrangement of Home and of the left column has changed. Blocks you arranged yourself keep their places.

## 0.7.0

A major UI and usability update focused on mobile devices, accessibility, safer interactions, floor-plan controls and a more consistent experience across the dashboard.

New features

* Floor-specific icons: distinguish ground floor and first floor with dedicated icons.
* Room-based floor controls: switch from a graphical floor plan to large, touch-friendly tiles grouped by room.
* Room and floor lighting controls: turn off lights individually by room or across an entire floor.
* Screen reload: reload the dashboard directly from Settings, without accessing the device remotely.
* Dynamic PIN entry: PIN indicators now appear as digits are entered.
* Alert history: closed alerts are accessible through a compact history view.
* Photo navigation: swipe horizontally to move between photos.

Mobile experience and accessibility

* Improved layouts for small screens and portrait tablets.
* Minimum 44px touch targets for important controls.
* More readable unavailable-device indicators.
* Vertical scrolling no longer unexpectedly changes dashboard pages.
* Floor-plan gestures are separated from page navigation.
* Pull-to-refresh remains available on the first mobile page.
* Improved touch areas and room navigation.

Security and reliability

* First-time parent PIN prompt when opening Settings from Home Assistant, with an option to postpone.
* Two-tap confirmation for destructive actions.
* Visible save errors and the ability to cancel PIN changes.
* Safer handling of PIN sessions when reloading screens or opening valves.
* New Home Assistant installations can inherit their configured time zone automatically.
* Improved handling of empty dashboard sections and unavailable entities.

Interface and translations

* English is now the default language for new installations.
* Romanian remains available.
* Translation files are now organized under translations/, making additional languages easier to add.
* Consistent Settings terminology and icons.
* Improved state labels, device controls and empty states.
* More consistent visual feedback for active devices.

Home Assistant Add-on

* Updated app branding, icon and logo.
* Improved Romanian option names and configuration wording.
* Updated presentation to match current Home Assistant terminology.

Notes

This release includes significant UI changes and new floor-plan interactions. Automated CI, Security and end-to-end validation must complete successfully before the release is published.

## 0.6.1

Security

* Strengthened valve-opening authorization with Admin/PIN protection.
* Kept valve closing available as a low-friction safety action.
* Added persistent valve auto-close deadlines using SQLite.
* Improved safe-close recovery after application restarts.
* Hardened valve handling against stale Home Assistant states and delayed operations.

Reliability

* Improved valve expiry and restart recovery behavior.
* Added regression coverage for authorization, auto-close deadlines, restart recovery, and race conditions.
* Improved handling of failed valve operations to preserve pending safety actions.

Quality and CI

* Passed backend, web, and end-to-end checks.
* Passed security scans, including Gitleaks, Zizmor, Trivy, and CodeQL.
* Improved automated regression coverage.

## 0.6.0

Family Hub – Changelog

What’s Changed

1. Home Assistant Admin Restrictions

* Restricted sensitive settings to Home Assistant Admins only:
    * Backup and restore
    * Associated displays and screens
    * AI / MCP configuration
    * Home Assistant integrations
    * NVR configuration and floor plan imports
    * Modules management
    * Time zone settings
    * Alert rules
    * Member management (add / remove)
* Restrictions are enforced server-side, not just hidden in the UI.
* Screen-level PIN authentication cannot bypass these permissions.

2. Clear Admin Differentiation

* Added shield icons and color-coded indicators to the System tab and admin-only sections.
* Updated the header to clearly identify the current access level:
    * Full Admin
    * Screen Settings

3. Improved Interface & Layout

* Reduced navigation to 4 main tabs.
* Only one section can be expanded at a time.
* Moved contextual explanations behind an ⓘ button.
* Introduced more compact lists.
* Added a two-column layout for wider screens.

Before Merging

Docker deployments (without Home Assistant Add-on)

* Set SCREEN_ADMIN=true if full administrative settings should be accessible directly from the screen.
* This option is disabled by default.

UI Validation

* Automated tests cover functionality and permission enforcement.
* The updated interface has not yet been visually reviewed.
* A final visual check on both tablet and mobile devices is recommended after release.

## 0.5.1

### New

* Notes can have several lines (up to 8). The wall keyboard has a new-line key for them.
* The accent colour can be any colour, not only the presets. Text on it stays readable.
* Advent calendar: a child's doors use their colour from Family unless you choose another one. If you had picked "accent colour" for a child before, pick it again.
* Full-screen camera: go to the next or previous camera with the arrows, a swipe or the arrow keys.

### Fixes

* Swiping works in the camera grid and in the full-screen floor plan.

### Security

* The container image no longer includes npm.
* Automated security checks run on every change.

## 0.5.0

### Photo frame

* The "Next photo" and "Back to dashboard" buttons are readable again.
* On a phone held upright, pinned notes fit on the screen.
* Five built-in pictures are shown while the photos folder is empty.
* New choice in Admin of what the frame shows: outdoor temperature, next event, shopping count, pinned notes, Advent, charts and up to 6 values from the dashboard.

### Fixes

* A garden valve shows "closed" only when Home Assistant says so; "closing" and "unavailable" are shown as such.
* A vacuum alert clears even when its widget is hidden.
* Undoing and repeating a chore no longer repeats rewards, events and notifications.
* A backup with a long points history can be restored.
* Camera stream limits and file handling are more robust.

### MCP (off by default)

* Updating a calendar event keeps its notes and location.
* The approval screen shows who asks, which widget and what changes.
* Stricter limits: more camera and safety devices are never controllable, an empty read list hides everything, and each client has a limit on parallel and slow requests.

## 0.4.0

Family Hub v0.4.0 – Secure MCP Gateway Preview

Highlights

* Introduced a secure, opt-in Model Context Protocol (MCP) gateway using stateless Streamable HTTP on the /mcp endpoint.
* Added dedicated per-client bearer credentials, securely hashed at rest, with one-time token display, expiration, revocation, and Admin lifecycle management.
* Added scoped MCP tools for:
    * Family agenda and upcoming calendar events.
    * To-do counts.
    * Safe dashboard structure and approved device state.
    * Coarse system health information.
    * Scoped family notes and shopping-list writes.
* Added dashboard change proposals for existing groups and widgets, including rename, style, resize, relabel, visibility, and ordering changes.
* Dashboard proposals require explicit Admin approval, expire after 15 minutes, and can only be applied once.
* Added purpose-built controls for lights, switches, climate devices, vacuums, and media players.

Security and Access Control

* MCP is disabled by default and must be explicitly enabled by an administrator.
* Enforced Host, Origin, TLS, and trusted-proxy validation.
* Added request-body limits and rate limiting.
* Introduced client scopes, domain allowlists, per-device safety classification, and individual Admin approval for device control.
* Generic switches and relays remain unclassified by default. Only physically verified, non-critical relays can be explicitly marked as verified_safe_switch.
* Device-control approvals are revoked during migration and must be re-established for each device.
* Climate control requires an administrator-defined baseline and is bounded to prevent excessive temperature changes.
* Home Assistant device-class restrictions provide an additional hard-denial layer.

Privacy and Safety Boundaries

The MCP integration does not expose:

* Generic Home Assistant service or API execution.
* Raw Home Assistant credentials or raw entity IDs in MCP responses.
* Cameras, locks, alarms, garage doors, or access-control systems.
* Irrigation valves, pumps, or other potentially hazardous actuators.
* Presence tracking or precise location information.
* Energy and power sensor data.
* Media titles, URLs, or metadata.
* Calendar descriptions, locations, or attendee information.
* To-do item reads or unrestricted bulk operations.
* Arbitrary scripts or automation execution.

Audit and Recovery

* Added bounded, metadata-only audit records.
* Restore operations clear pending dashboard proposals and device-control approvals and revoke MCP credentials.

Documentation

* Updated ARCHITECTURE.md to reflect the implemented MCP architecture.
* Reworked docs/mcp-design.md to describe the actual implementation and security boundaries.
* Retained docs/mcp-operations.md as the operational reference for configuration, scopes, tools, safety controls, and limitations.

Validation

* Backend tests.
* Web checks and TypeScript/Svelte validation.
* Playwright end-to-end tests.
* Responsive UI audit.
* Node.js 26 Docker image build.
* Independent security review completed.

Release Notes

This is a preview release. MCP remains opt-in and disabled by default. Tool coverage, APIs, and operational behavior may evolve before the stable v1.0.0 release.

Home Assistant add-on options are maintained separately in the family-hub-addon repository.

## 0.3.2

### Security

- Added optional TRUST_PROXY support for reverse-proxied deployments.
- Trusts forwarded client IP and HTTPS headers only from explicitly configured proxy IPs.
- Preserves Ingress authentication based on the raw TCP peer.
- Applies per-client pairing limits and PIN lockouts behind trusted proxies.
- Sets Secure screen cookies when HTTPS is terminated by a trusted proxy.

### Documentation

- Documented TRUST_PROXY configuration and reverse-proxy deployment.
- Added security tests for forwarded-header spoofing and proxy trust boundaries.

## 0.3.1

### Improvements

- Added live updates to the Screens Admin page when screens are paired, renamed or revoked.
- Screen names are now displayed during pairing approval.
- Improved screen list loading error handling with a Retry action.
- Avoided redundant bootstrap requests during unpaired startup.

### Fixes

- Improved reliability of screen administration updates.
- Prevented unnecessary initialization reloads.

## 0.3.0

Security

* Added escalating PIN lockouts per device and globally, with persistent lock state across restarts.
* Added configurable PIN lockout thresholds and durations.
* New PINs require at least 6 digits; existing PINs remain valid.
* Added optional HTTPS for direct connections, including automatic certificate reload.
* Hardened screen pairing with polling rate limits and protection against concurrent screen-limit bypasses.
* Rejects duplicate pairing approvals.
* Clears stale, invalid and revoked screen cookies.

Improvements

* Improved security notifications in Home Assistant.
* Improved pairing reliability and HTTPS cookie handling.
* Stabilized post-it interaction tests.
* Fixed the Christmas countdown test to target the next Christmas.

Compatibility

* No database migration required.
* Existing PINs continue to work.
* HTTPS remains optional.
* Home Assistant Ingress is unaffected by the direct-port HTTPS setting.

## 0.2.3

- The plan full-screen button is back in the plan's corner, so untitled plans no longer take an extra row
- Repeated device names are shown once, even when the halves differ in case or spacing

## 0.2.2

- Compact vacuum controls: icon-only buttons and a power dropdown
- Fixed duplicated device names
- Pairing approval page no longer offers a Close button leading to the phone's own pairing code
- Screens can be named and renamed
- Countdown on the pairing code
- Plan full-screen button no longer covers untitled plans
- Icon-only Settings on phones
- Landscape safe areas
- Long sensor names wrap to two lines
- Admin lists show load errors with a retry button
- Clearer focus ring

## 0.2.1

### Fixes

- Phones: floor plans should no longer keep large blank gaps after turning from landscape back to portrait.

## 0.2.0

### Screen pairing

- A device that opens the direct port now sees nothing, not even read-only, until a parent approves it: scan the QR code and enter the parent PIN, or type the code in Home Assistant (Admin → General → Screens).
- Screens can be removed from the same list; access is cut immediately.

**Action required after updating:** every existing wall screen, and every phone that uses the direct port, has to be paired once. Home Assistant Ingress is not affected.

**Known limitation:** the direct port uses plain HTTP.

## 0.1.7

### Fixes

- Phones held sideways now use the phone layout, so pages scroll in landscape.

## 0.1.6

### Fixes

- Android phones: more reliable swipes and no more scroll freezes in the middle of a page.
- Phones: a short slide animation when changing pages with a swipe.
- Two-finger zoom and in-app pull-to-refresh keep working.

Thanks to @marius-costea for the contribution.

## 0.1.5

### Fixes

- A live camera stream that sends no picture falls back to still pictures instead of staying black.
- Camera view: cleaner bottom bar on phones, a loading message, and "live" only when a picture arrives.
- Phone navigation keeps the buttons visible and shows the current page.
- Pulling down no longer reloads the app while editing.
- Dialogs work with the keyboard (focus and Escape).
- Device buttons on Home are no longer cut at the top.
- The agenda "then" list is in time order.
- Quick taps on module switches no longer undo each other.

## 0.1.4

### What's Changed
* Move Family Hub to Node.js 26 LTS and refresh its toolchain by @chr02ha in https://github.com/chr02ha/family-hub/pull/9
* Fix mobile Advent, camera and NVR navigation by @chr02ha in https://github.com/chr02ha/family-hub/pull/11


**Full Changelog**: https://github.com/chr02ha/family-hub/compare/v0.1.3...v0.1.4

## 0.1.3

### What's Changed
* fix: keep Advent calendar visible on mobile by @chr02ha in https://github.com/chr02ha/family-hub/pull/6
* feat: navigate mobile sections at scroll boundaries by @chr02ha in https://github.com/chr02ha/family-hub/pull/7
* Use a section dropdown for Admin on mobile by @chr02ha in https://github.com/chr02ha/family-hub/pull/8


**Full Changelog**: https://github.com/chr02ha/family-hub/compare/v0.1.2...v0.1.3

## 0.1.2

### Highlights

- Fixed excess vertical spacing in the mobile Home tab when multiple floor plans and device widgets are present.
- Mobile floor plans now follow their image proportions, keeping the next widgets close to the plan.
- Added Playwright regression coverage for two floor plans and a device widget at phone size.

The Home Assistant add-on repository tracks stable Family Hub tags automatically.

## 0.1.1

### Highlights

- Phone page navigation is now icon-only, with accessible page names and no horizontal scrolling for the four standard modules.
- Added responsive UI coverage for iPhone 16 Pro and a 1920×1200 touchscreen, with and without the Home Assistant menu.
- Added contributor and operations guides.

For the Home Assistant add-on catalog to offer this version, the add-on repository must also publish version 0.1.1 in its app configuration.

## 0.1.0

First public release.
