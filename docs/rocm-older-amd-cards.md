# ROCm on Older AMD Cards

This page is for AMD cards from before RDNA 2, for example the RX 5600 XT, that you want to use for face recognition and image search. For RX 6800, RX 7000 and RX 9000 cards, the normal ROCm template is enough.

The ROCm image of Immich v4.0.1 contains two libraries that only support newer cards. On older cards, you see one of these errors in the log of `immich-machine-learning`:

- `rocBLAS error: Cannot read ... TensileLibrary.dat ... for GPU arch : gfx1010`
- `Worker was sent SIGSEGV!`

The template `immich-machine-learning-rocm` has a switch for older cards. If the switch is on, the container builds both libraries for your card at the first start, from the source code of AMD.

> [!NOTE]
> We tested this with an RX 5600 XT (`gfx1010`), Immich v4.0.1 and Unraid 7.3.2. Other cards are untested. The container compares a calculation of the card with the CPU before it uses the libraries.

## What you get

Times per photo on an RX 5600 XT, compared with the CPU of the same server (Ryzen 5 5600X):

| Task | Graphics card | CPU |
|---|---|---|
| Image search, new photo | 19 ms | 95 ms |
| Faces, photo with one face | 37 ms | 690 ms |
| Text in photos | 45 ms | 353 ms |
| Search text | 6 ms | 27 ms |

The results of the card and the CPU were the same in our test, except for tiny rounding differences.

## Turn on the switch

You need about 25 GB of free space for the ROCm image.

1. Install the template `immich-machine-learning-rocm` as described in [Step 7](setup-machine-learning.md). Did you install it before 25 December 2026? Then follow [Add the switch to an existing container](#add-the-switch-to-an-existing-container) instead.
2. Set **ROCM_OLDER_CARD** to `true`
3. Click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }
4. Open the log of the container and wait 5 to 10 minutes. During this time, Unraid shows the container as "unhealthy".
5. Check that the log shows these lines:

    ```
    [rocm-extra] OK: The results of the graphics card and the CPU match
    [rocm-extra] Using the libraries for gfx1010 in /cache/rocm-extra/...
    ```

The libraries are stored in the model cache, so later starts are fast.

## Add the switch to an existing container

Unraid does not add new fields to installed containers, so add them once by hand:

1. Click the icon of `immich-machine-learning`, select ![Edit](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Edit.png){: .inline-button } and turn on ![Advanced View](assets/images/Unraid%20-%20Template%20general%20-%20Switch%20Advanced%20View.png){: .inline-button } at the top right
2. Paste this line into **Post Arguments**:

    ```
    bash -c 'S=/cache/rocm-extra/start.sh && test "$ROCM_OLDER_CARD" = true && (test -s $S || curl -fsSL --remove-on-error --create-dirs -o $S https://raw.githubusercontent.com/rorar/unraid-templates/main/scripts/start-rocm-older-amd.sh) && exec bash $S || exec python -m immich_ml'
    ```

3. Write `--group-add video -e ORG_CMD=` into **Extra Parameters**. The second part makes the switch work with **Use Tailscale** too.
4. Click ![Add another Path, Port, Variable, Label or Device](assets/images/Unraid%20-%20Template%20general%20-%20Add%20another%20Path%20Port%20Variable%20Label%20or%20Device.png){: .inline-button } and add a **Variable** with the name and key `ROCM_OLDER_CARD` and the value `true`
5. Set **MACHINE_LEARNING_WORKER_TIMEOUT** to `900` (under ![Show more settings](assets/images/Unraid%20-%20Template%20general%20-%20Show%20more%20settings.png){: .inline-button }). If the field does not exist, add it as a variable too.
6. Remove the variables `HSA_OVERRIDE_GFX_VERSION` and `HSA_USE_SVM`, if you added them earlier. On the RX 5600 XT, the often recommended value `10.3.0` made even simple calculations fail.
7. Click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button } and continue with step 4 of the previous section

## The first photos take longer

Immich translates each model once for your card. This took 1 to 3 minutes per model in our test, and text recognition does it again for each image format. Immich stores the result in the model cache, so it only happens once. During this time, the search can show an error.

## After an Immich update

You do not need to do anything. If the new image has a different ROCm version, the container builds the libraries again at the next start. This takes 5 to 10 minutes again.

## If it does not work

Open the Unraid ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } terminal (`http://<your-unraid-ip>/Terminal`) and run this command. It finds the most common problems and says what to do. It only reads settings and logs, and changes nothing.

```bash
wget -nv -O /tmp/check-rocm.sh https://raw.githubusercontent.com/rorar/immich-unraid-manual/main/scripts/check-rocm.sh && bash /tmp/check-rocm.sh
```

Example of the output:

```
OK       The container exists and uses the ROCm image
OK       Graphics card found: gfx1010
PROBLEM  The image does not support gfx1010, and ROCM_OLDER_CARD is not set to true
         -> Edit immich-machine-learning, set ROCM_OLDER_CARD to true, and click Apply.
```

Does your container have a different name? Then add it to the end of the command: `bash /tmp/check-rocm.sh <container-name>`

### Log lines

You can also read the log of the container yourself. Immich machine learning starts in every case, but without the libraries it fails on an older card. The log lines with `[rocm-extra]` show the reason:

| Log line | What to do |
|---|---|
| `ERROR: The build failed` | Check the internet connection of the server, then restart the container |
| `ERROR: The test failed` | Your card does not work with ROCm. Use the CPU template. |
| `No AMD card found` | Check that `/dev/kfd` exists on the server and that the container has this device |
| No line with `[rocm-extra]` | Check that **ROCM_OLDER_CARD** is `true`. If you use Tailscale for this container, also check that **Extra Parameters** contains `-e ORG_CMD=`. |
