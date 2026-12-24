# Scripts

| Script | For whom | Purpose | Changes something? |
|---|---|---|---|
| [`extract-takeout.sh`](extract-takeout.sh) | Readers of the guide | Extracts Google Takeout `.tgz` archives and checks them. The guide links to it in Phase 2.5, so do not move or rename it. | Writes the extracted files next to the archives |
| [`build-rocm-support.sh`](build-rocm-support.sh) | Readers with an AMD card from before RDNA 2 | Builds two libraries that the ROCm image of Immich lacks, and tests them on the card. The guide links to it, so do not move or rename it. | Creates the folder that you name |
| [`check_guide.py`](check_guide.py) | GitHub Actions, on every pull request and once a week | Checks that the guide matches the templates and the current versions of Immich and PhotoMigrator, and that all links to templates and icons work | Nothing |
| [`dev/rehearse-upgrade.sh`](dev/rehearse-upgrade.sh) | Maintainers, before a new Immich or PostgreSQL version goes into the guide | Restores a database backup into its own containers, upgrades Immich and PostgreSQL, and compares the contents before and after | Only its own containers (`rehearsal-*`) and the folder that you name |
| [`dev/measure-video-codecs.sh`](dev/measure-video-codecs.sh) | Maintainers, to check the codec table in Step 10 with a new GPU | Measures which video codecs a GPU can encode, with the ffmpeg of Immich and a generated test video | Only a temporary folder |

## Examples

```bash
# Rehearse the upgrade to the newest versions
scripts/dev/rehearse-upgrade.sh /path/to/backup.sql.gz /mnt/cache/appdata/rehearsal

# Test other versions
NEW_DB=ghcr.io/immich-app/postgres:20-vectorchord1.6.0 scripts/dev/rehearse-upgrade.sh backup.sql.gz workdir

# Measure an AMD or Intel GPU with VAAPI, without the slow CPU test
CPU_TEST=0 scripts/dev/measure-video-codecs.sh vaapi
```

The helper that tests an Unraid template without Unraid is in the other repository: [`template_to_docker_run.py`](https://github.com/rorar/unraid-templates/blob/main/scripts/template_to_docker_run.py).
