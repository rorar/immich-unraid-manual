# Immich Power Tools
[Immich Power Tools](https://github.com/immich-power-tools/immich-power-tools) is an unofficial client for advanced library management. It connects to both the Immich API and directly to the PostgreSQL database for operations that aren't available in the standard Immich UI.

**Features:**
- Bulk people/face management with smart merge
- Location enrichment for assets missing geolocation
- Album discovery (suggests albums from your library)
- Library analytics (EXIF data, temporal distribution)
- Natural language search (optional, requires AI provider)
- Bulk date adjustment for fixing timestamps

## Open the template

The guide remembers the option that you chose in the previous steps.

=== "Option A: Community Apps"

    Quicklink to the template in the app store (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Apps?search=rorar+immich-power-tools
    ```

    1. Open the quicklink, or go to the ![Apps](assets/images/Unraid%20-%20Tab%20Apps.png){: .inline-button } tab and search for `rorar immich-power-tools`
    2. Find `immich-power-tools` and click ![Install](assets/images/Unraid%20-%20Tab%20Apps%20-%20Button%20Install.png){: .inline-button }. If Unraid opens the details of the app at once, click the button there.
    3. If the window **Attention** appears, read the requirements and click **OK**. Unraid opens the settings form.
    4. Check **Network Type**. If it does not show `Custom : immich_internal`, change it. Community Apps 2026.12.24 and older selects a different network, for example `Custom : br0`.

=== "Option B: Terminal"

    Download the template:

    ```bash
    wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-power-tools.xml
    ```

    Quicklink to add a new Docker container (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Docker/AddContainer
    ```

    1. Open the quicklink, or go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab → ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button }
    2. Open the **Template** list and select `immich-power-tools` under **Default templates**
    3. Check that **Network Type** shows `Custom : immich_internal`

With both options, the field must look like this before you continue:

![Network Type with the value Custom : immich_internal](assets/images/Unraid%20-%20Template%20general%20-%20Network%20Type.png)

## Fill out the form

1. Configure:
    - **IMMICH_URL:** `http://immich-server:2283` (pre-configured)
    - **IMMICH_API_KEY:** Paste your Immich API key (with ALL permissions)
    - **DB_HOST:** `immich-vectorchord-db` (pre-configured, must match your DB container name)
    - **DB_PASSWORD:** The same password you set for PostgreSQL in [Step 5](setup-postgresql.md)
    - **Port: Web UI:** `3000`. If another container already uses this port, choose a free one, for example `3005`. The Firefox container from the Takeout download uses `3000` by default.
2. Hit ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } to start the container.
3. Access Power Tools at `http://<your-unraid-ip>:3000` (or the port that you chose)

**Optional:** For natural language search, configure AI provider settings under Advanced (supports OpenAI, Ollama, and other OpenAI-compatible APIs).

**Note:** Add this container to your `Immich` folder in FolderView3 after the `immich-server` container. If you used the command in [Step 9](container-start-order-folderview3.md), run it again.
