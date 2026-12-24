# Step 4: Download Docker Templates

You can get the templates in two ways. Both lead to the same settings form, so the next steps are the same.

## Option A: Community Apps

All templates of this guide are in the Unraid app store.

Quicklink to all templates of this guide (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Apps?search=rorar+immich
```

1. Open the quicklink, or go to the ![Apps](assets/images/Unraid%20-%20Tab%20Apps.png){: .inline-button } tab and search for `rorar immich`
2. Choose the template from the table
3. Check that it comes from **rorar's Repository**, because the store has other Immich templates too
4. Click ![Install](assets/images/Unraid%20-%20Tab%20Apps%20-%20Button%20Install.png){: .inline-button }. Unraid opens the settings form.
5. Fill out the form with the values from the step in the last column

| Template | Needed for | Settings |
|---|---|---|
| `immich-vectorchord-db` | Everyone | [Step 5](setup-postgresql.md) |
| `immich-valkey` | Everyone | [Step 6](setup-valkey.md) |
| `immich-machine-learning-cpu`, `-cuda`, `-openvino` or `-rocm` | Everyone, choose one ([Step 3](choose-gpu-platform.md)) | [Step 7](setup-machine-learning.md) |
| `immich-server-cpu`, `-qsv-vaapi` or `-nvenc` | Everyone, choose one ([Step 3](choose-gpu-platform.md)) | [Step 8](setup-immich-server.md) |
| `photomigrator` | Google Takeout only | [Phase 3](google-takeout-import-with-photomigrator.md) |
| `immich-power-tools` | Optional | [Immich Power Tools](immich-power-tools.md) |

> [!IMPORTANT]
> Install the containers one after the other, in the order of the table. In Steps 5 to 8, skip the instructions to click ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button } and to select a template. Everything else stays the same, including the **Name** that you have to change in Steps 7 and 8.

## Option B: Download in the terminal

Quicklink to the Unraid terminal (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Terminal
```

Open the Unraid web interface and open the terminal (click the ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } icon in the top right corner of the navigation bar). Then download the templates you need.

> [!NOTE]
> `wget` downloads files from the web. The `-P` flag sets the download directory. The templates then appear under **Default templates** in the template list.

> [!WARNING]
> Do not save the templates to `templates-user`. Unraid stores your own settings there as `my-<container name>.xml`. If the original template is in the same folder, Unraid can open it in place of your settings, and your changes seem to be lost. Did you follow an older version of this guide? See the [FAQ](faq.md#q-why-are-my-container-settings-gone-when-i-edit-a-container).

### PostgreSQL

The official database image of the Immich team, with PostgreSQL 19 and VectorChord 1.5.0:

```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-postgres-official.xml
```

> [!NOTE]
> Older versions of this guide also offered an experimental template (`immich-vectorchord-db`). It is outdated now, because the official image has a newer VectorChord version. Existing installations can keep it.

### **Valkey** (cache/message broker):
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-valkey.xml
```

### Machine Learning template (choose one based on your GPU):

#### **CPU only** — no GPU acceleration:
*CPU inference is possible but will be much slower for tasks like face recognition and CLIP-based search. Only recommended if you have a powerful CPU and a small library. Will work but expect slower performance and high load on the CPU.*
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-machine-learning.xml
```

#### **NVIDIA CUDA:**
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-machine-learning-cuda.xml
```

#### **Intel OpenVINO:**
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-machine-learning-openvino.xml
```

#### **AMD ROCm** — RDNA 2 or newer (RX 6000, RX 7000, RX 9000), older cards with [ROCM_OLDER_CARD](rocm-older-amd-cards.md):
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-machine-learning-rocm.xml
```

### Server template (choose one based on your GPU):
*These templates are for video transcoding. If you don't have a GPU or don't want to use it for transcoding, choose the CPU-only template.*

#### **CPU only** — no GPU transcoding:
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-server.xml
```

#### **Intel QSV / AMD VAAPI** — uses `/dev/dri`:
*You can also use your Intel iGPU ("inbuilt graphics card" in your CPU) for transcoding with Quick Sync Video (QSV) or your AMD GPU with VAAPI. Both use the same template since they both leverage `/dev/dri` for hardware acceleration.*
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-server-qsv-vaapi.xml
```

#### **NVIDIA NVENC** — uses `--runtime=nvidia`:
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-server-nvenc.xml
```

### **PhotoMigrator** (for Google Takeout migration):
```bash
wget -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/photomigrator.xml
```
