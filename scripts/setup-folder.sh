#!/bin/bash
# Create the Immich folder in FolderView3, set the start order and turn on autostart.
# Safe to run again: an existing folder keeps its name, icon and settings.
# If something is not clear, the script stops and leaves everything as it was.
set -euo pipefail

CONTAINERS=(immich-vectorchord-db immich-valkey immich-machine-learning immich-server)
OPTIONAL=(immich-power-tools)
PLUGIN=/usr/local/emhttp/plugins/folder.view3
PLUGIN_URL=https://raw.githubusercontent.com/chodeus/folder.view3/main/folder.view3.plg
ICON=https://raw.githubusercontent.com/rorar/unraid-templates/main/templates/docker_icons/immich-logo.png
AUTOSTART=/var/lib/docker/unraid-autostart
FILES=(/boot/config/plugins/folder.view3/docker.json /boot/config/plugins/dockerMan/userprefs.cfg "$AUTOSTART")
BACKUP=/boot/config/plugins/folder.view3/backup-immich-folder

fail() { echo "ERROR: $*" >&2; exit 1; }
exists() { docker container inspect "$1" >/dev/null 2>&1; }

docker info >/dev/null 2>&1 || fail "Docker is not running. Turn it on under Settings > Docker."
missing=()
for name in "${CONTAINERS[@]}"; do exists "$name" || missing+=("$name"); done
if ((${#missing[@]} > 0)); then
    all=$(docker ps -a --format '{{.Names}}')
    for name in "${missing[@]}"; do
        # The templates pre-fill names such as immich-server-cpu, and the reader has to remove the last part
        similar=$(grep "^$name-" <<<"$all" | paste -sd' ' | sed 's/ /, /g') || true
        if [[ -n $similar ]]; then
            echo "- $name: not found, but there is $similar. Edit this container and change its Name to $name." >&2
        else
            echo "- $name: not found. Install it first." >&2
        fi
    done
    fail "Some containers are missing or have a different name. Nothing was changed. Fix this, then run this command again."
fi
for name in "${OPTIONAL[@]}"; do if exists "$name"; then CONTAINERS+=("$name"); fi; done

# Two folder plugins would change the same Docker page, so stop if there is a different one
declare -A OTHERS=(
    [folder.view]="FolderView" [folder.view2]="FolderView2" [folderview.plus]="FolderView Plus" [folderview.pro]="FolderView Pro"
    [docker.folder]="Docker Folder" [simple.docker.folders]="Simple Docker Folders" [simple.folders]="Simple Folders"
    [unraid-docker-folders-modern]="Docker Folders"
)
for other in "${!OTHERS[@]}"; do
    if [[ -d ${PLUGIN%/*}/$other ]]; then
        name=${OTHERS[$other]}
        echo "This command needs FolderView3, but the folder plugin $name is installed. You have two options:" >&2
        echo "- Keep $name and create the Immich folder there by hand." >&2
        echo "- Remove $name, then run this command again. Your folders in $name are not taken over." >&2
        case $other in folder.view | folder.view2 | folderview.plus)
            echo "  FolderView3 can import them if you export them first: https://github.com/chodeus/folder.view3#migrating-from-folderview--folderview2" >&2 ;;
        esac
        fail "A different folder plugin is installed. Nothing was changed."
    fi
done

if [[ ! -d $PLUGIN ]]; then
    echo "Installing the plugin FolderView3 ..."
    plugin install "$PLUGIN_URL" </dev/null || fail "FolderView3 could not be installed. Install it from the Apps tab, then run this command again."
fi

# Web address of Immich: the address of this server and the port that Docker publishes
port=$(docker port immich-server 2283/tcp 2>/dev/null | head -1 | sed 's/.*://') || true
ip=$(sed -n 's/^NGINX_LANIP="\(.*\)"/\1/p' /var/local/emhttp/nginx.ini 2>/dev/null) || true
url=""
if [[ -n $port && -n $ip ]]; then url="http://$ip:$port"; fi

old=$(mktemp -d)
trap 'rm -rf "$old"' EXIT
for file in "${FILES[@]}"; do if [[ -f $file ]]; then cp "$file" "$old/"; fi; done
changed() { [[ -f $1 ]] && ! cmp -s "$1" "$old/$(basename "$1")"; }

result=$(ICON=$ICON URL=$url AUTOSTART=$AUTOSTART ALL=$(docker ps -a --format '{{.Names}}') \
    php -d display_errors=stderr -- "${CONTAINERS[@]}" <<'PHP' || true
<?php
// The functions of the plugin do the work, so its file locks and its checks apply here too
$_SERVER['DOCUMENT_ROOT'] = '/usr/local/emhttp';
require '/usr/local/emhttp/plugins/folder.view3/server/lib.php';
foreach (['readFolder', 'updateFolder', 'syncContainerOrder', 'fv3_autostart_file', 'fv3_read_autostart_lines', 'readAutostartConfig',
    'fv3_read_container_labels', 'fv3_docker_prefs', 'fv3_compute_folder_membership'] as $function) {
    if (!function_exists($function)) { exit("This version of FolderView3 is not supported, because $function is missing"); }
}
$immich = array_slice($argv, 1);
$nameOf = fn($line) => explode(' ', $line, 2)[0];

// Checks. Nothing is written before all of them pass.
$mode = readAutostartConfig()['mode'];
if ($mode !== 'folder') {
    exit("The start order mode of FolderView3 is '$mode', so the folder does not set the start order. Select 'Folder-based' under Settings > FolderView3 > Autostart, then run this command again");
}
$file = getenv('AUTOSTART');
if (fv3_autostart_file() !== $file) { exit('Your server stores the autostart list in a different file. Follow the option By hand in the guide'); }
$docker = new DockerClient();
$containers = $docker->getDockerContainers();
$names = array_column(is_array($containers) ? $containers : [], 'Name');
// The plugin removes autostart entries of containers that it does not see, so it must see all of them
$unseen = array_diff(preg_split('/\s+/', getenv('ALL'), -1, PREG_SPLIT_NO_EMPTY), $names);
if ($unseen) { exit('Unraid cannot read these containers at the moment: ' . implode(', ', $unseen) . '. Try again later'); }
$folders = json_decode(readFolder('docker'), true);
if (!is_array($folders)) { exit('The folder settings cannot be read'); }
$labels = fv3_read_container_labels($docker, $names, $facts);
$prefs = fv3_docker_prefs();
$before = is_file($file) ? fv3_read_autostart_lines($file) : [];
if ($labels === null || $prefs === null || $before === null) { exit('The Docker settings of Unraid cannot be read'); }

// Find the folder that holds the Immich containers now
$owners = [];
foreach (fv3_compute_folder_membership($folders, $names, $labels, $prefs, $facts)['containers'] as $key => $members) {
    if (array_intersect($immich, $members)) { $owners[(string)preg_replace('/^folder-/', '', $key)] = $members; }
}
// An optional container can stay in a different folder
if (count($owners) > 1) {
    $needed = array_slice($immich, 0, 4);
    $owners = array_filter($owners, fn($members) => array_intersect($needed, $members));
    $elsewhere = array_diff($immich, $needed, array_merge(...array_values($owners)));
    $immich = array_values(array_diff($immich, $elsewhere));
}
if (count($owners) > 1) {
    exit('Your Immich containers are in different folders: ' . implode(', ', array_map(fn($key) => $folders[$key]['name'], array_keys($owners))) . '. Put them into one folder, then run this command again');
}
$id = $owners ? (string)array_key_first($owners) : null;
if ($id === null) {
    foreach ($folders as $key => $folder) { if ($folder['name'] === 'Immich') { $id = (string)$key; } }
}
$folder = $id === null ? [
    'name' => 'Immich', 'icon' => getenv('ICON'), 'regex' => '', 'containers' => [], 'hidden_preview' => [], 'actions' => [],
    'settings' => ['folder_webui' => getenv('URL') !== '', 'folder_webui_url' => getenv('URL'), 'preview' => 1, 'preview_overflow' => 0,
        'preview_status' => 'none', 'context' => 1, 'context_trigger' => 0, 'context_graph' => 1, 'context_graph_time' => 60],
] : $folders[$id];

// Put Immich in the right order at the place of its first container. Everything else in the folder keeps its order.
$sorted = [];
foreach ([...$folder['containers'], ...$immich] as $name) {
    array_push($sorted, ...(in_array($name, $immich, true) ? $immich : [$name]));
}
$folder['containers'] = array_values(array_unique($sorted));
foreach ($containers as $container) {
    if (in_array($container['Name'], $immich, true)) { $folder['containerImages'][$container['Name']] ??= $container['Image']; }
}
if ($id === null || $folder != $folders[$id]) {
    updateFolder('docker', json_encode(['settings' => (object)$folder['settings']] + $folder), $id);
}

// Autostart: add what is missing. The server stops for good if the database is not ready, so the database gets a head start.
$lines = [...$before, ...array_diff($immich, array_map($nameOf, $before))];
$lines = array_map(fn($line) => $line === $immich[0] ? "$line 10" : $line, $lines);
if ($lines !== $before && file_put_contents($file, implode("\n", $lines) . "\n", LOCK_EX) === false) { exit('The autostart list cannot be written'); }
$failed = syncContainerOrder('docker');
if ($failed !== null) { exit("The start order was not saved: $failed"); }

// Read the result again, because only the file counts
$after = fv3_read_autostart_lines($file) ?? [];
$others = fn($list) => array_values(array_filter($list, fn($line) => in_array($nameOf($line), $names, true) && !in_array($nameOf($line), $immich, true)));
if (array_diff($others($before), $after)) { exit('The autostart list lost entries of other containers'); }
if (array_values(array_intersect(array_map($nameOf, $after), $immich)) !== $immich) { exit('The start order is still wrong'); }
if ($others($before) !== $others($after)) { echo "NOTE: FolderView3 also sorted the autostart of your other containers in the order of the Docker page.\n"; }
echo $id === null ? 'DONE: The folder Immich was created.' : "DONE: The folder {$folder['name']} is up to date.";
PHP
)

if [[ $result != *DONE:* ]]; then
    for file in "${FILES[@]}"; do if [[ -f $old/$(basename "$file") ]] && changed "$file"; then cp "$old/$(basename "$file")" "$file"; fi; done
    fail "${result:-FolderView3 did not answer}. Your settings are as they were before."
fi
echo "$result"
for file in "${FILES[@]}"; do
    if changed "$file"; then
        target=${target:-$BACKUP/$(date +%Y%m%d-%H%M%S)}
        mkdir -p "$target"
        if [[ -f $old/$(basename "$file") ]]; then cp "$old/$(basename "$file")" "$target/"; fi
    fi
done
if [[ -n ${target:-} ]]; then echo "Copy of the old settings: $target"; else echo "Nothing had to be changed."; fi
echo "Start order after a reboot:"
grep '^immich-' "$AUTOSTART" | sed 's/^/  /'
