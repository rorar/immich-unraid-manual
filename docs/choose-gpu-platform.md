# Step 3: Choose Your GPU Platform

Before downloading templates, determine which GPU acceleration you want to use. This affects which **server** template (for video transcoding) and which **machine learning** template (for face recognition and image search) you need.

```mermaid
graph TD
    A[What GPU do you have?] --> B{NVIDIA?}
    A --> C{Intel iGPU or Arc?}
    A --> D{AMD?}
    A --> E{No GPU / CPU only}

    B --> B1[Server: immich-server-nvenc]
    B --> B2[ML: immich-machine-learning-cuda]

    C --> C1[Server: immich-server-qsv-vaapi]
    C --> C2[ML: immich-machine-learning-openvino]

    D --> D1[Server: immich-server-qsv-vaapi]
    D --> D2{RDNA 2 or newer?}
    D2 -->|Yes| D3[ML: immich-machine-learning-rocm]
    D2 -->|No, faster| D4[ML: immich-machine-learning-rocm with ROCM_OLDER_CARD = true]
    D2 -->|No, simple| D5[ML: immich-machine-learning]

    E --> E1[Server: immich-server]
    E --> E2[ML: immich-machine-learning]
```

| GPU | Server Template (Transcoding) | ML Template (Inference) |
|-----|-------------------------------|------------------------|
| **None / CPU only** | `immich-server` | `immich-machine-learning` |
| **Intel** (iGPU such as N100, UHD or Iris, or Arc) | `immich-server-qsv-vaapi` | `immich-machine-learning-openvino` |
| **AMD RDNA 2 or newer** (RX 6000, RX 7000, RX 9000) | `immich-server-qsv-vaapi` | `immich-machine-learning-rocm` |
| **Older AMD** (Polaris, Vega, RX 5000) | `immich-server-qsv-vaapi` | `immich-machine-learning-rocm` with [`ROCM_OLDER_CARD`](rocm-older-amd-cards.md) set to `true`, or `immich-machine-learning` (CPU) |
| **NVIDIA** (Pascal+) | `immich-server-nvenc` | `immich-machine-learning-cuda` |

In Community Apps, the two CPU templates have the names `immich-server-cpu` and `immich-machine-learning-cpu`.

You can change the machine learning template later. Your photos and the results so far stay as they are.

## Before you choose a graphics card template

- **AMD (ROCm):** The image needs about 25 GB, and Immich recommends 35 GB of free space. The Docker image of Unraid has only 20 GB by default. See [Hardware and Prerequisites](hardware-and-prerequisites.md).
- **NVIDIA (CUDA):** Immich needs driver version 545 or newer.
- **Intel (OpenVINO):** Immich names Iris Xe and Arc as examples. It warns that integrated graphics cause problems more often, above all on older processors or with little RAM. If machine learning fails, use the CPU template.

## AMD cards that need an extra setting

| Card | Setting in the ROCm template | Tested by us |
|---|---|---|
| RX 5000, Vega, Polaris | **ROCM_OLDER_CARD** = `true`. The container then builds the missing libraries at the first start. See [ROCm on Older AMD Cards](rocm-older-amd-cards.md). | Only RX 5600 XT |
| RX 6600, RX 6700 | Add the variable `HSA_OVERRIDE_GFX_VERSION` with the value `10.3.0`, and keep **ROCM_OLDER_CARD** at `false` | No |

The ROCm image of Immich v4.0.1 has no files for these cards. Without the setting, the models fail to load or crash.

Do not mix up the two settings. On the RX 5600 XT, `HSA_OVERRIDE_GFX_VERSION` made even simple calculations fail.
