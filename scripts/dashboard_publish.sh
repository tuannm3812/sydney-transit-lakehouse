#!/usr/bin/env bash
# Nightly public extract for the dashboard site (Phase 3 item 8).
#
#   PUBLIC_BUCKET=<bucket> scripts/dashboard_publish.sh            # yesterday
#   PUBLIC_BUCKET=<bucket> scripts/dashboard_publish.sh 2026-12-07 # this day
#
# Run on the collector host from cron after scripts/gold_nightly.sh. It
# writes the public Parquet extract for the complete service days from
# PUBLIC_FROM to the day asked (`gold publish`, D-045), adds that day's
# map replay and keeps the newest REPLAY_DAYS days of it, then copies
# data/gold/public/ to s3://PUBLIC_BUCKET/public/ with the instance
# role (`offload public`). A GitHub Actions workflow builds the site
# from that copy (.github/workflows/dashboard-deploy.yml); this host
# never builds or serves the site. It needs no TfNSW key and never
# prints one. Logs to docs/reports/dashboard-publish.log.
set -euo pipefail

cd "$(dirname "$0")/.."
LOG=${PUBLISH_LOG:-docs/reports/dashboard-publish.log}
PUBLIC_FROM=${PUBLIC_FROM:-2026-11-29}
REPLAY_DAYS=${REPLAY_DAYS:-7}
exec >>"$LOG" 2>&1

say() { echo "$(date -u +%FT%TZ) dashboard-publish: $*"; }

if [ -z "${PUBLIC_BUCKET:-}" ]; then
  say "PUBLIC_BUCKET is not set, stopping"
  exit 2
fi
DAY=${1:-$(TZ=Australia/Sydney date -d yesterday +%F)}

# The same lock as the nightly build: never beside a gold build.
exec 9>/tmp/gold-nightly.lock
if ! flock -w 3600 9; then
  say "a gold run still holds the lock after an hour, stopping"
  exit 2
fi

gold() { docker compose --profile gold run --rm --no-deps gold "$@"; }

say "publish ${PUBLIC_FROM} to ${DAY}"
gold publish --from "$PUBLIC_FROM" --to "$DAY"
say "replay ${DAY}, keeping ${REPLAY_DAYS} days"
gold replay --day "$DAY" --out /data/gold/public/replay \
  --keep "$REPLAY_DAYS"
say "upload to s3://${PUBLIC_BUCKET}/public/"
docker compose --profile tools run --rm offload public \
  --bucket "$PUBLIC_BUCKET"
say "done"
