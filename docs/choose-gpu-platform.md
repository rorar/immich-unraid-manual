# Step 3: Choose Your GPU Platform

Before downloading templates, determine which GPU acceleration you want to use. This affects which **server** template (for video transcoding) and which **machine learning** template (for face recognition and image search) you need.

```mermaid
graph TD
    A[What GPU do you have?] --> B{NVIDIA?}
    A --> C{Intel iGPU?}
    A --> D{AMD?}
    A --> E{No GPU / CPU only}

    B --> B1[Server: immich-server-nvenc]
    B --> B2[ML: immich-machine-learning-cuda]

    C --> C1[Server: immich-server-qsv-vaapi]
    C --> C2[ML: immich-machine-learning-openvino]

    D --> D1[Server: immich-server-qsv-vaapi]
    D --> D2{RDNA 2 or newer?}
    D2 -->|Yes| D3[ML: immich-machine-learning-rocm]
    D2 -->|No| D4[ML: immich-machine-learning]

    E --> E1[Server: immich-server]
    E --> E2[ML: immich-machine-learning]
```

| GPU | Server Template (Transcoding) | ML Template (Inference) |
|-----|-------------------------------|------------------------|
| **None / CPU only** | `immich-server` | `immich-machine-learning` |
| **Intel iGPU** (N100, UHD, Iris) | `immich-server-qsv-vaapi` | `immich-machine-learning-openvino` |
| **AMD RDNA 2 or newer** (RX 6000, RX 7000, RX 9000) | `immich-server-qsv-vaapi` | `immich-machine-learning-rocm` |
| **Older AMD** (Polaris, Vega, RX 5000) | `immich-server-qsv-vaapi` | `immich-machine-learning` (CPU), or `immich-machine-learning-rocm` with [extra libraries](rocm-older-amd-cards.md) |
| **NVIDIA** (Pascal+) | `immich-server-nvenc` | `immich-machine-learning-cuda` |

> [!NOTE]
> **ROCm on older AMD cards:** The ROCm image of Immich v4.0.1 has no support for them, and models fail to load or crash. Start with the CPU template, because it works with every card. For more speed, you can add the missing libraries later: [ROCm on Older AMD Cards](rocm-older-amd-cards.md). We tested this with an RX 5600 XT.
>
> **RX 6600 and RX 6700:** The image only has files for the larger RDNA 2 cards (`gfx1030`). Immich describes a workaround: add the variable `HSA_OVERRIDE_GFX_VERSION` with the value `10.3.0` to the machine learning container. We did not test it. Do not use this variable for cards before RDNA 2.
