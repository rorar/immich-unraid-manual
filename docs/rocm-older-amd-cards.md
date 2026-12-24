# ROCm on Older AMD Cards

This page is for AMD cards from before RDNA 2, for example the RX 5600 XT, that you want to use for face recognition and image search. For RX 6800, RX 7000 and RX 9000 cards, the normal ROCm template is enough.

The ROCm image of Immich v4.0.1 contains two libraries that only support newer cards. On older cards, you see one of these errors in the log of `immich-machine-learning`:

- `rocBLAS error: Cannot read ... TensileLibrary.dat ... for GPU arch : gfx1010`
- `Worker was sent SIGSEGV!`

A script builds both libraries for your card, from the source code of AMD. It does not change the image.

> [!NOTE]
> We tested this with an RX 5600 XT (`gfx1010`), Immich v4.0.1 and Unraid 7.3.2. Other cards are untested, but the script checks its own result. If the check fails, use the CPU template.

## What you get

Times per photo on an RX 5600 XT, compared with the CPU of the same server (Ryzen 5 5600X):

| Task | Graphics card | CPU |
|---|---|---|
| Image search, new photo | 19 ms | 95 ms |
| Faces, photo with one face | 37 ms | 690 ms |
| Text in photos | 45 ms | 353 ms |
| Search text | 6 ms | 27 ms |

The results of the card and the CPU were the same in our test, except for tiny rounding differences.

## Build the libraries

You need about 25 GB of free space for the ROCm image, and about 5 to 10 minutes.

1. Open the Unraid terminal: `http://<your-unraid-ip>/Terminal`
2. Download the script:

    ```bash
    wget -O /tmp/build-rocm-support.sh https://raw.githubusercontent.com/rorar/immich-unraid-manual/main/scripts/build-rocm-support.sh
    ```

3. Start it. It finds your card by itself:

    ```bash
    bash /tmp/build-rocm-support.sh /mnt/user/appdata/immich/rocm-extra
    ```

4. Continue only if the last lines contain `OK: ... works with this image and this graphics card`

## Change the container

1. Edit `immich-machine-learning`, or install the template `immich-machine-learning-rocm` as described in [Step 7](setup-machine-learning.md)
2. Click ![Add another Path, Port, Variable, Label or Device](assets/images/Unraid%20-%20Template%20general%20-%20Add%20another%20Path%20Port%20Variable%20Label%20or%20Device.png){: .inline-button } three times and add these entries:

    | Config Type | Name | Container Path or Key | Host Path or Value |
    |---|---|---|---|
    | Path (Access Mode: Read Only) | `ROCm Extra` | `/rocm-extra` | `/mnt/user/appdata/immich/rocm-extra` |
    | Variable | `ROCBLAS_TENSILE_LIBPATH` | `ROCBLAS_TENSILE_LIBPATH` | `/rocm-extra/rocblas` |
    | Variable | `LD_LIBRARY_PATH` | `LD_LIBRARY_PATH` | `/rocm-extra` |

3. Set **MACHINE_LEARNING_WORKER_TIMEOUT** to `900` (under **Show more settings**)
4. Remove the variables `HSA_OVERRIDE_GFX_VERSION` and `HSA_USE_SVM`, if you added them earlier. On the RX 5600 XT, the often recommended value `10.3.0` made even simple calculations fail.
5. Click **Apply**

## The first photos take longer

Immich translates each model once for your card. This took 1 to 3 minutes per model in our test, and text recognition does it again for each image format. Immich stores the result in the model cache, so it only happens once. During this time, the search can show an error.

## After an Immich update

Check that the libraries still fit to the new image:

```bash
bash /tmp/build-rocm-support.sh --test /mnt/user/appdata/immich/rocm-extra
```

If the test says that the ROCm version changed, build the libraries again in a new folder and change the host path in the container. Unraid deletes `/tmp` during a reboot, so download the script again if it is missing.
