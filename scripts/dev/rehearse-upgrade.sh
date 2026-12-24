#!/usr/bin/env bash
# Rehearse an Immich or PostgreSQL upgrade with a copy of the database.
#
# Usage: rehearse-upgrade.sh BACKUP.sql.gz WORKDIR
#
# The script restores the backup into its own containers, starts the new Immich
# version, upgrades PostgreSQL, and compares the contents before and after.
# It never touches your live containers: all names start with "rehearsal-", and
# they run in their own Docker network without published ports.
#
# WORKDIR must be a new folder on a local disk. On Unraid, use a pool path such
# as /mnt/cache/appdata/rehearsal, because the database rejects /mnt/user.
#
# Variables, with their defaults:
#   OLD_DB      ghcr.io/immich-app/postgres:18-vectorchord0.5.3-pgvector0.8.1
#   NEW_DB      ghcr.io/immich-app/postgres:19-vectorchord1.5.0
#   NEW_IMMICH  ghcr.io/immich-app/immich-server:release
set -euo pipefail

OLD_DB=${OLD_DB:-ghcr.io/immich-app/postgres:18-vectorchord0.5.3-pgvector0.8.1}
NEW_DB=${NEW_DB:-ghcr.io/immich-app/postgres:19-vectorchord1.5.0}
NEW_IMMICH=${NEW_IMMICH:-ghcr.io/immich-app/immich-server:release}

[[ $# -eq 2 ]] || { grep -m1 '^# Usage' "$0" | cut -c3-; exit 2; }
backup=$(realpath "$1")
workdir=$(realpath -m "$2")
gzip -t "$backup"
[[ ! -e $workdir ]] || { echo "ERROR: $workdir exists already. Choose a new folder."; exit 1; }
if [[ -n $(docker ps -aq --filter 'name=^rehearsal-') ]]; then
  echo "ERROR: containers of an earlier rehearsal exist. Remove them first."
  exit 1
fi

cleanup() {
  docker rm -fv rehearsal-server rehearsal-valkey rehearsal-db >/dev/null 2>&1 || true
  docker network rm rehearsal >/dev/null 2>&1 || true
  echo "The containers are removed. Delete the copy of the database yourself: $workdir"
}
trap cleanup EXIT

mkdir -p "$workdir"/{db,data}
docker network create rehearsal >/dev/null

wait_for() { # wait_for SECONDS COMMAND...
  local seconds=$1 i
  shift
  for ((i = 0; i < seconds; i++)); do
    "$@" >/dev/null 2>&1 && return
    sleep 1
  done
  echo "ERROR: timeout after $seconds s: $*"
  docker logs --tail 20 rehearsal-db || true
  docker logs --tail 20 rehearsal-server || true
  return 1
}

start_db() {
  docker rm -f rehearsal-db >/dev/null 2>&1 || true
  docker run -d --name rehearsal-db --network rehearsal --shm-size=128m \
    -e POSTGRES_PASSWORD=rehearsal -e POSTGRES_DB=immich -e POSTGRES_INITDB_ARGS=--data-checksums \
    -v "$workdir/db:/var/lib/postgresql" "$1" >/dev/null
  # -h: during the first start, the database only listens on its socket
  wait_for 300 docker exec rehearsal-db pg_isready -h 127.0.0.1 -U postgres
}

geodata_ready() {
  local log
  log=$(docker logs rehearsal-server 2>&1)
  [[ $log == *"Initializing metadata repository"* ]] || return 1
  sleep 2
  log=$(docker logs rehearsal-server 2>&1)
  [[ $log != *"Starting geodata import"* || $log == *"Geodata import completed"* ]]
}

start_immich() {
  docker rm -f rehearsal-server >/dev/null 2>&1 || true
  docker run -d --name rehearsal-server --network rehearsal \
    -e DB_HOSTNAME=rehearsal-db -e DB_PASSWORD=rehearsal -e DB_DATABASE_NAME=immich \
    -e REDIS_HOSTNAME=rehearsal-valkey -e IMMICH_CONFIG_MACHINE_LEARNING_ENABLED=false \
    -e IMMICH_IGNORE_MOUNT_CHECK_ERRORS=true -v "$workdir/data:/data" "$NEW_IMMICH" >/dev/null
  wait_for 600 docker exec rehearsal-server curl -fsS http://localhost:2283/api/server/ping
  # Immich can import place names in the background after the start. If it is
  # stopped during the import, indexes are missing until the next start.
  wait_for 300 geodata_ready
  # no "grep -q" here: it closes the pipe early, and pipefail turns that into an error
  docker logs rehearsal-server 2>&1 | grep 'No schema drift detected' >/dev/null ||
    { echo "ERROR: Immich did not confirm the database schema"; return 1; }
}

query() { docker exec rehearsal-db psql -X -At -v ON_ERROR_STOP=1 -U postgres -d immich -c "$1"; }

snapshot() {
  query "
    select 'photos and videos', count(*) from asset
    union all select 'albums', count(*) from album
    union all select 'people', count(*) from person
    union all select 'faces', count(*) from asset_face
    union all select 'search entries', count(*) from smart_search
    order by 1"
  query "select 'checksums', md5(string_agg(id::text || encode(checksum, 'hex'), ',' order by id)) from asset"
}

compare() {
  snapshot >"$workdir/after.txt"
  diff "$workdir/before.txt" "$workdir/after.txt" || { echo "FAILED: $1 changed the contents"; exit 1; }
  echo "OK: $1"
}

echo "1. Restore the backup into $OLD_DB"
start_db "$OLD_DB"
zcat "$backup" |
  sed "s/SELECT pg_catalog.set_config('search_path', '', false);/SELECT pg_catalog.set_config('search_path', 'public, pg_catalog', true);/g" |
  docker exec -i rehearsal-db psql -X -q -U postgres -d immich -v ON_ERROR_STOP=1 >/dev/null 2>"$workdir/restore.log" ||
  { tail -5 "$workdir/restore.log"; exit 1; }
snapshot | tee "$workdir/before.txt"

echo "2. Start $NEW_IMMICH"
docker run -d --name rehearsal-valkey --network rehearsal valkey/valkey:latest >/dev/null
start_immich
compare "Immich $(docker exec rehearsal-server curl -fsS http://localhost:2283/api/server/version | grep -oE '[0-9]+' | paste -sd. | cut -d. -f1-3)"

echo "3. Upgrade the database to $NEW_DB"
docker stop -t 30 rehearsal-server rehearsal-db >/dev/null
start_db "$NEW_DB-upgrade"
docker logs rehearsal-db 2>&1 | grep 'Major upgrade .* complete'
docker stop -t 30 rehearsal-db >/dev/null
start_db "$NEW_DB"
start_immich
compare "$(query 'select split_part(version(), $$ ($$, 1)')"
