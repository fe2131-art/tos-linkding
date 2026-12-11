# Linkding for TOS 7 (TerraMaster App Center package)

A TOS 7 **Docker application package** for [Linkding](https://github.com/sissbruecker/linkding) —
a self-hosted bookmark manager — for TerraMaster NAS devices running TOS 7.0+.

Linkding is a self-hosted bookmark manager for your TerraMaster NAS. Save, tag, search and share links through a fast, minimal interface. Packaged from the official Linkding Docker image (MIT). After the first start, create your administrator account as described on the app's help page.

## Package contents

The submitted package (`linkding-fe2131art.tar.gz`, attached to this repository's
Releases) follows the TOS 7 Application Development Guide, Chapter 9
(Docker Development) and contains exactly four files:

| File | Description |
|---|---|
| `config.ini` | Application metadata (JSON) |
| `linkding-fe2131art.lang` | Multilingual listing text (26 languages) |
| `linkding-fe2131art.svg` | Application icon (original artwork, drawn for this package) |
| `docker-compose.yml` | Container orchestration (Compose Spec 3.8) |

The package runs the **official upstream Docker image**
`sissbruecker/linkding:1.47.0` (multi-architecture: `linux/amd64` +
`linux/arm64`), pinned to a fixed version tag. It starts as root and the image's own bootstrap drops the server process to `www-data`, uses no privileged mode and no host networking, and stores all
data under the TOS application data root (`DockerAppData/linkding-fe2131art/`):

- `data/` — bookmarks database, favicons and previews (`/etc/linkding/data`)

Web UI port: **18087** (host) → 9090 (container). A health check based on the image's own `curl` probes `/health`.

Separate packages are provided per architecture (the only difference is the
`platform` field in `config.ini`, as required by the TOS Developer Platform):

- `linkding_x86_64.tar.gz` — for x86_64 TNAS models
- `linkding_aarch64.tar.gz` — for ARM64 TNAS models (requires the TOS
  built-in Docker Manager / DockerEngine app)

Both packages pass the official `TOSAppSelfTestingTool` v1.0.3-beta
specification check (`-c`) with "check passed" (29/29 rules, 0 warnings).

## First run

1. Install **DockerEngine** from the TOS App Center (required dependency).
2. Install this app from the App Center and open it.
3. After the first start, create the administrator account with `docker exec <container> python manage.py createsuperuser`, or set `LD_SUPERUSER_NAME` / `LD_SUPERUSER_PASSWORD` before the first start (see the app's help page).

## Building the package

```bash
python3 build_packages.py --app linkding --publisher "<your registered developer name>"
```

This regenerates `dist/linkding/<platform>/linkding-fe2131art.tar.gz`
(plus `.sha256`) from the sources in `src/`. The publisher string must
match the developer name registered on the
[TOS Developer Platform](https://developer.terra-master.com).

## Support

Questions and issues about **this package** (not the upstream project):
please open an issue in this repository.

Upstream project: https://linkding.link/installation/

## License & attribution

Linkding is developed by Sascha Ißbrücker and contributors and is licensed
under the **MIT License**. The full upstream license text is included in
this repository as `upstream-LICENSE.txt`; the upstream source code is
available at https://linkding.link/installation/.

This repository contains only the TOS packaging files (metadata, listing
text, icon, compose configuration and the build script), provided under
the MIT License as well. "Linkding" is the name of the upstream
open-source project; this package is a community packaging of it for
TerraMaster TOS and is not an official Linkding project release.

## Privacy policy

Privacy policy: this package stores all application data only in its TOS data folder on this NAS. The packager collects no personal data. Retention period: data is retained only until the user deletes it in the application or uninstalls with data deletion; nothing is retained by the packager. User rights: users can access, correct and delete all of their data at any time through the application and the NAS file manager. Deletion channel: delete the data in the application, remove the app data folder in the NAS file manager, or uninstall with data deletion. Third-party sharing: no data is shared with third parties except as stated in the third-party API disclosure below, and the data actually sent at runtime is limited to what that disclosure states. Security measures: keep the NAS and this application updated, protect the NAS account with a strong password, and use the application on a trusted network. Privacy policy URL: https://github.com/fe2131-art/tos-linkding#privacy-policy

## Third-party API disclosure

Third-party API disclosure: this packaging adds no third-party API calls, analytics or telemetry of its own. Any external connections are made by the upstream application itself as part of its own features (such as integrations, notifications or update checks that the user configures or enables), sending only the data needed for those features to the destinations involved; see the upstream documentation linked above for details.
