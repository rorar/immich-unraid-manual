# Step 7: Machine Learning Setup

The ML service handles face recognition, CLIP-based image search, and OCR. Models are downloaded on first use and cached (several GB).

Quicklink to add a new Docker container (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Docker/AddContainer
```

1. Go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab → ![Add Container](assets/images/Unraid%20-%20Docker%20Tab%20-%20Button%20Add%20Container.png){: .inline-button }
2. Select the `immich-machine-learning` template matching your GPU (see [Step 3](choose-gpu-platform.md))
3. Configure:
    - **Name:** `immich-machine-learning` (the template pre-fills a name with a suffix such as `-cpu` or `-cuda`. Remove the suffix, because the Immich server looks up the ML service by this name.)
    - **Network:** `immich_internal`
    - **Path: Model Cache:** `/mnt/user/appdata/immich/model-cache/` (default is fine as long as it points to a path with an SSD/NVMe for better performance)
4. Hit ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } to start the container.

> [!NOTE]
> - Older AMD cards (Polaris, Vega, RX 5000) need the CPU template or [extra libraries for ROCm](rocm-older-amd-cards.md).
> - The models (more than 2 GB) are downloaded when you upload the first photo. Face recognition and search start after that.
> - You don't need to set a port. See [FAQ](faq.md#q-do-i-need-to-set-ports-while-using-immich_internal).
