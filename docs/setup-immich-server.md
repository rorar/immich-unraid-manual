# Step 8: Immich Server Setup

The main application — web UI, API, and background workers.

## Open the template

Use the option that you chose in [Step 4](download-docker-templates.md). The guide remembers your choice on the next pages.

=== "Option A: Community Apps"

    Quicklink to the template in the app store (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Apps?search=rorar+immich-server
    ```

    1. Open the quicklink, or go to the ![Apps](assets/images/Unraid%20-%20Tab%20Apps.png){: .inline-button } tab and search for `rorar immich-server`
    2. Find the template for your GPU (see [Step 3](choose-gpu-platform.md)): `immich-server-cpu`, `immich-server-qsv-vaapi` or `immich-server-nvenc`. Then click ![Install](assets/images/Unraid%20-%20Tab%20Apps%20-%20Button%20Install.png){: .inline-button }.
    3. If the window **Attention** appears, read the requirements and click **OK**. Unraid opens the settings form.
    4. Check **Network Type**. If it does not show `Custom : immich_internal`, change it. Community Apps 2026.12.24 and older selects a different network, for example `Custom : br0`.

=== "Option B: Terminal"

    Quicklink to add a new Docker container (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Docker/AddContainer
    ```

    1. Open the quicklink, or go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab → ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button }
    2. Open the **Template** list and select the template for your GPU (see [Step 3](choose-gpu-platform.md)): `immich-server` (CPU), `immich-server-qsv-vaapi` or `immich-server-nvenc`. You find it under **Default templates**
    3. Check that **Network Type** shows `Custom : immich_internal`

With both options, the field must look like this before you continue:

![Network Type with the value Custom : immich_internal](assets/images/Unraid%20-%20Template%20general%20-%20Network%20Type.png)

## Fill out the form

1. Configure:
    - **Name:** `immich-server` (the template pre-fills a name with a suffix such as `-cpu` or `-nvenc`. Remove the suffix, because PhotoMigrator and Immich Power Tools look up the server by this name.)
    - **DB_HOSTNAME:** `immich-vectorchord-db` (must match the database container name)
    - **DB_PORT:** Keep `5432`, even if another PostgreSQL container on your server uses this port. The containers talk to each other inside `immich_internal`, so the ports do not collide.
    - **DB_PASSWORD:** The exact same password you set in [Step 5](setup-postgresql.md)
    - **REDIS_HOSTNAME:** `immich-valkey` (must match the Valkey container name)
    - All HDD/SSD storage paths should already point to the correct shares (`/mnt/user/immich/` and `/mnt/user/immich-gen/`)
    - **SSD: Server Cache:** `/mnt/user/appdata/immich/server-cache/` (new in Immich v4, the default is fine)
2. Hit ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } to start the container.

> [!NOTE]
> Does the container fail with `error while creating mount source path '/etc/localtime'`? See the [FAQ](faq.md#q-why-does-a-container-fail-with-an-etclocaltime-error).

> [!TIP]
> Do you want to open Immich from outside your home? You can add [Tailscale](tailscale.md) now or later.

## Check the names and networks

The containers only find each other if their names and networks are correct. Run this command in the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal:

```bash
docker inspect -f '{{.Name}}: {{range $name, $_ := .NetworkSettings.Networks}}{{$name}} {{end}}' immich-vectorchord-db immich-valkey immich-machine-learning immich-server
```

The output must look like this:

```
/immich-vectorchord-db: immich_internal
/immich-valkey: immich_internal
/immich-machine-learning: immich_internal
/immich-server: immich_internal
```

- **A different network, for example `br0`:** Change it as described in the [FAQ](faq.md#q-why-does-the-immich-server-not-find-the-database).
- **`no such object`:** The container has a different name. Edit it and change **Name**.

## Open Immich

Open Immich at `http://<your-unraid-ip>:2283` and create your admin account.
