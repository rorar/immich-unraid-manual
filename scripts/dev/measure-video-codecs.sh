#!/usr/bin/env bash
# Measure which video codecs your GPU can encode, with the ffmpeg of Immich.
#
# Usage: measure-video-codecs.sh [vaapi|qsv|nvenc]   (default: vaapi)
#
# The script creates its own 20-second test video. It does not use your photos,
# and it does not need a running Immich. It shows the time and the file size for
# each codec, and compares them with the slow VP9 encoder on the CPU.
#
# Variables, with their defaults:
#   IMAGE     ghcr.io/immich-app/immich-server:release
#   DEVICE    /dev/dri/renderD128   (vaapi and qsv)
#   CPU_TEST  1                     (0 skips the CPU test, which takes minutes)
set -euo pipefail

api=${1:-vaapi}
image=${IMAGE:-ghcr.io/immich-app/immich-server:release}
device=${DEVICE:-/dev/dri/renderD128}
folder=$(mktemp -d)
trap 'docker run --rm -v "$folder:/work" --entrypoint sh "$image" -c "rm -f /work/*"; rmdir "$folder"' EXIT

case $api in
  vaapi) gpu=(--device /dev/dri) init=(-init_hw_device "vaapi=gpu:$device" -filter_hw_device gpu) filter=format=nv12,hwupload quality=-qp ;;
  qsv) gpu=(--device /dev/dri) init=(-init_hw_device "qsv=gpu,child_device=$device" -filter_hw_device gpu) filter=format=nv12,hwupload=extra_hw_frames=64 quality=-global_quality ;;
  nvenc) gpu=(--runtime=nvidia --gpus=all) init=() filter=format=yuv420p quality=-cq ;;
  *) grep -m1 '^# Usage' "$0" | cut -c3-; exit 2 ;;
esac

ffmpeg() { docker run --rm "${gpu[@]}" -v "$folder:/work" --entrypoint ffmpeg "$image" -hide_banner -loglevel error -nostdin -y "$@"; }

measure() { # measure NAME ARGUMENTS...
  local name=$1 start end message
  shift
  start=$(date +%s%N)
  if message=$(ffmpeg "$@" /work/out.mp4 2>&1); then
    end=$(date +%s%N)
    awk -v n="$name" -v t=$((end - start)) -v s="$(stat -c %s "$folder/out.mp4")" \
      'BEGIN { printf "%-22s %7.1f s %7.1f MB\n", n, t / 1e9, s / 1e6 }'
  else
    printf '%-22s not supported: %s\n' "$name" "$(head -1 <<<"$message" | sed 's/^\[[^]]*\] //' | cut -c1-90)"
  fi
}

ffmpeg -f lavfi -i "testsrc2=size=1920x1080:rate=30:duration=20,noise=alls=12:allf=t" \
  -c:v libx264 -preset veryfast -b:v 16M -pix_fmt yuv420p /work/source.mp4

echo "20 seconds of 1080p video, times include about 1 second for the container start"
for test in h264:23 hevc:28 vp9:31 av1:35; do
  codec=${test%:*}
  measure "$codec on the GPU" "${init[@]}" -i /work/source.mp4 -vf "$filter" -c:v "${codec}_$api" "$quality" "${test#*:}"
done
if [[ ${CPU_TEST:-1} == 1 ]]; then
  measure "vp9 on the CPU" -i /work/source.mp4 -c:v libvpx-vp9 -cpu-used 0 -crf 31 -b:v 0 -row-mt 1
fi
