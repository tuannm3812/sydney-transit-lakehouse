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
# never builds or serves the site. It stops before publishing when the
# gate result does not show the day built (I-52, D-101). A rebuild
# through a bare `gold build` does not refresh that result: rebuild a
# day with scripts/gold_nightly.sh <day>, which runs the gate after. It needs no TfNSW key and never
# prints one. Logs to docs/reports/dashboard-publish.log.
#
# If DEPLOY_DISPATCH_TOKEN is set (a fine-grained GitHub token for this
# repository with Actions: read and write, kept in .env only), the
# script starts that workflow itself once the upload is done, because
# GitHub ran its schedule 6 to 19 h late every day 12-19 Dec 2026. The
# schedule stays as a backup. The token is passed to curl on stdin,
# never on the command line, and is never logged.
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

# Never publish a night whose build failed over the last good extract
# (I-52): the site keeps the day before until the day is rebuilt. The
# nightly writes the gate result after every build, failed or not.
# PUBLISH_FORCE=1 skips this check.
if [ "${PUBLISH_FORCE:-0}" != 1 ]; then
  set +e
  docker compose --profile tools run --rm checks gold-built --day "$DAY"
  ok=$?
  set -e
  # 0 = built, 3 = no gate result on this host; anything else (a
  # failed or missing day, or the check itself failing) stops.
  if [ "$ok" -eq 3 ]; then
    say "no gate result to check, publishing"
  elif [ "$ok" -ne 0 ]; then
    say "gold build for ${DAY} not confirmed (exit ${ok}), not publishing"
    say "the site keeps the last good day; PUBLISH_FORCE=1 overrides"
    exit 5
  fi
fi

say "publish ${PUBLIC_FROM} to ${DAY}"
gold publish --from "$PUBLIC_FROM" --to "$DAY"
say "replay ${DAY}, keeping ${REPLAY_DAYS} days"
gold replay --day "$DAY" --out /data/gold/public/replay \
  --keep "$REPLAY_DAYS"
say "upload to s3://${PUBLIC_BUCKET}/public/"
docker compose --profile tools run --rm offload public \
  --bucket "$PUBLIC_BUCKET"

# From the environment, else from .env (read, never printed).
if [ -z "${DEPLOY_DISPATCH_TOKEN:-}" ] && [ -f .env ]; then
  DEPLOY_DISPATCH_TOKEN=$(sed -n 's/^DEPLOY_DISPATCH_TOKEN=//p' .env |
    tail -n 1)
  # One pair of surrounding quotes is allowed, as in most .env files.
  DEPLOY_DISPATCH_TOKEN=${DEPLOY_DISPATCH_TOKEN%\"}
  DEPLOY_DISPATCH_TOKEN=${DEPLOY_DISPATCH_TOKEN#\"}
  DEPLOY_DISPATCH_TOKEN=${DEPLOY_DISPATCH_TOKEN%\'}
  DEPLOY_DISPATCH_TOKEN=${DEPLOY_DISPATCH_TOKEN#\'}
fi
if [ -n "${DEPLOY_DISPATCH_TOKEN:-}" ]; then
  REPO=${DEPLOY_REPO:-tuannm3812/sydney-transit-lakehouse}
  url="https://api.github.com/repos/${REPO}/actions/workflows/dashboard-deploy.yml/dispatches"
  code=$(printf 'header = "Authorization: Bearer %s"\n' \
      "$DEPLOY_DISPATCH_TOKEN" |
    curl -sS -o /dev/null -w '%{http_code}' -K - -X POST \
      -H "Accept: application/vnd.github+json" \
      -d '{"ref":"main"}' "$url") || code=000
  if [ "$code" = 204 ]; then
    say "site deploy started"
  else
    say "site deploy not started (HTTP ${code}); the schedule will run it"
  fi
fi
say "done"
