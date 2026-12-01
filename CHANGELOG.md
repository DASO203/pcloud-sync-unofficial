# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [0.5.0] - 2026-12-01

### Added
- The pCloud target folder can be picked from the existing pCloud folders (first three levels) during setup and in the options; new paths can still be typed and are created.

### Documentation
- The pCloud app needs access to all files. If it is limited to its own app folder, uploads end up under `Applications/<app name>/`.

## [0.4.0] - 2026-12-01

### Added
- Watch folders can be picked from a list of the folders Home Assistant already allows (including sub folders); own paths can still be typed.
- Guided repair under **Settings → System → Repairs** when a watch folder is not allowed yet: shows the exact `configuration.yaml` snippet and can restart Home Assistant (the configuration is checked first). The repair disappears automatically once the folder is allowed.

### Changed
- Saving the options no longer fails for folders that are not allowed yet. They are saved, skipped during sync and the repair explains what to do.

## [0.3.0] - 2026-12-01

### Changed
- The device is now always called `pCloud` and new config entries are titled `pCloud`; the account email no longer ends up in device names, entity ids, dashboards or logs. Existing entity ids are kept – rename them in the entity settings if they contain your email.
- The local cache only uploads and deletes files the integration wrote into it itself. Other files in the cache folder are left untouched. Files that were already waiting in the cache before this update are no longer retried automatically – upload them with `upload_file` or move them away.

### Removed
- `frigate_url` field of the `upload_frigate_event` action. The Frigate URL is now only taken from the integration options (set by an administrator).

### Security
- The cache folder can no longer be the config folder, an allowed root such as `/media`, or a parent of one.

## [0.2.0] - 2026-11-25

### Added
- Actions `list_folder` and `get_file_link` to read uploaded files back (administrators only, limited to the target folder). Used by Alcedo NVR to show and play archived alarms from pCloud.

## [0.1.1] - 2026-11-25

### Added
- Integration categories in `manifest.json` for the Home Assistant Marketplace.
- Installation instructions and My Home Assistant button for the Marketplace (HA 2026.11+).

### Fixed
- Brand icon (trimmed, in `custom_components/pcloud_sync/brand/`) so it is shown in the Marketplace.
- Translation texts rejected by hassfest.

## [0.1.0] - 2026-11-25

### Added
- OAuth2 login with your own pCloud app (Application Credentials), automatic EU/US region detection, re-authentication flow.
- Folder sync of allowed local folders with include/exclude patterns, minimum file age, interval and per-run limit.
- Actions `sync_now`, `upload_file`, `upload_camera_snapshot`, `upload_frigate_event`.
- Optional local cache with automatic retry.
- Optional deletion of local files after a SHA-1 verified upload.
- Dry-run mode, activity log, events, sensors (status, counters, quota), sync button and redacted diagnostics.
- English and German translations.
