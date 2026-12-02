#!/usr/bin/env bash
# Nightly gold build and Phase 2 gate check (D-039, D-057, D-060, D-069,
# D-072).
#
#   scripts/gold_nightly.sh                         # yesterday, Sydney
#   scripts/gold_nightly.sh 2026-11-29 2026-11-30   # these service days
#
# Run on the collector host from cron at 23:30 UTC (10:30 Sydney in
# summer time). A service day's last scheduled trip ends at about 05:45
# Sydney the next morning, and the gate judges the day only from 3 hours
# after that (D-072), so a build before about 08:45 Sydney leaves the
# day open. If it starts before 09:00 Sydney, it waits until then.
#
# It builds each day with `gold build --day` (one Sydney service day at
# a time, D-060), then runs `gold gate` read-only from GATE_SINCE and
# writes the result to data/gold/gate.json. The gate exits 1 until 7
# green days in a row; that is not a failure of this script. A build
# with a failed model or test still gets the gate run, then exits 4.
#
# Before building it checks that no other build or backfill is running
# and that the host has room for the build, which peaks at about 850 MB
# (I-23): MIN_FREE_MB of memory and swap together, of which at least
# MIN_RAM_MB is RAM (D-070: the 2 GB host has about 830 MB free beside
# the collector and worker, so the rest comes from a swap file). It waits up to an hour, then
# gives up with exit 3; a missed night is fixed by building that day
# again. It needs no TfNSW key and never prints one. Logs to
# docs/reports/gold-nightly.log.
set -euo pipefail

cd "$(dirname "$0")/.."
LOG=${GOLD_LOG:-docs/reports/gold-nightly.log}
GATE_SINCE=${GATE_SINCE:-2026-11-29}
MIN_FREE_MB=${MIN_FREE_MB:-1100}
MIN_RAM_MB=${MIN_RAM_MB:-600}
exec >>"$LOG" 2>&1

say() { echo "$(date -u +%FT%TZ) gold-nightly: $*"; }

exec 9>/tmp/gold-nightly.lock
if ! flock -n 9; then
  say "another gold run holds the lock, stopping"
  exit 2
fi
if pgrep -f 'scripts/backfill\.sh' >/dev/null; then
  say "a backfill is running, stopping (D-060: never at the same time)"
  exit 2
fi

if [ "$#" -gt 0 ]; then
  DAYS=("$@")
else
  # The last trip ends at about 05:45 Sydney the next morning, and the
  # gate's grace is 3 h after it (D-072).
  ready_min=$((9 * 60))
  now_min=$((10#$(TZ=Australia/Sydney date +%H) * 60 \
    + 10#$(TZ=Australia/Sydney date +%M)))
  if [ "$now_min" -lt "$ready_min" ]; then
    wait_s=$(((ready_min - now_min) * 60))
    say "before 09:00 Sydney, waiting ${wait_s} s"
    sleep "$wait_s"
  fi
  DAYS=("$(TZ=Australia/Sydney date -d yesterday +%F)")
fi

ram_mb() { awk '/^MemAvailable:/ {print int($2 / 1024)}' /proc/meminfo; }
free_mb() {
  awk '/^(MemAvailable|SwapFree):/ {kb += $2} END {print int(kb / 1024)}' \
    /proc/meminfo
}
room() { [ "$(free_mb)" -ge "$MIN_FREE_MB" ] && [ "$(ram_mb)" -ge "$MIN_RAM_MB" ]; }
memory() { echo "$(ram_mb) MB RAM, $(free_mb) MB with swap"; }
for _ in $(seq 12); do
  room && break
  say "only $(memory) (need ${MIN_RAM_MB} and ${MIN_FREE_MB}), waiting 5 min"
  sleep 300
done
if ! room; then
  say "still only $(memory), giving up on ${DAYS[*]}"
  exit 3
fi

say "build ${DAYS[*]} ($(memory) available)"
start=$(date +%s)
# dbt exits 1 when any test fails, including a quality bar the gate
# only warns on (train timetable agreement from under 100 rows, D-059),
# so the gate runs either way: it judges the build from dq_results.
built=0
docker compose --profile gold run --rm --no-deps gold build \
  --day "${DAYS[@]}" || built=$?
say "build exit ${built} for ${DAYS[*]} in $(($(date +%s) - start)) s"

set +e
docker compose --profile gold run --rm --no-deps gold gate \
  --since "$GATE_SINCE" --json /data/gold/gate.json
rc=$?
set -e
say "gate exit ${rc} (0 = passed; 1 = fewer than 7 green days so far)"
[ "$rc" -le 1 ] || exit "$rc"
[ "$built" -eq 0 ] || exit 4
