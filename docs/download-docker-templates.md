# Step 4: Download Docker Templates

You can get the templates in two ways. Both lead to the same settings form. The next steps have a tab for each option.

| | Option A: Community Apps | Option B: Terminal |
|---|---|---|
| What you do here | Nothing. You open each template in its own step. | You download the template files with commands |
| Network in the settings form | You have to select it yourself, for every container | Already selected |

## Option A: Community Apps

All templates of this guide are in the Unraid app store. Go on with [Step 5](setup-postgresql.md) and select the tab **Option A: Community Apps** there.

Quicklink to all templates of this guide (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Apps?search=rorar+immich
```

> [!IMPORTANT]
> - Install the containers one after the other, in the order of the table below.
> - Check **Network Type** in every form. It must be `Custom : immich_internal`, otherwise the containers do not find each other. Community Apps 2026.12.24 and older replaces it with a different network, for example `br0`. This [fault](https://github.com/unraid/community.applications/issues/321) is repaired in the preview version 2026.12.27.
> - The store has other Immich templates too. Use the names from the table. The cards show **rorar's Repository** or **Official Container** below the name.

## Template names

Some templates have a different name in the store and in the template list of Unraid. The template is the same.

| Needed for | Option A: name in the store | Option B: name in the template list | Settings |
|---|---|---|---|
| Everyone | `immich-vectorchord-db` | `immich-postgres-official` | [Step 5](setup-postgresql.md) |
| Everyone | `immich-valkey` | `immich-valkey` | [Step 6](setup-valkey.md) |
| Machine learning, CPU | `immich-machine-learning-cpu` | `immich-machine-learning` | [Step 7](setup-machine-learning.md) |
| Machine learning, NVIDIA | `immich-machine-learning-cuda` | `immich-machine-learning-cuda` | [Step 7](setup-machine-learning.md) |
| Machine learning, Intel | `immich-machine-learning-openvino` | `immich-machine-learning-openvino` | [Step 7](setup-machine-learning.md) |
| Machine learning, AMD | `immich-machine-learning-rocm` | `immich-machine-learning-rocm` | [Step 7](setup-machine-learning.md) |
| Server, CPU | `immich-server-cpu` | `immich-server` | [Step 8](setup-immich-server.md) |
| Server, Intel or AMD | `immich-server-qsv-vaapi` | `immich-server-qsv-vaapi` | [Step 8](setup-immich-server.md) |
| Server, NVIDIA | `immich-server-nvenc` | `immich-server-nvenc` | [Step 8](setup-immich-server.md) |
| Google Takeout only | `photomigrator` | `photomigrator` | [Phase 3](google-takeout-import-with-photomigrator.md) |
| Optional | `immich-power-tools` | `immich-power-tools` | [Immich Power Tools](immich-power-tools.md) |

You need one machine learning template and one server template. [Step 3](choose-gpu-platform.md) shows which ones fit your GPU.

## Option B: Terminal

Quicklink to the Unraid terminal (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Terminal
```

Open the Unraid web interface and open the terminal (click the ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } icon in the top right corner of the navigation bar). Then download the templates you need.

> [!NOTE]
> `wget` downloads files from the web. The `-P` flag sets the download directory. The `-N` flag replaces an older copy of the same template. Your containers and their settings do not change. The templates then appear under **Default templates** in the template list.

> [!WARNING]
> Do not save the templates to `templates-user`. Unraid stores your own settings there as `my-<container name>.xml`. If the original template is in the same folder, Unraid can open it in place of your settings, and your changes seem to be lost. Did you follow an older version of this guide? See the [FAQ](faq.md#q-why-are-my-container-settings-gone-when-i-edit-a-container).

### PostgreSQL

The official database image of the Immich team, with PostgreSQL 19 and VectorChord 1.5.0:

```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-postgres-official.xml
```

> [!NOTE]
> Older versions of this guide also offered an experimental template (`immich-vectorchord-db`). It is outdated now, because the official image has a newer VectorChord version. Existing installations can keep it.

### **Valkey** (cache/message broker):
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-valkey.xml
```

### Machine Learning template (choose one based on your GPU):

#### **CPU only** — no GPU acceleration:
*CPU inference is possible but will be much slower for tasks like face recognition and CLIP-based search. Only recommended if you have a powerful CPU and a small library. Will work but expect slower performance and high load on the CPU.*
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-machine-learning.xml
```

#### **NVIDIA CUDA:**
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-machine-learning-cuda.xml
```

#### **Intel OpenVINO:**
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-machine-learning-openvino.xml
```

#### **AMD ROCm** — RDNA 2 or newer (RX 6000, RX 7000, RX 9000), older cards with [ROCM_OLDER_CARD](rocm-older-amd-cards.md):
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-machine-learning-rocm.xml
```

### Server template (choose one based on your GPU):
*These templates are for video transcoding. If you don't have a GPU or don't want to use it for transcoding, choose the CPU-only template.*

#### **CPU only** — no GPU transcoding:
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-server.xml
```

#### **Intel QSV / AMD VAAPI** — uses `/dev/dri`:
*You can also use your Intel iGPU ("inbuilt graphics card" in your CPU) for transcoding with Quick Sync Video (QSV) or your AMD GPU with VAAPI. Both use the same template since they both leverage `/dev/dri` for hardware acceleration.*
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-server-qsv-vaapi.xml
```

#### **NVIDIA NVENC** — uses `--runtime=nvidia`:
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/immich-server-nvenc.xml
```

### **PhotoMigrator** (for Google Takeout migration):
```bash
wget -N -P /boot/config/plugins/dockerMan/templates/ https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/photomigrator.xml
```
