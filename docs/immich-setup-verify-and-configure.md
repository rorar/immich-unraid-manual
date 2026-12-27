# Step 10: Setup, Verify & Configure Immich

## Setup Immich

1. Click on the `Immich` folder in Docker and hit ![Start](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Start.png){: .inline-button } (this will start all containers in the correct order)
2. Wait a few minutes for the server and all dependent services to initialize
3. Access Immich at `http://<your-unraid-ip>:2283`
4. Create an admin account with your email and a strong password, if you did not do this in [Step 8](setup-immich-server.md)
5. Log in with the admin account you created
6. Go through the initial setup steps in the web UI
7. If asked for "[Storage Template](https://docs.immich.app/administration/storage-template/)":
    1. Select a folder structure, for example **YYYY/MM/DD**.
    2. I'd recommend the following template (which results in the folder/file structure `/YYYY/MM/DD/filename`) for better organization of your library:

        ```
        {{y}}/{{MM}}/{{dd}}/{{filename}}
        ```

        But you can manually build one by yourself OR choose a template from the preset dropdown. You can also change this later in the settings.

8. Set up a backup before you delete photos anywhere else. Immich explains what you need in [Backup and restore](https://docs.immich.app/administration/backup-and-restore). In this setup, the important folders are `library`, `upload` and `backups` in `/mnt/user/immich/`, and `profile` in `/mnt/user/immich-gen/`. The automatic database dump alone is no backup of your photos.
9. Click your account icon (top right) → **Administration** → **Settings** and set up Immich to your liking.

    ![Immich account menu with the Administration button](assets/images/Immich%20-%20Account%20Menu.png)

## Administration Settings

### Set periodic server jobs & Unraid Appdata Backup Plugin Conflict Warning

Quicklink to the relevant settings page in Immich Admin UI:

```
http://<your-unraid-ip>:2283/admin/system-settings?isOpen=external-library+notifications+library-watching+library-scanning+nightly-tasks+backup+integrity-checks
```

> [!WARNING]
> If you've got the Unraid plugin `Appdata Backup` installed, avoid setting
>
> - `Database Dump Settings` -> `Cron expression`
> - `External Library` (if used) -> `Periodic scanning`
> - `Nightly Tasks Settings` -> `Start time`
>
> *at the same time you would backup your appdata folder.*
>
> If set in parallel/in the same time window, your
>
> - database won't get backed up
> - Libraries won't get indexed
> - Nightly Task won't run
>
> as the `Appdata Backup` plugin stops the docker container.
> Worst case would be **corrupted data.**
> To avoid this, you can set the named schedules to a different time than your appdata backup schedule.
>
> **Recommended schedule order:**
>
> 1. **Database Dump** — backup a clean database state first
> 2. **External Library Periodic Scanning** — index new/changed files
> 3. **Nightly Tasks** — process the newly indexed data
>
> The default times of Immich v4 do not follow this order. These values do:
>
> | Setting | Default | Recommended |
> |---|---|---|
> | Database Dump Settings → Cron expression | `0 2 * * *` (02:00) | `0 23 * * *` (23:00) |
> | External Library → Periodic Scanning | `0 0 * * *` (00:00) | Keep the default |
> | Nightly Tasks Settings → Start time | 00:00 | 01:00 |
> | Integrity checks | 03:00 | Keep the default, or see the note below |
> | Appdata Backup plugin | – | 05:00 or later |
>
> This way, if something goes wrong during library indexing, you already have a clean database backup from before it started.

> [!NOTE]
> **Integrity checks** are on by default. The checksum check reads your original files for up to 1 hour every night, so your HDDs spin up. If your disks should sleep, change its cron expression to once a week, for example `0 3 * * 0` (Sunday, 03:00).

### Image Settings

Quicklink to the relevant settings page:

```
http://<your-unraid-ip>:2283/admin/system-settings?isOpen=image+thumbnail-settings+preview-settings+fullsize-settings
```

**Or navigate manually:** Administration → Settings → Image Settings

#### Thumbnail Settings

Under **Image → Thumbnail Settings** (small thumbnails used in the main timeline and grid views):

- **Format:** `JPEG` (default: WebP. JPEG is faster to encode and has broader compatibility. WebP produces smaller files but is slower. JPEG XL compresses best, but not all browsers and apps can show it.)
- **Resolution:** `480p` (default: 360p. Higher resolution thumbnails look sharper in the timeline grid, especially on high-DPI displays.)
- **Quality:** `80` (default. 1-100, higher is better but produces larger files.)
- **Effort:** Medium (default. No effect on JPEG.)
- **Progressive:** Off (default. Encode JPEG progressively for gradual loading. No effect on other formats.)

#### Preview Settings

Under **Image → Preview Settings** (medium-size images used when viewing a single asset and for machine learning):

- **Format:** `JPEG` (default. WebP produces smaller files but is slower to encode.)
- **Resolution:** `1440p` (default. Setting a low value may affect machine learning quality.)
- **Quality:** `80` (default. Low values may affect ML quality.)
- **Progressive:** Off (default.)

#### Full-size Image Settings

Under **Image → Full-size Image Settings** (full-size images used when zoomed in):

- **Enable:** Off (default. Generate full-size images for non-web-friendly formats like RAW. Does not affect JPEG.)

#### General Image Options

- **Prefer wide gamut:** On (default. Uses Display P3 colorspace for thumbnails. Better preserves vibrance of wide-gamut images.)
- **Prefer embedded preview:** Off (default. Use embedded previews in RAW photos. Can produce more accurate colors but quality is camera-dependent.)

Click ![Save](assets/images/Immich%20-%20Administration%20-%20Button%20Save.png){: .inline-button } after making changes.

### Hardware Acceleration

If you chose a GPU-accelerated server template (QSV/VAAPI or NVENC), you need to enable hardware acceleration in the Immich Admin UI.

Quicklink to the relevant settings page:

```
http://<your-unraid-ip>:2283/admin/system-settings?isOpen=video-transcoding+transcoding-policy+machine-learning+encoding-options+hardware-acceleration
```

**Or navigate manually:** Administration → Settings → Video Transcoding Settings

#### 1. Hardware Acceleration Settings

Under **Video Transcoding → Hardware Acceleration**, set the **Acceleration API** based on your template:

| Template | Acceleration API |
|----------|-----------------|
| `immich-server-cpu` or `immich-server` (CPU only) | Disabled |
| `immich-server-qsv-vaapi` (Intel) | Quick Sync |
| `immich-server-qsv-vaapi` (AMD) | VAAPI |
| `immich-server-nvenc` (NVIDIA) | NVENC |

- **Hardware decoding:** On (default) - accelerates both decoding and encoding
- **Constant quality mode:** Auto (recommended)
- **Temporal AQ:** Leave disabled unless you have a modern NVIDIA GPU (NVENC only)
- **Preferred hardware device:** Keep `auto` unless you have multiple GPUs

![Hardware Acceleration settings in Immich v4](assets/images/Immich%20-%20System%20Settings%20-%20Hardware%20Acceleration.png)

#### 2. Choose your video codec

Immich keeps your original videos. It only creates a second version for devices that cannot play the original. H.264 plays everywhere, and HEVC needs less space but does not play in every browser.

Not every GPU can encode every codec. If the GPU cannot, Immich retries on the CPU. That works, but it is much slower and puts a high load on your server.

| Hardware | Recommended codec | VP9 on the GPU? |
|---|---|---|
| All, best compatibility | `H.264` | – |
| NVIDIA | `HEVC` to save space | No |
| AMD | `HEVC` to save space | No |
| Intel 11th to 14th Gen., Ice Lake, N100, Core Ultra (except 200V), Arc A-Series | `HEVC` or `VP9` | Yes |
| Intel Core Ultra 200V (Lunar Lake), Arc B-Series | `HEVC` | No |
| Intel 7th to 10th Gen. (except Ice Lake) | `HEVC` | Do not rely on it |
| CPU only | `H.264` | – |

A test on an AMD RX 5600 XT with a 20-second 1080p video shows the difference:

| Setting | Encoded by | Time | File size |
|---|---|---|---|
| H.264, preset `ultrafast` | GPU | 6 s | 50 MB |
| HEVC, preset `medium`, CRF 28 | GPU | 4 s | 21 MB |
| VP9, preset `veryslow`, CRF 31 | CPU, after 2 failed attempts on the GPU | 235 s | 31 MB |

The test video contains a lot of artificial noise, so the file sizes are larger than for normal videos.

> [!NOTE]
> Older versions of this guide recommended VP9 with the preset `veryslow` for everyone. If you use NVIDIA or AMD, change these settings.
>
> Sources: [Immich hardware transcoding](https://docs.immich.app/features/hardware-transcoding), [Intel media driver](https://github.com/intel/media-driver), [NVIDIA support matrix](https://developer.nvidia.com/video-encode-and-decode-gpu-support-matrix-new). We only tested the AMD card ourselves.

#### 3. Transcode Policy

Under **Video Transcoding → Transcode Policy**:

- **Transcode policy:** `Only videos not in an accepted format` (default)
- **Accepted video codecs:** `H.264` (default). Add `HEVC` if all your devices can play it. Then Immich does not convert most iPhone videos.
- **Accepted audio codecs:** `AAC`, `MP3` and `Opus` (default)
- **Accepted containers:** Keep the default

#### 4. Encoding Options

Under **Video Transcoding → Encoding Options**:

- **Video codec:** The codec from the table above (default: `h264`)
- **Audio codec:** `aac` (default, plays everywhere)
- **Target resolution:** `Original` keeps the full quality. The default `720p` saves space.
- **Constant rate factor (-crf):** `23` for H.264, `28` for HEVC, `31` for VP9. Lower = better quality but larger files.
- **Preset:** `ultrafast` (default). With a GPU, you can choose `medium` for smaller files. On the CPU, slow presets take a long time.
- **Threads:** `0` (default - auto, uses all available CPU cores)

![Encoding Options in Immich v4](assets/images/Immich%20-%20System%20Settings%20-%20Encoding%20Options.png)

Click ![Save](assets/images/Immich%20-%20Administration%20-%20Button%20Save.png){: .inline-button } after making changes.

## Setup Mobile Apps

> [!WARNING]
> For Google Takeout: I would recommend not to sync images from your mobile phone yet as it may lead to duplicates.

1. Download the Immich app: [iOS App Store](https://apps.apple.com/app/immich/id1613945652) | [Google Play](https://play.google.com/store/apps/details?id=app.alextran.immich) | [F-Droid](https://f-droid.org/packages/app.alextran.immich/)
2. Open the app and enter your server URL: `http://<your-unraid-ip>:2283`. This address works only in your home network. For access from outside, see [Tailscale](tailscale.md).
3. Log in with your admin account (or a user account you created)
4. To enable auto-backup: tap the cloud icon (top right) → "Choose albums to backup" → select albums (e.g. Camera Roll) → configure foreground/background upload preferences
5. **iOS Background Backup:** Settings → General - Background App Refresh Ensure → Immich is toggled ON and grant location permission for reliable background uploads.
6. **Android Battery Optimization** Settings → Apps → Immich → Battery. Visit [dontkillmyapp.com](https://dontkillmyapp.com) for device-specific guidance on preventing battery optimization from interrupting uploads.

## Verify

1. Verify that everything is working by uploading a test photo and checking that thumbnails are generated and that the photo appears in the library.
2. Check the logs of each container if you encounter any issues to troubleshoot.
3. **Verify GPU acceleration for Machine Learning (if applicable):**
    If you chose a GPU-accelerated ML template (CUDA, OpenVINO, or ROCm), verify that the GPU is being used:

    - Upload a photo and wait for face detection / smart search to process (the provider log appears on first model load, not on container startup)
    - Then run this command in the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal. It shows which hardware Immich selected for the last model:

        ```bash
        docker logs immich-machine-learning 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | tr -s ' \n' ' ' | grep -oE "execution providers to \[[^]]*\]" | tail -1
        ```

    - Compare the first entry in the list:

        - NVIDIA: `CUDAExecutionProvider`
        - Intel: `OpenVINOExecutionProvider`
        - AMD: `MIGraphXExecutionProvider`
        - CPU only: `CPUExecutionProvider`

    - No output? Immich did not load a model yet. The first download has more than 2 GB and can take several minutes. Wait, then run the command again.
    - The list only shows the selection. Check that the log has no errors, such as `failed` or `rocBLAS error`:

        ```bash
        docker logs --tail 50 immich-machine-learning
        ```

> [!NOTE]
> **Not migrating from Google Photos?** You're done! Immich is ready to use.
> If you want to migrate, continue with [Create an API-Key](#create-an-api-key) below, then proceed:
>
> - `zip` export: [Google Takeout Phase 3: PhotoMigrator](google-takeout-import-with-photomigrator.md)
> - `tar` export: first [Phase 2.5: Extract tar Archives](google-takeout-extract-tar-archives.md), then Phase 3

---

## Create an API-Key

You'll need an API key for tools that connect to the Immich API, such as [PhotoMigrator](google-takeout-import-with-photomigrator.md) (Google Takeout import) and [Immich Power Tools](immich-power-tools.md) (advanced library management).

Quicklink to the API key settings page:

```
http://<your-unraid-ip>:2283/user-settings?isOpen=api-keys
```

1. Go to `Account Icon (Top right) → Account Settings → API Keys`
2. Click **New API Key**
3. Grant **ALL** access by clicking **Select all**
4. Click **Create**

    ![New API Key dialog in Immich v4](assets/images/Immich%20-%20New%20API%20Key.png)

5. Copy the API key and store it securely — you won't be able to see it again.

> [!TIP]
> Delete your API key after migration is complete to avoid leaving unused credentials. (see [Cleanup](cleanup-after-migration.md))
