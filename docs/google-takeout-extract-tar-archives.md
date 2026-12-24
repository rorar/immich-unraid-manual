# Google Takeout Phase 2.5 — Extract tar Archives

> [!IMPORTANT]
> THIS STEP IS ONLY NECESSARY IF YOU CHOSE `tar` AS THE FILE TYPE FOR YOUR GOOGLE TAKEOUT EXPORT. IF YOU'VE CHOSEN `zip`, YOU CAN SKIP THIS STEP AND MOVE FORWARD TO [Google Takeout Phase 3: PhotoMigrator](google-takeout-import-with-photomigrator.md) AS PHOTO MIGRATOR CAN HANDLE ZIP FILES OUT OF THE BOX.

Once your Google Takeout downloads are complete (see [Phase 2](google-takeout-download-with-firefox.md)), you need to extract them.

Quicklink to the Unraid terminal (paste into your browser while logged into Unraid):

```
http://<your-unraid-ip>/Terminal
```

Open the Unraid web interface and open the terminal (click the ![Terminal](assets/images/Unraid%20-%20Top%20Menu%20-%20Button%20Start%20Webterminal.png){: .inline-button } icon in the top right corner of the navigation bar). The extraction can take hours, so the commands below keep it running even if you close the web terminal.

First, download the extraction script:
```bash
wget -O /mnt/user/immich/Takeout/google-takeout/extract-takeout.sh https://raw.githubusercontent.com/rorar/immich-unraid-manual/main/scripts/extract-takeout.sh
```

Then start it with **one** of the following options.

### Option A: without a plugin

This works on every Unraid version. Start the extraction in the background:
```bash
nohup bash /mnt/user/immich/Takeout/google-takeout/extract-takeout.sh /mnt/user/immich/Takeout/google-takeout > /mnt/user/immich/Takeout/extract.log 2>&1 &
```

Watch the progress. Press `Ctrl+C` to stop watching, the extraction keeps running:
```bash
tail -f /mnt/user/immich/Takeout/extract.log
```

### Option B: with tmux

Unraid does not include `tmux`. On Unraid 7.3.4 or later, install the plugin **Tmux Terminal Manager (TTM) v2** from the ![Apps](assets/images/Unraid%20-%20Tab%20Apps.png){: .inline-button } tab first. Then run the script inside a tmux session:
```bash
tmux new-session -s takeout 'bash /mnt/user/immich/Takeout/google-takeout/extract-takeout.sh /mnt/user/immich/Takeout/google-takeout'
```

### Check the result

The script extracts each archive sequentially, then checks that the archive is intact and that every file exists on disk. You will see `OK` or `WARNING` per archive, and any missing files are listed individually. If an archive is reported as damaged or incomplete, download it again and rerun the script.

**tmux tips (option B):**

- If you close the terminal, the extraction keeps running in the background
- To reattach: `tmux attach -t takeout`
- To check if it's still running: `tmux ls`

> [!NOTE]
> - Extraction can take a while for large libraries. Be patient.
> - After successful extraction and migration to Immich, you can delete the `.tgz` files to free up space. Only do this if the script reported `OK` for every archive.
> - Keep the `.tgz` files and your Google Photos library until you've verified everything imported correctly into Immich.
