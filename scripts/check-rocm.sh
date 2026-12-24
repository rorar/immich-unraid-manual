#!/usr/bin/env bash
# Find out why Immich machine learning does not work on an AMD graphics card (ROCm).
#
# Usage: check-rocm.sh [CONTAINER]      (default: immich-machine-learning)
#
# Run it in the Unraid terminal. The script only reads settings and logs, and
# asks the container for a sign of life. It changes nothing. For each problem, it
# says what to do. Exit code: 0 = no problem found, 1 = problem found.
#
# Guide: https://rorar.github.io/immich-unraid-manual/rocm-older-amd-cards/
set -uo pipefail

name=${1:-immich-machine-learning}
page=https://rorar.github.io/immich-unraid-manual/rocm-older-amd-cards/
problems=0

ok() { echo "OK       $1"; }
info() { echo "INFO     $1"; }
problem() {
  problems=$((problems + 1))
  echo "PROBLEM  $1"
  shift
  printf '         -> %s\n' "$@"
}
finish() {
  echo
  if ((problems)); then
    echo "Problems found: $problems. Start with the first one, then run this command again."
    exit 1
  fi
  echo "${1:-No problem found.}"
  exit 0
}
inspect() { docker inspect -f "$1" "$name" 2>/dev/null; }
# The last value counts if a variable is set twice
variable() { sed -n "s/^$1=//p" <<<"$variables" | tail -1; }
in_log() { grep -qE "$1" <<<"$log"; }

command -v docker >/dev/null || { echo "Docker was not found. Run this command in the Unraid terminal."; exit 2; }

# 1. Container and image
state=$(inspect '{{.State.Status}}')
if [[ -z $state ]]; then
  problem "There is no container with the name $name" \
    "Install it as described in Step 7 of the guide, or add the name of your container to the end of this command."
  finish
fi
image=$(inspect '{{.Config.Image}}')
if [[ $image != *rocm* ]]; then
  problem "$name uses the image $image, which has no ROCm support" \
    "Use the template immich-machine-learning-rocm if you want to use the graphics card."
  finish
fi
ok "The container exists and uses the ROCm image"

# 2. Graphics card
version=0
for file in /sys/class/kfd/kfd/topology/nodes/*/properties; do
  value=$(awk '$1 == "gfx_target_version" { print $2 }' "$file" 2>/dev/null)
  [[ ${value:-0} -gt 0 ]] && { version=$value; break; }
done
if [[ ! -e /dev/kfd || $version == 0 ]]; then
  problem "Unraid does not offer an AMD card for ROCm (/dev/kfd)" \
    "Run 'modprobe amdgpu' in this terminal, then run this command again." \
    "If you gave the card to a virtual machine (VFIO), Docker cannot use it."
  finish
fi
chip=$(printf 'gfx%d%x%x' $((version / 10000)) $((version / 100 % 100)) $((version % 100)))
ok "Graphics card found: $chip"

devices=$(inspect '{{range .HostConfig.Devices}}{{.PathInContainer}} {{end}}')
for device in /dev/kfd /dev/dri; do
  [[ " $devices" == *" $device "* ]] || problem "The container has no access to $device" \
    "Edit $name, add a Device with the value $device, and click Apply."
done

# 3. Settings
variables=$(inspect '{{range .Config.Env}}{{println .}}{{end}}')
for variable in HSA_OVERRIDE_GFX_VERSION HSA_USE_SVM; do
  if [[ $version -lt 100300 && -n $(variable $variable) ]]; then
    problem "The variable $variable is set. It breaks calculations on cards before RDNA 2." \
      "Edit $name, remove $variable, and click Apply."
  fi
done
# From RDNA 2 on, this variable is a valid workaround: the card then uses the files of a similar chip
used_chip=$chip
override=$(variable HSA_OVERRIDE_GFX_VERSION)
if [[ $version -ge 100300 && $override =~ ^([0-9]+)\.([0-9]+)\.([0-9]+)$ ]]; then
  used_chip=$(printf 'gfx%d%x%x' "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}" "${BASH_REMATCH[3]}")
  info "HSA_OVERRIDE_GFX_VERSION is set, so the card uses the files for $used_chip"
  if [[ $(variable ROCM_OLDER_CARD) == true ]]; then
    problem "ROCM_OLDER_CARD and HSA_OVERRIDE_GFX_VERSION are both set, but they do not work together" \
      "Edit $name, set ROCM_OLDER_CARD to false, and click Apply."
  fi
fi
timeout=$(variable MACHINE_LEARNING_WORKER_TIMEOUT)
if [[ ! $timeout =~ ^[0-9]+$ || $timeout -lt 900 ]]; then
  problem "MACHINE_LEARNING_WORKER_TIMEOUT is ${timeout:-not set}. The first run of a model can take longer." \
    "Edit $name, set MACHINE_LEARNING_WORKER_TIMEOUT to 900, and click Apply."
fi

if [[ $state != running ]]; then
  problem "The container is not running (status: $state)" \
    "Start it. If it stops again, read its log: docker logs --tail 50 $name"
  finish
fi

# 4. Only the log since the last start counts
log=$(docker logs --since "$(inspect '{{.State.StartedAt}}')" "$name" 2>&1 | sed 's/\x1b\[[0-9;]*m//g')

if docker exec "$name" test -e "/opt/rocm/lib/rocblas/library/TensileLibrary_lazy_$used_chip.dat" 2>/dev/null; then
  ok "The image supports $used_chip without extra libraries"
elif [[ $version -gt 100300 && $version -lt 100400 && -z $override ]]; then
  problem "The image has no files for $chip (for example RX 6600 or RX 6700)" \
    "Edit $name, add the variable HSA_OVERRIDE_GFX_VERSION with the value 10.3.0, and click Apply." \
    "Keep ROCM_OLDER_CARD at false. Details: https://rorar.github.io/immich-unraid-manual/choose-gpu-platform/"
elif [[ $(variable ROCM_OLDER_CARD) != true ]]; then
  problem "The image does not support $chip, and ROCM_OLDER_CARD is not set to true" \
    "Edit $name, set ROCM_OLDER_CARD to true, and click Apply." \
    "If the field does not exist, follow 'Add the switch to an existing container': $page"
elif in_log '\[rocm-extra\] Using the libraries'; then
  ok "The extra libraries for $chip are in use"
elif in_log '\[rocm-extra\] ERROR: The build failed'; then
  problem "The build of the extra libraries failed" \
    "Check the internet connection and the free space of the server, then restart the container." \
    "Details: docker logs $name 2>&1 | grep -B 20 'build failed'"
elif in_log '\[rocm-extra\] (ERROR: The test failed|An earlier build)'; then
  problem "The build worked, but $chip calculated wrong results or crashed in the test" \
    "Use the CPU template (immich-machine-learning) for this card."
elif in_log '\[rocm-extra\] (Building|Downloading|Testing)'; then
  info "The container is building the extra libraries. This takes about 5 to 10 minutes."
  finish "Wait until the build is complete, then run this command again."
elif in_log '\[rocm-extra\]'; then
  problem "The extra libraries are not in use" "The log says: $(grep -F '[rocm-extra]' <<<"$log" | tail -1)"
elif [[ -n $(variable TAILSCALE_HOSTNAME) && -n $(variable ORG_CMD) ]]; then
  problem "'Use Tailscale' is on, and it prevents the start of the script for older cards" \
    "Edit $name, write '--group-add video -e ORG_CMD=' into Extra Parameters (Advanced View), and click Apply."
elif [[ $(inspect '{{json .Config.Cmd}}')$(variable ORG_POSTARGS) != *rocm-extra* ]]; then
  problem "The start command for older cards is missing" \
    "Copy the line for Post Arguments from 'Add the switch to an existing container': $page"
else
  problem "The script for older cards did not start. The download probably failed." \
    "Check that the server can open https://raw.githubusercontent.com, then restart the container."
fi

# 5. Errors in the log
if in_log 'rocBLAS error|TensileLibrary'; then
  problem "rocBLAS has no files for this card (rocBLAS error)" "Fix the problem above first. If there is none, restart the container."
fi
if in_log 'SIGSEGV|Segmentation fault'; then
  problem "The program crashed (SIGSEGV)" "Fix the problem above first. If there is none, use the CPU template and report it: https://github.com/rorar/immich-unraid-manual/issues"
fi
if in_log 'WORKER TIMEOUT'; then
  problem "Immich stopped a model because it took too long" "Set MACHINE_LEARNING_WORKER_TIMEOUT to 900, then wait. Each model is translated only once."
fi
if in_log 'No space left on device'; then
  problem "The storage is full" "Make space on the appdata pool or increase the Docker image size (Settings > Docker)."
fi

# 6. Connection
if docker exec "$name" python3 -c 'import urllib.request as u; u.urlopen("http://localhost:3003/ping", timeout=10)' >/dev/null 2>&1; then
  ok "The machine learning service answers"
else
  problem "The machine learning service does not answer" "Wait 1 minute and run this command again. If the problem stays, read the log: docker logs --tail 50 $name"
fi
finish
