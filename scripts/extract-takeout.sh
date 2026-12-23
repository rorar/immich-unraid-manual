#!/usr/bin/env bash
set -euo pipefail

# Google Takeout Archive Extractor with Verification
# Extracts all takeout-*.tgz archives and verifies each file on disk.

cd "${1:-.}"
TARGET="$(pwd)"

ARCHIVES=(takeout-*.tgz)
if [ ! -e "${ARCHIVES[0]}" ]; then
  echo "No takeout-*.tgz files found in $TARGET"
  exit 1
fi

echo "Found ${#ARCHIVES[@]} archive(s) in $TARGET"
echo ""

TOTAL_FAIL=0

for f in "${ARCHIVES[@]}"; do
  echo "================================================"
  echo "Extracting: $f"
  echo "================================================"

  # A non-zero status covers truncated or corrupt archives and failed writes
  # (e.g. disk full). The file check below cannot detect these cases.
  ARCHIVE_OK=1
  if ! tar -xzf "$f" -C "$TARGET"; then
    ARCHIVE_OK=0
  fi

  echo "Verifying: $f"
  # Literal quoting keeps names with umlauts intact in a non-UTF-8 locale.
  MISSING=()
  EXPECTED=0
  while IFS= read -r entry; do
    EXPECTED=$((EXPECTED + 1))
    if [ ! -e "$TARGET/$entry" ]; then
      MISSING+=("$entry")
    fi
  done < <(tar --quoting-style=literal -tzf "$f" 2>/dev/null)

  MISSING_COUNT=${#MISSING[@]}
  VERIFIED=$((EXPECTED - MISSING_COUNT))

  if [ "$ARCHIVE_OK" -eq 0 ]; then
    echo "WARNING: $f - extraction failed (see the tar errors above)."
    echo "The archive is damaged or incomplete, or the disk is full. Do not delete your Google Photos library."
    TOTAL_FAIL=1
  fi

  if [ "$MISSING_COUNT" -eq 0 ] && [ "$ARCHIVE_OK" -eq 1 ]; then
    echo "OK: $f - all $EXPECTED files verified."
  elif [ "$MISSING_COUNT" -gt 0 ]; then
    echo "WARNING: $f - $MISSING_COUNT of $EXPECTED files missing!"
    echo "Missing files:"
    for m in "${MISSING[@]}"; do
      echo "  - $m"
    done
    TOTAL_FAIL=1
  fi
  echo ""
done

echo "================================================"
if [ "$TOTAL_FAIL" -eq 0 ]; then
  echo "All archives extracted and verified successfully."
else
  echo "WARNING: Some archives failed or had missing files. Check the output above."
fi
echo "================================================"
echo ""
echo "Press Enter to close."
read -r || true
exit "$TOTAL_FAIL"
