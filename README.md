[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Immich](https://img.shields.io/badge/tested%20with%20Immich-v4.0.1-4250e4)](https://immich.app)
[![Unraid](https://img.shields.io/badge/Unraid-7+-e22d2d)](https://unraid.net)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-19-336791)](https://www.postgresql.org)
[![VectorChord](https://img.shields.io/badge/VectorChord-1.5.0-E6DB3D)](https://github.com/pgsty/vchord)
[![Valkey](https://img.shields.io/badge/Valkey-9.1-d63f84)](https://valkey.io)

# Immich on Unraid — Performance Setup Guide

A step-by-step guide for an optimal setup of [Immich](https://immich.app) on [Unraid](https://unraid.net), including Google Takeout migration with [PhotoMigrator](https://github.com/jaimetur/PhotoMigrator).

<p align="center">
  <a href="https://rorar.github.io/immich-unraid-manual/"><img src=".github/readme-button.svg" width="480" alt="Set up Immich on your Unraid server: open the step-by-step guide"></a>
</p>

## What's covered

- **Performance-optimized storage layout** — SSD/NVMe cache for thumbnails and encoded video, HDD array for originals
- **Custom Docker network** — container-name resolution, no port exposure for internal services
- **GPU-accelerated transcoding & ML** — NVIDIA NVENC, Intel QSV, AMD VAAPI templates
- **Google Takeout migration** — export, download via Firefox container, extract, import with PhotoMigrator
- **Immich admin configuration** — image settings, hardware acceleration, mobile app setup

## Quick links

| Section | Description |
|---------|-------------|
| [Hardware & Prerequisites](https://rorar.github.io/immich-unraid-manual/hardware-and-prerequisites/) | Minimum specs, pre-requisites checklist |
| [Installation (Steps 1-10)](https://rorar.github.io/immich-unraid-manual/unraid-create-immich-shares/) | Shares, network, containers, configuration |
| [Google Takeout Migration](https://rorar.github.io/immich-unraid-manual/google-takeout-request-export/) | Export, download, extract, import |
| [FAQ](https://rorar.github.io/immich-unraid-manual/faq/) | Common questions answered |

## TODO

- [ ] Create a script that guides users through the installation
- [ ] Evaluate [Zerobyte](https://github.com/nicotsx/zerobyte) as a 3-2-1 backup solution for Immich — Restic-based, end-to-end encrypted, schedules off-site backups of the `library`/`backups` shares to S3/cloud/rclone backends via a web UI

## Contributing

The helper scripts for tests are described in [scripts/README.md](scripts/README.md), and the rules for this repository in [AGENTS.md](AGENTS.md). The container templates are in [rorar/unraid-templates](https://github.com/rorar/unraid-templates).

Found an issue or want to improve the guide? See [CONTRIBUTING.md](CONTRIBUTING.md). Please report security problems privately, as described in [SECURITY.md](SECURITY.md).

## Credits

This guide builds on the work of [@starbuck93](https://blog.starbuckstech.com/articles/how-to-install-and-optimize-immich-on-unraid-for-faster-timeline-loading/), the [Immich team](https://immich.app), and the [PhotoMigrator team](https://github.com/jaimetur/PhotoMigrator).

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
