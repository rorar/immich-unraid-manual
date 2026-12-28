# Step 2: Create Docker Network

All Immich containers need to communicate with each other by container name. We create a dedicated Docker network for this.

## Preserve custom networks

By default, Unraid removes networks that were created outside of its web interface. Change this setting first, so that `immich_internal` is kept.

> [!WARNING]
> This step stops all Docker containers for a moment. If Firefox is still downloading your Google Takeout export, wait until the downloads are finished.

Quicklink to the Docker settings (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Settings/DockerSettings
```

1. Go to ![Settings tab](assets/images/Unraid%20-%20Tab%20Settings.png){: .inline-button } → **Docker** and turn on ![Advanced View](assets/images/Unraid%20-%20Template%20general%20-%20Switch%20Advanced%20View.png){: .inline-button } (top right corner)
2. Set **Enable Docker** to `No` and click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }. The network setting can only be changed while Docker is stopped.
3. Set **Preserve user defined networks** to `Yes`
4. Set **Enable Docker** to `Yes` and click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }

Afterwards, the page shows `Yes` next to **Preserve user defined networks**:

![Docker settings in Unraid with preserved networks](assets/images/Unraid%20-%20Docker%20Settings%20-%20Preserve%20Networks.png)

## Create the network

Quicklink to the Unraid terminal (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Terminal
```

1. Open the Unraid web interface `http://<your-unraid-ip>`
2. Open the Unraid terminal (click the ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } icon in the top right corner of the navigation bar)
3. Run the following command to create the network:
```bash
docker network create immich_internal
```
4. Check **Network Type** in the settings form of each container in the next steps. It must show `Custom : immich_internal`. If you install from Community Apps 2026.12.24 or older, you have to select it yourself, because these versions select a different network.

> [!NOTE]
> If you delete the Docker image or the Docker folder later, the network is deleted too. Run the command from step 3 again before you reinstall the containers.

**Why a custom network?** Containers on the default `bridge` network communicate via host port mappings (NAT overhead). On a custom network, containers resolve each other by name directly — faster and more secure since database/cache ports don't need to be exposed to the host.
