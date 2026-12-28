# Step 5: PostgreSQL Setup

## Open the template

Use the option that you chose in [Step 4](download-docker-templates.md). The guide remembers your choice on the next pages.

=== "Option A: Community Apps"

    Quicklink to the template in the app store (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Apps?search=rorar+immich-vectorchord-db
    ```

    1. Open the quicklink, or go to the ![Apps](assets/images/Unraid%20-%20Tab%20Apps.png){: .inline-button } tab and search for `rorar immich-vectorchord-db`
    2. Find `immich-vectorchord-db` and click ![Install](assets/images/Unraid%20-%20Tab%20Apps%20-%20Button%20Install.png){: .inline-button }.
    3. If the window **Attention** appears, read the requirements and click **OK**. Unraid opens the settings form.
    4. Check **Network Type**. If it does not show `Custom : immich_internal`, change it. Community Apps 2026.12.24 and older selects a different network, for example `Custom : br0`.

=== "Option B: Terminal"

    Quicklink to add a new Docker container (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Docker/AddContainer
    ```

    1. Open the quicklink, or go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab → ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button }
    2. Open the **Template** list and select `immich-postgres-official` under **Default templates**
    3. Check that **Network Type** shows `Custom : immich_internal`

With both options, the field must look like this before you continue:

![Network Type with the value Custom : immich_internal](assets/images/Unraid%20-%20Template%20general%20-%20Network%20Type.png)

## Fill out the form

1. Configure:
    - **Name:** `immich-vectorchord-db` (keep this name, because the Immich server looks up the database by it. Does your template show `immich-vectorchord-db-official`? Then it is an older version, and you have to change the name.)
    - **POSTGRES_PASSWORD:** Set a strong password! Replace the default `postgres`. Generate one in the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal:

        ```bash
        openssl rand -base64 32 | tr -dc A-Za-z0-9 | head -c 32
        ```

    - **POSTGRES_USER:** `postgres`
    - **POSTGRES_DB:** `immich`
    - **Path: DB Data:** `/mnt/cache/appdata/immich-vectorchord-db/` (if your SSD/NVMe pool has a different name, replace `cache` with that name)
    - **DB_STORAGE_TYPE:** Keep `SSD`. Choose `HDD` only if your server has no SSD.
    - **Variable: TZ:** Your time zone, for example `Europe/Berlin`

    ![Database settings in the Unraid template](assets/images/Unraid%20-%20Template%20PostgreSQL%20-%20Settings.png)

2. Hit ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } to start the container.

3. Check that the database runs. Wait 30 seconds, then run this command in the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal:

    ```bash
    docker exec immich-vectorchord-db pg_isready -U postgres
    ```

    The output must end with `accepting connections`. If not, read the log: `docker logs --tail 30 immich-vectorchord-db`

> [!WARNING]
> Remember/copy your `POSTGRES_PASSWORD` — you'll need the exact same value in the `immich-server` configuration.

> [!IMPORTANT]
> Do not use a `/mnt/user/...` path for the database. The database checks its file system and does not start on Unraid user shares. The log then shows `PGDATA is on 'fuseblk', which is not safe for a PostgreSQL database`.

> [!NOTE]
> - This template is for new installations. To upgrade an existing PostgreSQL 18 database, see [Upgrade to Immich v4](upgrade-to-immich-v4.md).
> - You don't need to set a port. See [FAQ](faq.md#q-do-i-need-to-set-ports-while-using-immich_internal).
