# Step 7: Machine Learning Setup

The ML service handles face recognition, CLIP-based image search, and OCR. Models are downloaded on first use and cached (several GB).

## Open the template

Use the option that you chose in [Step 4](download-docker-templates.md). The guide remembers your choice on the next pages.

=== "Option A: Community Apps"

    Quicklink to the template in the app store (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Apps?search=rorar+immich+machine+learning
    ```

    1. Open the quicklink, or go to the ![Apps](assets/images/Unraid%20-%20Tab%20Apps.png){: .inline-button } tab and search for `rorar immich machine learning`
    2. Find the template for your GPU (see [Step 3](choose-gpu-platform.md)): `immich-machine-learning-cpu`, `immich-machine-learning-cuda`, `immich-machine-learning-openvino` or `immich-machine-learning-rocm`. Then click ![Install](assets/images/Unraid%20-%20Tab%20Apps%20-%20Button%20Install.png){: .inline-button }.
    3. If the window **Attention** appears, read the requirements and click **OK**. Unraid opens the settings form.
    4. Check **Network Type**. If it does not show `Custom : immich_internal`, change it. Community Apps 2026.12.24 and older selects a different network, for example `Custom : br0`.

=== "Option B: Terminal"

    Quicklink to add a new Docker container (paste into your browser while logged into Unraid):

    ```
    http://<your-unraid-ip>/Docker/AddContainer
    ```

    1. Open the quicklink, or go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab → ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button }
    2. Open the **Template** list and select the template for your GPU (see [Step 3](choose-gpu-platform.md)): `immich-machine-learning` (CPU), `immich-machine-learning-cuda`, `immich-machine-learning-openvino` or `immich-machine-learning-rocm`. You find it under **Default templates**
    3. Check that **Network Type** shows `Custom : immich_internal`

With both options, the field must look like this before you continue:

![Network Type with the value Custom : immich_internal](assets/images/Unraid%20-%20Template%20general%20-%20Network%20Type.png)

## Fill out the form

1. Configure:
    - **Name:** `immich-machine-learning` (the template pre-fills a name with a suffix such as `-cpu` or `-rocm`. Remove the suffix, because the Immich server looks up the ML service by this name.)
    - **Path: Model Cache:** `/mnt/user/appdata/immich/model-cache/` (default is fine as long as it points to a path with an SSD/NVMe for better performance)
    - **ROCM_OLDER_CARD** (ROCm template only): `true` for AMD cards from before RDNA 2, for example Polaris, Vega and RX 5000. Keep `false` for newer cards. The RX 6600 and RX 6700 need [a different setting](choose-gpu-platform.md#amd-cards-that-need-an-extra-setting).
2. Hit ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } to start the container. With **ROCM_OLDER_CARD**, the first start takes 5 to 10 minutes. See [ROCm on Older AMD Cards](rocm-older-amd-cards.md).

> [!NOTE]
> - The models (more than 2 GB) are downloaded when you upload the first photo. Face recognition and search start after that.
> - With ROCm, the first photos take longer, because Immich translates each model once for your card. This can take several minutes per model.
> - You don't need to set a port. See [FAQ](faq.md#q-do-i-need-to-set-ports-while-using-immich_internal).

## Variables

The defaults are right for most servers. Click ![Show more settings](assets/images/Unraid%20-%20Template%20general%20-%20Show%20more%20settings.png){: .inline-button } in the template to see the fields that are marked with "more settings".

| Variable | Default | When to change it |
|---|---|---|
| **ROCM_OLDER_CARD** (ROCm template only) | `false` | Set it to `true` for AMD cards from before RDNA 2, for example the RX 5600 XT |
| **MACHINE_LEARNING_WORKER_TIMEOUT** (more settings) | `300`, with ROCm `900` | Increase it if the log shows `WORKER TIMEOUT`. It is the time in seconds before Immich restarts a worker that does not answer. |
| **MACHINE_LEARNING_MODEL_TTL** (more settings) | `300` | Set it to `0` to keep the models in memory. The first search after a break is then faster, but the memory stays in use. |
| **MACHINE_LEARNING_WORKERS** (more settings) | `1` | Keep `1` with one graphics card. Each worker loads its own copy of the models. |
| **IMMICH_LOG_LEVEL** (more settings) | `log` | Set it to `debug` while you look for a problem |

For several NVIDIA or Intel cards, set **MACHINE_LEARNING_WORKERS** to the number of cards. Then add the variable `MACHINE_LEARNING_DEVICE_IDS` with the numbers of the cards, for example `0,1`. We did not test this.

All other variables are in the [Immich documentation](https://docs.immich.app/install/environment-variables#machine-learning).

> [!IMPORTANT]
> Did you install the container before 25 December 2026? Unraid does not add new fields to installed containers, and it keeps your old values.
>
> - **ROCm:** Set **MACHINE_LEARNING_WORKER_TIMEOUT** to `900`. For an older card, follow [Add the switch to an existing container](rocm-older-amd-cards.md#add-the-switch-to-an-existing-container).
> - **Other templates:** You do not need to change anything, except if the timeout is lower than `300`.

## Check that Immich uses your graphics card

Do this after [Step 8](setup-immich-server.md), when you have uploaded a photo or used the search:

```bash
docker logs immich-machine-learning 2>&1 | grep -A 3 'Setting execution providers'
```

| Template | The output must contain |
|---|---|
| CUDA (NVIDIA) | `CUDAExecutionProvider` |
| OpenVINO (Intel) | `OpenVINOExecutionProvider` |
| ROCm (AMD) | `MIGraphXExecutionProvider` |
| CPU | only `CPUExecutionProvider` |

`CPUExecutionProvider` is also in the output with a graphics card, because Immich uses the CPU as a fallback. No output means that Immich has not loaded a model yet.

Does ROCm not work? One command finds the most common problems: [ROCm on Older AMD Cards](rocm-older-amd-cards.md#if-it-does-not-work). It also covers newer cards, but we only tested it with an RX 5600 XT.
