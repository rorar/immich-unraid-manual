# Frequently Asked Questions

## Q: Why not use the imagegenius docker image?
**A:** The [imagegenius docker image](https://hub.docker.com/r/imagegenius/immich) is a pre-built container that includes Immich and its dependencies. For example machine learning for AMD GPUs aren't supported in the imagegenius image. Using the approach covered in this guide, you'll also get updates faster using official Immich docker images.
Also: This guide provides a more tailored approach to setting up Immich on Unraid.

## Q: Can I use this guide to upgrade an existing Immich setup on Unraid?
**A:** It depends on how you installed Immich.

- **With an older version of this guide:** Yes. Follow [Upgrade to Immich v4](upgrade-to-immich-v4.md).
- **In a different way**, for example with Docker Compose or the imagegenius image: this guide does not cover the upgrade.

For other installations, upgrading an existing setup requires significant changes and data migration. If you have an existing Immich setup, I recommend backing up your data, setting up a new instance of Immich following this guide, and then migrating your data from the old instance to the new one. Consult the Immich documentation and community for best practices on how to do this migration to ensure that you don't lose any data in the process.

## Q: What if I have a different GPU or want to use a different transcoding method?
**A:** The templates provided in this guide cover the most common GPU options (NVIDIA NVENC, Intel QSV, AMD VAAPI) as well as a CPU-only option. If you have a different GPU or want to use a different transcoding method, you can still use the CPU-only template for the server, but keep in mind that transcoding performance will be slower. Alternatively, you can try modifying one of the existing templates to work with your specific GPU or transcoding method, but this may require advanced knowledge of Docker and the specific requirements of your GPU.

## Q: Why have you chosen PATH living on the array inside `immich` share instead of cache for Firefox Downloads and processing?
**A:** *TL;DR:* This approach ensures that you have enough space for the entire Google Takeout export without running into issues with limited cache space.

The `immich` share on the array is used for storing the downloaded Google Takeout files because these files can be quite large and may exceed the capacity of the cache drive, especially if you have a large photo library. The array normally provides more storage space for these temporary files during the download and extraction process. Once the photos are imported into Immich, they will be processed and stored in the appropriate locations (e.g., thumbnails and generated files in `immich-gen` on cache, original photos in `immich` on array).

*However*, if you have a large cache drive and prefer to use it for the download and processing of the Google Takeout files, you can modify the path mapping for the Firefox container to point to a directory on the cache instead.

## Q: Can I use Docker Compose instead of individual containers?
**A:** While Docker Compose is a popular tool for managing multi-container applications, it is not natively supported in Unraid's Docker management system. This guide is designed to work with Unraid's native Docker management for better integration and ease of use. However, if you prefer using Docker Compose, you can set it up manually by creating a `docker-compose.yml` file (for example using @starbuck93 [Gist](https://gist.github.com/starbuck93/5ce522b007f67267869afbf13d071f40)) with the appropriate configuration for the Immich stack and running it in a terminal/using the Docker Compose Plugin on Unraid. Just keep in mind that this approach may require more manual management and troubleshooting compared to using Unraid's native Docker management.

## Q: Do I need to use the custom Docker network `immich_internal`?
**A:** It is best practice to use a custom Docker network for Immich to allow containers to communicate with each other by name and to avoid the overhead of the default `bridge` network. However, if you have a specific reason for not using a custom network, you can configure the containers to use the `bridge` network and set up host port mappings for communication. Just keep in mind that this may lead to slightly reduced performance and requires exposing database/cache ports to the host, which can be a security risk.

## Q: Do I need to set ports while using `immich_internal`?
**A:** No.
On a custom Docker network, containers communicate directly by container name and internal port. The database (5432), Valkey (6379), and machine learning (3003) containers do not need exposed ports - they are only accessed by the Immich server internally. Not exposing these ports is actually more secure since it prevents external access to your database and cache.
Only the Immich server needs a port mapping (2283) so you can access the web UI from your browser.

**Did you install the database before 25 December 2026?** The older template had a port field, and Unraid opened port 5432 for your whole home network. Immich does not need it. To close the port, edit the database container, click ![Remove](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Remove.png){: .inline-button } next to **Port: PostgreSQL**, and click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }. Keep the port only if you connect to the database from another device.

## Q: Why does the Immich server not find the database?
**A:** The containers are probably in different networks. The log of `immich-server` then shows this error:

```
getaddrinfo ENOTFOUND immich-vectorchord-db
```

This happens if you installed a container from Community Apps 2026.12.24 or older and did not change the network. These versions replace `immich_internal` with a different network, for example `br0`. On `br0`, the container also gets its own address in your home network, so other devices can reach it.

1. Find the containers with the wrong network. Use the command from [Step 8](setup-immich-server.md#check-the-names-and-networks).
2. Click the icon of the container and select ![Edit](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Edit.png){: .inline-button }
3. Set **Network Type** to `Custom : immich_internal`
4. Click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }. Your data and all other settings stay as they are.
5. Restart `immich-server`

If `immich_internal` is not in the list, create it first. See [Step 2](create-docker-network.md#create-the-network).

**Are the networks correct, and is Use Tailscale on for `immich-server`?** Set **Tailscale Userspace Networking** to `Enabled`. See [Tailscale](tailscale.md#if-something-does-not-work).

## Q: Why does a container fail with an `/etc/localtime` error?
**A:** On some Unraid 7.3.x systems, a container does not start and shows this error:

```
error while creating mount source path '/etc/localtime': mkdir /etc/localtime: file exists
```

Set the timezone again, so that Unraid recreates this file:

1. Open `http://<your-unraid-ip>/Settings/DateTime`
2. Change the timezone to a different one and click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }
3. Change it back to your timezone and click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }
4. Start the container again

This solution comes from the [Unraid forum](https://forums.unraid.net/topic/98064-support-blakeblackshear-frigate/page/63/#findComment-1622528).

## Q: Why are my container settings gone when I edit a container?
**A:** Older versions of this guide saved the templates to `/boot/config/plugins/dockerMan/templates-user/`. Unraid also stores your own settings in this folder, as `my-<container name>.xml`. If both files contain the same container name, Unraid can open the original template with its default values.

Your settings are still in the `my-*.xml` file, unless you clicked ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } in the form with the default values. To fix this, move the original templates out of the folder:

1. Open the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal: `http://<your-unraid-ip>/Terminal`
2. Run this command. It only moves the templates from this guide and does not touch your `my-*.xml` files:

    ```bash
    mkdir -p /boot/config/plugins/dockerMan/templates && cd /boot/config/plugins/dockerMan/templates-user && for f in immich-*.xml photomigrator.xml; do [ -f "$f" ] && mv "$f" ../templates/; done
    ```

3. Go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab and click ![Check for Updates](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Check%20for%20Updates.png){: .inline-button }, so that Unraid looks up the templates again
4. Edit the container and check that your settings are there **before** you click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }

## Q: Why does the database not start and show `PGDATA is on 'fuseblk'`?
**A:** The database folder is on an Unraid user share (`/mnt/user/...`). Newer database images, such as PostgreSQL 19, refuse this file system. The older image `18-vectorchord0.5.3-pgvector0.8.1` still accepts it. Edit the database container and change **Path: DB Data** from `/mnt/user/appdata/immich-vectorchord-db/` to `/mnt/cache/appdata/immich-vectorchord-db/`. If your pool has a different name, replace `cache` with that name. Both paths lead to the same files, as long as your `appdata` share is stored on that pool.

## Q: Why is `immich-server` always "unhealthy"?
**A:** Older templates check the server with `wget`, but the Immich v4 image does not contain this program. Immich itself works. To fix the status, edit the container, turn on ![Advanced View](assets/images/Unraid%20-%20Template%20general%20-%20Switch%20Advanced%20View.png){: .inline-button } and replace this part in **Extra Parameters**:

```
--health-cmd="wget --no-verbose --tries=1 --spider http://localhost:2283/api/server/ping || exit 1"
```

with this:

```
--health-cmd="immich-healthcheck"
```
