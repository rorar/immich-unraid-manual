# Step 8: Immich Server Setup

The main application — web UI, API, and background workers.

Quicklink to add a new Docker container (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Docker/AddContainer
```

1. Go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab → ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button }
2. Select the `immich-server` template matching your GPU (see [Step 3](choose-gpu-platform.md))
3. Configure:
    - **Name:** `immich-server` (the template pre-fills a name with a suffix such as `-cpu` or `-nvenc`. Remove the suffix, because PhotoMigrator and Immich Power Tools look up the server by this name.)
    - **Network:** `immich_internal`
    - **DB_HOSTNAME:** `immich-vectorchord-db` (must match the database container name)
    - **DB_PORT:** Keep `5432`, even if another PostgreSQL container on your server uses this port. The containers talk to each other inside `immich_internal`, so the ports do not collide.
    - **DB_PASSWORD:** The exact same password you set in [Step 5](setup-postgresql.md)
    - **REDIS_HOSTNAME:** `immich-valkey` (must match the Valkey container name)
    - All HDD/SSD storage paths should already point to the correct shares (`/mnt/user/immich/` and `/mnt/user/immich-gen/`)
    - **SSD: Server Cache:** `/mnt/user/appdata/immich/server-cache/` (new in Immich v4, the default is fine)
4. Hit ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } to start the container.

> [!NOTE]
> Does the container fail with `error while creating mount source path '/etc/localtime'`? See the [FAQ](faq.md#q-why-does-a-container-fail-with-an-etclocaltime-error).

Access Immich at `http://<your-unraid-ip>:2283` and create your admin account.
