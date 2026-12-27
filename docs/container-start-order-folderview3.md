# Step 9: Container Start Order with FolderView3

The database must run before the Immich server starts. If the server does not find the database, it stops after about one second and stays off.

This step puts all Immich containers into one folder on the Docker page, sets the start order, and gives the database a head start of 10 seconds. The folder comes from the plugin **FolderView3**.

=== "Option A: One command"

    Run this command in the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal:

    ```bash
    wget -nv -O /tmp/setup-folder.sh https://raw.githubusercontent.com/rorar/immich-unraid-manual/main/scripts/setup-folder.sh && bash /tmp/setup-folder.sh
    ```

    The command does these things:

    1. It installs FolderView3, if it is missing
    2. It creates the folder `Immich` with the icon and the link to Immich. If you have such a folder already, it keeps the name, the icon and the settings.
    3. It turns on autostart for the Immich containers and sets the start order
    4. It gives the database 10 seconds, unless you set a different time yourself

    The command does not start or stop a container, and it keeps your other folders and the wait times of your other containers. FolderView3 sorts the autostart of all containers in the order of the Docker page, as it does each time you save a folder. If something is not clear, the command stops, keeps your settings as they are, and tells you what to do.

    Do you use a different folder plugin? Then the command stops, because two folder plugins would change the same page. This applies to FolderView, FolderView2, FolderView Plus, FolderView Pro, Docker Folder, Docker Folders, Simple Docker Folders and Simple Folders. You have two options:

    - **Keep your plugin:** Create the folder there by hand. Then do the last two steps of Option B, so that Immich starts after a reboot and the database gets its head start.
    - **Switch to FolderView3:** Remove your plugin first. FolderView3 can [import the folders](https://github.com/chodeus/folder.view3#migrating-from-folderview--folderview2) of FolderView, FolderView2 and FolderView Plus, if you export them before you remove the plugin.

    You can find a copy of the old settings in `/boot/config/plugins/folder.view3/backup-immich-folder/`.

    The output must end with this list. `immich-power-tools` is only in the list if you installed it.

    ```
    Start order after a reboot:
      immich-vectorchord-db 10
      immich-valkey
      immich-machine-learning
      immich-server
    ```

    Reload the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab to see the folder.

=== "Option B: By hand"

    Quicklink to search for FolderView3 (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Apps?search=folderview3
    ```

    1. Go to the ![Apps](assets/images/Unraid%20-%20Tab%20Apps.png){: .inline-button } tab → search for **FolderView3** → ![Install](assets/images/Unraid%20-%20Tab%20Apps%20-%20Button%20Install.png){: .inline-button }
    2. Go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab
    3. Scroll down and click ![Add Folder](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add-Folder%20%28FolderView3%29.png){: .inline-button }
    4. **Name:** `Immich`
    5. **Icon (use the following URL):**

        ```
        https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/docker_icons/immich-logo.png
        ```

    6. **Folder WebUI:** On
    7. **WebUI URL:** `http://<your-unraid-ip>:2283` (this will be the URL of the Immich server container)
    8. Edit the `Preview` section to your liking (optional)
    9. Drag all four Immich containers into the **correct start order and set the toggles next to them to "ON"**:

        1. `immich-vectorchord-db` (PostgreSQL)
        2. `immich-valkey` (Valkey)
        3. `immich-machine-learning` (ML)
        4. `immich-server` (Server — depends on all above)

        ![Container order in FolderView3](assets/images/Unraid%20-%20FolderView%203%20-%20Container%20Order.png)

    10. Click ![Submit](assets/images/Unraid%20-%20FolderView%203%20-%20Button%20Submit.png){: .inline-button } to save the folder configuration
    11. Back in ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab, click on the Immich folder and if the Containers weren't running before, click ![Start](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Start.png){: .inline-button }
    12. Set Autostart to "ON" for the folder, so that Immich starts after a reboot
    13. Turn on ![Advanced View](assets/images/Unraid%20-%20Template%20general%20-%20Switch%20Advanced%20View.png){: .inline-button } at the top right, open the folder, and enter `10` in the **wait** field of `immich-vectorchord-db`. Unraid then waits 10 seconds before it starts the next container.

> [!NOTE]
> - The start order and the 10 seconds apply when Unraid starts Docker, for example after a reboot.
> - ![Start](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Start.png){: .inline-button } in the menu of the folder starts all containers at the same time. This works with an existing database in most cases. If `immich-server` stays off, wait until `immich-vectorchord-db` is "healthy", then start `immich-server`.
