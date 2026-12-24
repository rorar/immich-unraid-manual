# Cleanup After Migration

## Cleanup Files

After you have verified that all photos and albums are in Immich, you can delete the temporary files in `/mnt/user/immich/Takeout/`. This folder holds the downloaded archives, the extracted files and the output of PhotoMigrator.

## Cleanup Firefox Container

The Firefox container was only needed for downloading the Google Takeout export. You can safely remove it:

1. Go to the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab
2. Click on the Firefox container and select ![Remove](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Remove.png){: .inline-button }
3. Delete the Firefox appdata at `/mnt/user/appdata/firefox-takeout-export/` (check the path in the container settings before you remove the container) to free up space and remove any saved browser data (cookies, sessions, cached login credentials)

## Cleanup API Keys

Remove your Immich API key that you created for PhotoMigrator / Immich Power Tools in the Immich web UI to ensure that there are no security risks from having an unused API key lying around.

```
http://<your-unraid-ip>:2283/user-settings?isOpen=api-keys
```

## Cleanup Google Photos

If you have verified that all your photos have been successfully migrated to Immich and you no longer need your Google Photos library, you can choose to delete your Google Photos library to free up space. Set up a [backup of your Immich photos](https://docs.immich.app/administration/backup-and-restore) first.

> [!CAUTION]
> Make sure to double-check that everything is working correctly in Immich and that you have backups of your photos before deleting your Google Photos library. This action is irreversible and can't be undone.
