#!/usr/bin/env bash
# Add support for older AMD graphics cards to Immich machine learning (ROCm).
#
# Usage: build-rocm-support.sh FOLDER [CHIP]
#        build-rocm-support.sh --test FOLDER
#   FOLDER  new folder for the result, for example /mnt/user/appdata/immich/rocm-extra
#   CHIP    chip name, for example gfx1010 (default: the first AMD card in this server)
#
# Two libraries in the ROCm image of Immich only work with newer cards: rocBLAS
# and the device library of MIGraphX. Without them, Immich fails with "rocBLAS
# error" or the worker crashes with SIGSEGV. This script builds both for your
# card, from the source code of AMD and in the version that the image uses. It
# does not change the image or a container.
#
# Run it with --test after an Immich update. If the ROCm version in the image
# changed, build again in a new folder.
#
# Tested with gfx1010 (RX 5600 XT) and Immich v4.0.1. Other chips are untested.
#
# Variables, with their defaults:
#   IMAGE  ghcr.io/immich-app/immich-machine-learning:release-rocm
#   JOBS   number of CPU cores for the build (default: all)
set -euo pipefail

image=${IMAGE:-ghcr.io/immich-app/immich-machine-learning:release-rocm}
jobs=${JOBS:-$(nproc)}

fail() { echo "ERROR: $*" >&2; exit 1; }
in_image() { docker run --rm --entrypoint bash "${@:2}" "$image" -c "$1"; }

rocm_version() { in_image 'cut -d- -f1 /opt/rocm/.info/version'; }

detect_chip() {
  local file version
  for file in /sys/class/kfd/kfd/topology/nodes/*/properties; do
    version=$(awk '$1 == "gfx_target_version" { print $2 }' "$file" 2>/dev/null)
    # 100100 means 10.1.0. The last two parts are hexadecimal digits in the name.
    if [[ ${version:-0} -gt 0 ]]; then
      printf 'gfx%d%x%x\n' $((version / 10000)) $((version / 100 % 100)) $((version % 100))
      return
    fi
  done
  return 1
}

run_test() {
  local folder=$1 built now
  built=$(cat "$folder/rocm-version.txt" 2>/dev/null) || fail "$folder was not created by this script"
  now=$(rocm_version)
  [[ $built == "$now" ]] || fail "$folder is for ROCm $built, but the image uses $now. Build again in a new folder."
  echo "Testing the graphics card. This takes about 1 minute."
  docker run --rm -i --group-add video --device /dev/kfd --device /dev/dri -v "$folder:/rocm-extra:ro" \
    -e ROCBLAS_TENSILE_LIBPATH=/rocm-extra/rocblas -e LD_LIBRARY_PATH=/rocm-extra \
    --entrypoint python "$image" - <<'PY' || fail "The test failed. Do not use this folder with Immich."
import sys, numpy as np, onnx, onnxruntime as ort
from onnx import TensorProto as T, helper as h
ort.set_default_logger_severity(3)
rng = np.random.default_rng(0)
a, b = (rng.standard_normal((1, 256, 256)).astype(np.float32) for _ in "ab")
# A matrix multiplication uses rocBLAS, and ArgMax uses the device library of MIGraphX
nodes = [h.make_node("MatMul", ["a", "b"], ["product"]), h.make_node("ArgMax", ["product"], ["largest"], axis=2, keepdims=0)]
graph = h.make_graph(nodes, "test", [h.make_tensor_value_info(n, T.FLOAT, a.shape) for n in "ab"],
                     [h.make_tensor_value_info("product", T.FLOAT, a.shape), h.make_tensor_value_info("largest", T.INT64, (1, 256))])
model = h.make_model(graph, opset_imports=[h.make_opsetid("", 17)], ir_version=8)
session = ort.InferenceSession(model.SerializeToString(), providers=["MIGraphXExecutionProvider"])
if session.get_providers()[0] != "MIGraphXExecutionProvider":
    sys.exit("The graphics card is not available")
product, largest = session.run(None, {"a": a, "b": b})
error = np.abs(product - a @ b).max() / np.abs(product).max()
if error > 1e-3 or (largest != (a @ b).argmax(2)).any():
    sys.exit(f"Wrong result (error {error:.4f})")
print(f"Results of the graphics card and the CPU match (error {error:.6f})")
PY
  echo "OK: $folder works with this image and this graphics card"
}

if [[ ${1:-} == --test && $# -eq 2 ]]; then
  run_test "$(realpath "$2")"
  exit
fi
[[ $# -ge 1 && $# -le 2 && $1 != -* ]] || { grep -A1 '^# Usage' "$0" | cut -c3-; exit 2; }

folder=$(realpath -m "$1")
chip=${2:-$(detect_chip)} || fail "No AMD card found. Name the chip, for example gfx1010."
[[ $chip =~ ^gfx[0-9a-f]+$ ]] || fail "'$chip' is not a chip name"
[[ ! -e $folder ]] || fail "$folder exists already. Choose a new folder, or test it with --test."
[[ -d $(dirname "$folder") ]] || fail "$(dirname "$folder") does not exist"
if in_image "ls /opt/rocm/lib/rocblas/library/TensileLibrary_lazy_$chip.dat" >/dev/null 2>&1; then
  echo "The image supports $chip already. You do not need this script."
  exit
fi

rocm=$(rocm_version)
work=$(mktemp -d -p "$(dirname "$folder")" .rocm-support.XXXXXX)
trap 'in_image "rm -rf /work/*" -v "$work:/work"; rmdir "$work"' EXIT
echo "Building support for $chip with ROCm $rocm. This takes about 5 minutes."

for project in rocBLAS Tensile AMDMIGraphX; do
  mkdir "$work/$project"
  curl -fsSL "https://github.com/ROCm/$project/archive/refs/tags/rocm-$rocm.tar.gz" |
    tar xz -C "$work/$project" --strip-components=1
done
python=$(in_image 'python -c "import sys; print(\"%d.%d\" % sys.version_info[:2])"')
docker run --rm -v "$work:/work" "python:$python-slim" pip install -q --root-user-action=ignore \
  --disable-pip-version-check --target /work/packages joblib pyyaml msgpack rich simplejson orjson packaging

cat >"$work/build.sh" <<'BUILD'
set -euo pipefail
export PATH=/opt/rocm/bin:/opt/rocm/llvm/bin:$PATH
cd /work
mkdir -p result objects generated/migraphx/gpu/device

echo "1/2 rocBLAS"
PYTHONPATH=packages python3 Tensile/Tensile/bin/TensileCreateLibrary --merge-files --separate-architectures \
  --lazy-library-loading --no-short-file-names --library-format=msgpack --code-object-version=default \
  --cxx-compiler=amdclang++ --architecture="$CHIP" --jobs="$JOBS" \
  rocBLAS/library/src/blas3/Tensile/Logic/asm_full rocblas-out HIP >rocblas.log 2>&1 || { tail -20 rocblas.log; exit 1; }
test -s "rocblas-out/library/TensileLibrary_lazy_$CHIP.dat"
# All files belong together: the index files only fit to the kernels of the same build
mv rocblas-out/library result/rocblas

echo "2/2 MIGraphX device library"
version=$(grep -oP 'rocm_setup_version\(VERSION \K[0-9.]+' AMDMIGraphX/CMakeLists.txt)
IFS=. read -r major minor patch <<<"$version"
library=$(basename "$(find /opt/rocm/lib/migraphx/lib -type l -name 'libmigraphx_device.so.*')")
# These headers are normally generated by CMake
header() { printf '#pragma once\n#define %s_EXPORT __attribute__((visibility("default")))\n' "$2" >"generated/migraphx/$1"; }
header export.h MIGRAPHX
header gpu/export.h MIGRAPHX_GPU
header gpu/device/export.h MIGRAPHX_DEVICE
printf '#define MIGRAPHX_VERSION_%s\n' "MAJOR $major" "MINOR $minor" "PATCH $patch" 'TWEAK ""' >generated/migraphx/version.h
sed "s/@GPU_TARGETS@/$CHIP/" AMDMIGraphX/src/targets/gpu/device/targets.hpp.in >generated/migraphx/gpu/device/targets.hpp
source=AMDMIGraphX/src
find $source/targets/gpu/device -name '*.cpp' -print0 | xargs -0 -P "$JOBS" -I{} sh -c '
  amdclang++ -x hip --offload-arch="$CHIP" -std=c++17 -O3 -DNDEBUG -fPIC -fvisibility=hidden -fvisibility-inlines-hidden -w \
    -Igenerated -I"$1/include" -I"$1/targets/gpu/include" -I"$1/targets/gpu/device/include" \
    -c "$2" -o "objects/$(basename "$2").o" || exit 255' _ $source {}
amdclang++ -shared --offload-arch="$CHIP" --hip-link -o "result/$library" objects/*.o "-Wl,-soname,$library" \
  '-Wl,-rpath,/opt/rocm/lib/migraphx/lib:/opt/rocm/lib' -L/opt/rocm/lib -lamdhip64 \
  "/opt/rocm/lib/migraphx/lib/${library/_device/}"

# The new library must offer every function that the GPU library of the image uses
symbols() { nm -D "$1" "/opt/rocm/lib/migraphx/lib/$2" | awk '{ print $NF }' | sort -u; }
missing=$(comm -23 <(comm -12 <(symbols --undefined-only "${library/_device/_gpu}") <(symbols --defined-only "$library")) \
  <(nm -D --defined-only "result/$library" | awk '{ print $NF }' | sort -u))
[[ -z $missing ]] || { echo "The new library is incomplete: $missing"; exit 1; }
chmod -R a+rwX result
BUILD
in_image 'bash /work/build.sh' -v "$work:/work" -e CHIP="$chip" -e JOBS="$jobs"
echo "$rocm" >"$work/result/rocm-version.txt"
mv "$work/result" "$folder"
in_image 'chmod -R a+rX,go-w /result' -v "$folder:/result"
run_test "$folder"

cat <<TEXT

Add these settings to the container immich-machine-learning:
  Path      $folder  ->  /rocm-extra  (Read Only)
  Variable  ROCBLAS_TENSILE_LIBPATH = /rocm-extra/rocblas
  Variable  LD_LIBRARY_PATH = /rocm-extra
TEXT
