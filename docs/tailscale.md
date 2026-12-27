# Remote Access with Tailscale

[Tailscale](https://tailscale.com) connects your devices in a private network, the "tailnet". You can then open Immich from anywhere without an open port on your router. Each phone or computer needs the Tailscale app and a login.

You need about 15 minutes, a Tailscale account and Unraid 7.0 or later.

## Choose the way

| | Tailscale plugin on Unraid | Tailscale in the Immich container (this page) |
|---|---|---|
| **Address** | `http://<tailscale-name-of-your-server>:2283` | `https://immich.<your-tailnet>.ts.net` |
| **Setup** | Nothing to change in Immich | One form and one login |
| **HTTPS** | No, but Tailscale encrypts the connection | Yes, with a valid certificate |
| **Other people** | Need access to your server | Can get access to Immich only |
| **If Tailscale has a problem** | Immich starts as usual | Immich can start late. The setting `--timeout` below limits the delay. |

Do you use the plugin already, and are you the only user? Then open the address from the left column and stop here.

## 1. Prepare your Tailscale account

Tailscale needs two functions to create the HTTPS address:

1. Open the [DNS page](https://console.tailscale.com/admin/dns) of the Tailscale admin console
2. Turn on **MagicDNS**, if it is off
3. Under **HTTPS Certificates**, click **Enable HTTPS**

> [!IMPORTANT]
> The name of a device with a certificate appears in a public list, together with the name of your tailnet. Do not use a name that contains private information, such as your family name.

## 2. Turn on Tailscale for `immich-server`

You can do this during [Step 8](setup-immich-server.md) or later.

1. Open the ![Docker](assets/images/Unraid%20-%20Tab%20Docker.png){: .inline-button } tab, click the icon of `immich-server` and select ![Edit](assets/images/Unraid%20-%20Docker%20Tab%20-%20Dropdown-Menu%20Dropdown-Context%20-%20Button%20Edit.png){: .inline-button }
2. Turn on **Use Tailscale**, then turn on **Tailscale Show Advanced Settings**
3. Set these fields and leave the others as they are:

    | Field | Value | Why |
    |---|---|---|
    | **Tailscale Hostname** | `immich` | The first part of your address |
    | **Tailscale Userspace Networking** | `Enabled` | Immich cannot open connections to your other Tailscale devices, and it always finds its database. Unraid selects `Disabled`. |
    | **Enable Tailscale SSH** | `No` | Immich does not need it |
    | **Tailscale Serve** | `Serve` | Creates the HTTPS address inside your tailnet. Do not select `Funnel`, because it opens Immich to the whole internet. |
    | **Tailscale Serve Port** | `2283` | The port of Immich in the container |
    | **Tailscale Extra Parameters** | `--timeout=120s` | Immich waits for the Tailscale connection for 2 minutes at most, then it starts without it |
    | **Tailscale State Directory** | `/cache/.tailscale_state` | Keeps the login after an update. Newer templates fill this in. |

    ![Tailscale fields of the Immich server template](assets/images/Unraid%20-%20Template%20Immich%20Server%20-%20Tailscale.png)

    ![Advanced Tailscale fields with the timeout and the state directory](assets/images/Unraid%20-%20Template%20Immich%20Server%20-%20Tailscale%20Advanced.png)

4. Check that the form contains the path **SSD: Server Cache** with the container path `/cache`. If it is missing, [add it](upgrade-to-immich-v4.md#server-cache) first. Without this path, each update needs a new login.
5. Click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }

> [!NOTE]
> **Did you use Tailscale for this container before, without the State Directory?** Delete the old `immich` device on the [Machines page](https://console.tailscale.com/admin/machines) before you click Apply. Otherwise the new device gets the name `immich-1`.

## 3. Log in

Immich first installs Tailscale and then waits for your login. If you do not log in within 2 minutes, Immich starts without Tailscale.

1. Click the icon of `immich-server` and select **Logs**
2. Open the link that starts with `https://login.tailscale.com/`, and log in. If the log shows no link, the login is already saved, and you can continue with the next part.
3. If you needed more than 2 minutes, restart `immich-server` once. The HTTPS address works only after this restart.

## 4. Turn off the key expiry

A login is valid for 180 days. After that, your address stops working. Turn this off for the container:

1. Open the [Machines page](https://console.tailscale.com/admin/machines)
2. Open the menu next to `immich` and select **Disable key expiry**

The device then stays connected until you remove it. Protect your Tailscale account with two-factor authentication at your login provider.

## 5. Open Immich

1. Install the [Tailscale app](https://tailscale.com/download) on your phone or computer and log in
2. Open `https://immich.<your-tailnet>.ts.net`. You find the name of your tailnet on the [DNS page](https://console.tailscale.com/admin/dns). The first call can take a few seconds.
3. In the Immich app, enter this address as **Server Endpoint URL**

At home, `http://<your-unraid-ip>:2283` still works, also without Tailscale.

### Use the home address in your Wi-Fi

The Immich app can switch between both addresses. Open the app settings, then **Networking**, and turn on **Automatic URL switching**:

- **Local network:** your Wi-Fi and `http://<your-unraid-ip>:2283`
- **External network:** `https://immich.<your-tailnet>.ts.net`

### Shared links

Immich writes its own address into shared links. To use the new one, open **Administration** → **Settings** → **Server Settings** and set **External domain** to `https://immich.<your-tailnet>.ts.net`. Only people with access to this device in your tailnet can open these links.

## Security

- **Who can open Immich:** With the default rules of Tailscale, every device in your tailnet can open the login page. Use a strong password for each Immich account.
- **Family and friends:** Tailscale can [share a single device](https://tailscale.com/docs/features/sharing) with a different account. The other person then sees only `immich`, and not your server.
- **Router:** Do not forward port 2283. Tailscale does not need an open port.
- **Backups:** The folder `/mnt/user/appdata/immich/server-cache/.tailscale_state` contains the key of this device. Keep backups of it private. If somebody else got the key, remove the device on the Machines page and log in again.
- **Lost phone:** Remove the phone on the Machines page. It then has no access to your tailnet.

## If something does not work

Open the log of `immich-server` and look for the message.

| Message or problem | Cause | Solution |
|---|---|---|
| `Enable MagicDNS and HTTPS` | One of the two functions is off | Do [part 1](#1-prepare-your-tailscale-account), then restart `immich-server` |
| `Connecting to Tailscale not successful!` | You are not logged in, the key expired, or the internet connection is down | Open the login link in the log, then restart `immich-server` |
| `Installing packages!` with `ERROR` | No internet connection during an update. Unraid installs Tailscale again in each new container. | Immich works at home. Restart `immich-server` when the connection is back. |
| `getaddrinfo ENOTFOUND immich-vectorchord-db` | **Userspace Networking** is `Disabled`, and your tailnet uses its own DNS servers for all devices | Set **Tailscale Userspace Networking** to `Enabled` |
| The address changed to `immich-1` | The login was not saved | Check the **State Directory**, delete both devices on the Machines page and log in again |

To go back, turn off **Use Tailscale** and click ![Apply](assets/images/Unraid%20-%20Template%20general%20-%20Button%20Apply.png){: .inline-button }. Your photos and settings stay as they are.

## What was tested

Tested with Unraid 7.3.2 and Immich v4.0.1:

- HTTPS address and login in a real tailnet
- With the start script of Unraid and a local login server: updates of the container, expired key, no connection to the login server, no internet connection during an update, both modes of **Userspace Networking**

Not tested:

- a shared device, and the switch between both addresses in the Immich app
- a real tailnet that uses its own DNS servers for all devices. This error was reproduced with the local login server only.

The steps in the Tailscale admin console and the notes about sharing come from the Tailscale documentation.
