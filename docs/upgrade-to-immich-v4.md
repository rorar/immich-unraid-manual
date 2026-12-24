# Upgrade to Immich v4

This page is for existing installations that followed an older version of this guide. For a new installation, start with [Hardware & Prerequisites](hardware-and-prerequisites.md).

**What you do here:**

1. Update the mobile apps
2. Back up the database
3. Upgrade Immich to v4
4. Fix four settings
5. Optional: upgrade the database to PostgreSQL 19

We tested these steps on Unraid 7.3.2 with a copy of a real database (about 10,000 photos and videos): from Immich v3.4.1 to v4.0.1, and from PostgreSQL 18 to 19. We also tested both ways back.

> [!CAUTION]
> Immich changes the database during the first start of v4. An older Immich version cannot use this database anymore. You can only go back with the backup from step 2, so do not skip it.

> [!NOTE]
> The templates load the newest Immich version (`release`). If you installed container updates since 18 December 2026, you probably have v4 already. Check the version at the bottom left of the Immich web UI. If it shows v4, continue with [step 4](#4-fix-four-settings).

## 1. Update the mobile apps

Immich v4 does not work with version 2 of the mobile app. Update the app on all phones to version 3 or 4 first.

## 2. Back up the database

The database holds your albums, people, faces and all other information about your photos. It does not hold the photos themselves.

1. Open the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal: `http://<your-unraid-ip>/Terminal`
2. Create the backup. This only reads the database, so Immich can keep running:

    ```bash
    docker exec immich-vectorchord-db pg_dump --clean --if-exists -U postgres -d immich | gzip > /mnt/user/immich/backups/before-v4.sql.gz
    ```

3. Check the backup. The last lines must contain `PostgreSQL database dump complete`:

    ```bash
    gzip -t /mnt/user/immich/backups/before-v4.sql.gz && zcat /mnt/user/immich/backups/before-v4.sql.gz | tail -5
    ```

4. Write down your current Immich version, for example `v3.4.1`. You need it if you want to go back.

## 3. Upgrade Immich to v4

1. Go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab and click ![Check for Updates](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Check%20for%20Updates.png){: .inline-button }
2. Update `immich-server` and `immich-machine-learning`
3. Wait a few minutes, then check the log:

    ```bash
    docker logs immich-server 2>&1 | grep -iE "drift|geodata import" | tail -5
    ```

    The upgrade is complete when you see `No schema drift detected` and `Geodata import completed`.

    > **Do not stop the server before the import is completed.** After the first start, Immich imports a new list of place names in the background. If you see `Detected schema drift` with missing `geodata_places` indexes, the import was interrupted. Restart `immich-server` and wait until it is completed.

4. Open Immich and check that your photos, albums and people are there

The machine learning service downloads new models after the upgrade. The first photos can take longer.

## 4. Fix four settings

### Health check

Older templates check the server with `wget`. The v4 image does not contain this program, so Unraid shows `immich-server` as "unhealthy" although it works.

1. Click the icon of `immich-server`, select ![Edit](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Edit.png){: .inline-button } and turn on ![Advanced View](assets/images/Unraid%20-%20Template%20general%20-%20Switch%20Advanced%20View.png){: .inline-button }
2. In **Extra Parameters**, replace `--health-cmd="wget --no-verbose --tries=1 --spider http://localhost:2283/api/server/ping || exit 1"` with:

    ```
    --health-cmd="immich-healthcheck"
    ```

3. Stay on this page for the next setting

### Server cache

Immich recommends a cache folder for the server since v4.

1. Click ![Add another Path, Port, Variable, Label or Device](assets/images/Unraid%20-%20Template%20general%20-%20Add%20another%20Path%20Port%20Variable%20Label%20or%20Device.png){: .inline-button }
2. Fill out:
    - **Config Type:** `Path`
    - **Name:** `SSD: Server Cache`
    - **Container Path:** `/cache`
    - **Host Path:** `/mnt/user/appdata/immich/server-cache/`
    - **Access Mode:** `Read/Write`
3. Click ![Add](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Add.png){: .inline-button }, then ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }

### Database port

The older database template opened port 5432 for your whole home network. Immich does not need this port, because the containers talk to each other inside `immich_internal`.

1. Stop `immich-server`
2. Click the icon of `immich-vectorchord-db`, select ![Edit](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Edit.png){: .inline-button } and click ![Remove](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Remove.png){: .inline-button } next to **Port: PostgreSQL**
3. Click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }, then start `immich-server`

Keep the port only if you connect to the database from another device.

### Hardware acceleration

- **Video:** Older versions of this guide recommended VP9. NVIDIA and AMD cards cannot encode VP9, so your CPU does this work. Choose a codec from the [codec table](immich-setup-verify-and-configure.md#2-choose-your-video-codec).
- **Machine learning on older AMD cards** (Polaris, Vega, RX 5000): the ROCm image does not support them without help. You have two options: turn on the switch `ROCM_OLDER_CARD` as described in [ROCm on Older AMD Cards](rocm-older-amd-cards.md#add-the-switch-to-an-existing-container), or use the CPU. For the CPU, edit `immich-machine-learning` and change **Repository** to `ghcr.io/immich-app/immich-machine-learning:release`.

## 5. Optional: upgrade to PostgreSQL 19

Immich v4 still works with PostgreSQL 18. The Immich team recommends version 19 and plans to stop the support for versions older than 18 later. So there is no hurry.

> [!IMPORTANT]
> The new database images do not start on `/mnt/user/...` paths. This is why step 4 of this list changes the path. Your files stay where they are.

1. Create a new backup, as in [step 2](#2-back-up-the-database). Use a different file name, for example `before-pg19.sql.gz`.
2. Check that your `appdata` share is stored on an SSD/NVMe pool. This command must list the folder `18`:

    ```bash
    ls /mnt/cache/appdata/immich-vectorchord-db/
    ```

    If your pool has a different name, replace `cache` with that name here and in the next steps.

3. Stop `immich-server`
4. Click the icon of `immich-vectorchord-db`, select ![Edit](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Edit.png){: .inline-button } and turn on ![Advanced View](assets/images/Unraid%20-%20Template%20general%20-%20Switch%20Advanced%20View.png){: .inline-button }. Change two values, then click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }:
    - **Repository:** `ghcr.io/immich-app/postgres:19-vectorchord1.5.0-upgrade`
    - **Path: DB Data:** `/mnt/cache/appdata/immich-vectorchord-db/`
5. Check the log. Continue only if you see `Major upgrade 18 -> 19 complete`:

    ```bash
    docker logs immich-vectorchord-db 2>&1 | grep major-upgrade
    ```

6. Edit the container again and change **Repository** to `ghcr.io/immich-app/postgres:19-vectorchord1.5.0`. The `-upgrade` image is only for the upgrade itself.
7. Start `immich-server` and check that your photos and the search work

The old database stays in `18/docker.bak` inside the database folder. Delete `docker.bak` when everything has worked for a while.

> [!NOTE]
> We tested this with the official database image (`immich-postgres-official`). We did not test it with the older experimental template (`tensorchord/vchord-postgres`).

## Go back

### From PostgreSQL 19 to 18

Changes that you made in Immich after the PostgreSQL upgrade are lost.

1. Stop `immich-server` and `immich-vectorchord-db`
2. Restore the old folder:

    ```bash
    cd /mnt/cache/appdata/immich-vectorchord-db && mv 19 19.failed && mv 18/docker.bak 18/docker
    ```

3. Edit `immich-vectorchord-db` and change **Repository** back to `ghcr.io/immich-app/postgres:18-vectorchord0.5.3-pgvector0.8.1`
4. Start `immich-server`

### From Immich v4 to your old version

> [!CAUTION]
> This replaces the whole database with the backup from step 2. Changes that you made after the backup are lost.

If you upgraded to PostgreSQL 19, go back to PostgreSQL 18 first.

1. Stop `immich-server`
2. Replace the database with your backup:

    ```bash
    docker exec immich-vectorchord-db psql -U postgres -d postgres -c "drop database immich with (force)" -c "create database immich"
    zcat /mnt/user/immich/backups/before-v4.sql.gz | sed "s/SELECT pg_catalog.set_config('search_path', '', false);/SELECT pg_catalog.set_config('search_path', 'public, pg_catalog', true);/g" | docker exec -i immich-vectorchord-db psql -q -U postgres -d immich --set ON_ERROR_STOP=on
    ```

3. Edit `immich-server` and replace `release` in **Repository** with your old version, for example `ghcr.io/immich-app/immich-server:v3.4.1`. Do the same for `immich-machine-learning`.
