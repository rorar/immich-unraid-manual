# Google Takeout Phase 3 — Import with PhotoMigrator
PhotoMigrator is a tool to help with the migration of photos from Google Takeout and other services to Immich. It automates importing photos including metadata handling and organizing files in the correct structure for Immich.

---

## PhotoMigrator Setup

### Open the template

Use the option that you chose in [Step 4](download-docker-templates.md). The guide remembers your choice on the next pages.

=== "Option A: Community Apps"

    Quicklink to the template in the app store (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Apps?search=rorar+photomigrator
    ```

    1. Open the quicklink, or go to the ![Apps](assets/images/Unraid%20-%20Tab%20Apps.png){: .inline-button } tab and search for `rorar photomigrator`
    2. Find `photomigrator` and click ![Install](assets/images/Unraid%20-%20Tab%20Apps%20-%20Button%20Install.png){: .inline-button }. If Unraid opens the details of the app at once, click the button there.
    3. If the window **Attention** appears, read the requirements and click **OK**. Unraid opens the settings form.
    4. Check **Network Type**. If it does not show `Custom : immich_internal`, change it. Community Apps 2026.12.24 and older selects a different network, for example `Custom : br0`.

=== "Option B: Terminal"

    Quicklink to add a new Docker container (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Docker/AddContainer
    ```

    1. Open the quicklink, or go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab → ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button }
    2. Open the **Template** list and select `photomigrator` under **Default templates**
    3. Check that **Network Type** shows `Custom : immich_internal`

With both options, the field must look like this before you continue:

![Network Type with the value Custom : immich_internal](assets/images/Unraid%20-%20Template%20general%20-%20Network%20Type.png)

### Fill out the form

1. Configure the volume mappings:

    | Container Path | Host Path | Purpose |
    |----------------|-----------|---------|
    | `/app/config` | `/mnt/user/appdata/photomigrator/config` | Config files (Config.ini, docker.conf) |
    | `/app/data/admin` | **`/mnt/user/immich/Takeout`** | Folder that contains your `google-takeout` folder |

2. Set **PHOTOMIGRATOR_BOOTSTRAP_ADMIN_PASS** to a password of your choice, and **PHOTOMIGRATOR_WEB_SECRET** to a long random text (for example from `openssl rand -hex 32` in the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal)
3. Hit ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } to start the container.
4. Access the PhotoMigrator web UI at `http://<your-unraid-ip>:6078/app/`

> [!NOTE]
> The mount target is `/app/data/admin` because PhotoMigrator's file browser uses per-user subdirectories. The default `admin` user browses under `/app/data/admin/`. With this mapping, your `google-takeout` folder appears under **Browse** → **Home (data)** in the web UI.
>
> PhotoMigrator does not accept `/app/data/admin` itself as an input folder. It shows the message "The user root folder cannot be used directly as an input/output path". For this reason, your files must be in the `google-takeout` subfolder.

---

## Quick Start Guide: Import Google Takeout Photos to Immich

These steps match PhotoMigrator 5.0.0. Older versions have a different layout.

### Set Immich settings
1. Open the PhotoMigrator web UI at `http://<your-unraid-ip>:6078/app/`
2. Log in as `admin` with the password that you set in the template. If you used an older template without this field, the password is `admin123`. Change it, because it is publicly known.
3. Go to **Settings** → **Service credentials** → **Immich Photos**
4. Fill out:
    - **URL** (`IMMICH_URL`): `http://immich-server:2283` (uses container name since both are on `immich_internal`)
    - **Account:** `Account 1`
    - **Sign in with:** `API key`
    - **API key user** (`IMMICH_API_KEY_USER_1`): Paste in your Immich API key from section [Create an API-Key](immich-setup-verify-and-configure.md#create-an-api-key)
    - Leave the optional fields empty
5. Click **Save config** and confirm with **Overwrite** to save your Immich connection settings.

![Immich settings in PhotoMigrator 5](assets/images/PhotoMigrator%20-%20Settings%20-%20Immich%20Photos.png)

### Prepare your photo library

> [!CAUTION]
> PhotoMigrator moves extracted files out of the input folder and then deletes that folder. If you chose `tar`, do **not** select the `google-takeout` folder, because PhotoMigrator would delete your `.tgz` files with it. Select the `Takeout` folder inside it.

1. Go to **Google Takeout** in the sidebar
2. Click **Browse** next to **Takeout folder**, then click **Home (data)**
3. Open the folder that matches your export (double-click):
    - `zip`: `google-takeout`
    - `tar`: `google-takeout`, then `Takeout`
4. Click **Use Current** to set the path. The dialog only shows folders, so your `zip` files are not listed.

    ![Folder dialog in PhotoMigrator with the google-takeout folder](assets/images/PhotoMigrator%20-%20Select%20Folder.png)

5. Optionally change settings, but the defaults should be fine
6. Click **Run**. PhotoMigrator opens the **Activity** page.
7. The log asks `Do you want to continue? (yes/no)`. Click **Yes** below the log, otherwise nothing happens.

    ![PhotoMigrator waits for a confirmation below the log](assets/images/PhotoMigrator%20-%20Activity%20-%20Confirm.png)

8. Grab a cup of coffee - the procedure can take a while depending on your photo library size

The result is a new folder. It contains `ALL_PHOTOS` (sorted by year and month) and `Albums` (one folder per album):

- `zip`: `google-takeout_processed_<date>`
- `tar`: `google-takeout/Takeout_processed_<date>`

### Import your Google Takeout photo library to Immich
1. Go to **Immich Photos** in the sidebar
2. Under **Choose an action**, select **Upload All**

    ![Upload All in PhotoMigrator](assets/images/PhotoMigrator%20-%20Immich%20Photos%20-%20Upload%20All.png)

3. Click **Browse** next to **Input Folder**, open the `..._processed_<date>` folder from the previous section, and click **Use Current**
4. Leave **Albums Folders** empty. PhotoMigrator finds the `Albums` folder and creates one Immich album per subfolder.
5. Click **Run** to start your library import. The log asks for a confirmation again. Click **Yes**.

> [!NOTE]
> - The import process can take a while depending on the size of your library and your network speed. Be patient and monitor the logs for progress and any potential issues.
> - *Your system will be under heavy load during the import*, especially if you have a large library. This is normal as Immich processes each photo (generating thumbnails, extracting metadata, etc.) after upload.
> - For detailed instructions on all features and migration options, see the [PhotoMigrator repository](https://github.com/jaimetur/PhotoMigrator) and its [Immich help page](https://github.com/jaimetur/PhotoMigrator/blob/main/help/08-immich-photos.md).
