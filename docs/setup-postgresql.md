# Step 5: PostgreSQL Setup

Quicklink to add a new Docker container (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Docker/AddContainer
```

1. Go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab → ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button }
2. Select the template you downloaded (`immich-postgres-official`)
3. Configure:
    - **Name:** `immich-vectorchord-db` (the template pre-fills a longer name such as `immich-vectorchord-db-official`. Change it, because the Immich server looks up the database by this name.)
    - **Network:** `immich_internal`
    - **POSTGRES_PASSWORD:** Set a strong password! Generate one in the terminal:

        ```bash
        openssl rand -base64 32 | tr -dc A-Za-z0-9 | head -c 32
        ```

    - **POSTGRES_USER:** `postgres`
    - **POSTGRES_DB:** `immich`
    - **Path: DB Data:** `/mnt/cache/appdata/immich-vectorchord-db/` (if your SSD/NVMe pool has a different name, replace `cache` with that name)

    ![Database settings in the Unraid template](assets/images/Unraid%20-%20Template%20PostgreSQL%20-%20Settings.png)

4. Hit ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } to start the container.

> [!WARNING]
> Remember/copy your `POSTGRES_PASSWORD` — you'll need the exact same value in the `immich-server` configuration.

> [!IMPORTANT]
> Do not use a `/mnt/user/...` path for the database. The database checks its file system and does not start on Unraid user shares. The log then shows `PGDATA is on 'fuseblk', which is not safe for a PostgreSQL database`.

> [!NOTE]
> - This template is for new installations. To upgrade an existing PostgreSQL 18 database, see [Upgrade to Immich v4](upgrade-to-immich-v4.md).
> - You don't need to set a port. See [FAQ](faq.md#q-do-i-need-to-set-ports-while-using-immich_internal).
