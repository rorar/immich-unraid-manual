# Scripts

| Script | For whom | Purpose | Changes something? |
|---|---|---|---|
| [`extract-takeout.sh`](extract-takeout.sh) | Readers of the guide | Extracts Google Takeout `.tgz` archives and checks them. The guide links to it in Phase 2.5, so do not move or rename it. | Writes the extracted files next to the archives |
| [`check-rocm.sh`](check-rocm.sh) | Readers with an AMD card | Finds out why machine learning does not work with ROCm, and says what to do. The guide links to it, so do not move or rename it. | Nothing |
| [`setup-folder.sh`](setup-folder.sh) | Readers of the guide | Creates the Immich folder in FolderView3, sets the start order and turns on autostart. The guide links to it in Step 9, so do not move or rename it. | The folder, the start order and the autostart list of Unraid. It saves a copy of the old settings first. |
| [`check_guide.py`](check_guide.py) | GitHub Actions, on every pull request and once a week | Checks that the guide matches the templates and the current versions of Immich and PhotoMigrator, and that all links to templates and icons work. In the built site it checks addresses, links, images, the IP field, diagrams and the search. With `--live` it checks the published website. | Nothing |
| [`dev/rehearse-upgrade.sh`](dev/rehearse-upgrade.sh) | Maintainers, before a new Immich or PostgreSQL version goes into the guide | Restores a database backup into its own containers, upgrades Immich and PostgreSQL, and compares the contents before and after | Only its own containers (`rehearsal-*`) and the folder that you name |
| [`dev/test_diagram.py`](dev/test_diagram.py) | GitHub Actions, on every pull request | Zooms, moves and opens the diagram in real browsers, with touch, mouse and keyboard | Nothing |
| [`dev/measure-video-codecs.sh`](dev/measure-video-codecs.sh) | Maintainers, to check the codec table in Step 10 with a new GPU | Measures which video codecs a GPU can encode, with the ffmpeg of Immich and a generated test video | Only a temporary folder |
| [`dev/compare_site.py`](dev/compare_site.py) | GitHub Actions, on every pull request | Compares two builds of the website. A lost page or heading is an error, all other differences are shown. | Nothing |

## Examples

```bash
# Rehearse the upgrade to the newest versions
scripts/dev/rehearse-upgrade.sh /path/to/backup.sql.gz /mnt/cache/appdata/rehearsal

# Test other versions
NEW_DB=ghcr.io/immich-app/postgres:20-vectorchord1.6.0 scripts/dev/rehearse-upgrade.sh backup.sql.gz workdir

# Measure an AMD or Intel GPU with VAAPI, without the slow CPU test
CPU_TEST=0 scripts/dev/measure-video-codecs.sh vaapi
```

Two more scripts are in the other repository. [`start-rocm-older-amd.sh`](https://github.com/rorar/unraid-templates/blob/main/scripts/start-rocm-older-amd.sh) adds support for older AMD cards inside the machine learning container.

The helper that tests an Unraid template without Unraid is in the other repository: [`template_to_docker_run.py`](https://github.com/rorar/unraid-templates/blob/main/scripts/template_to_docker_run.py).
