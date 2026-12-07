#!/usr/bin/env bash
# The benchmark day on the on-demand instance (docs/13_spark_benchmark.md).
#   scripts/bench/run_day.sh <bucket> <day, e.g. 2026-12-01> [speed]
# Run A: the Spark job on the day's raw hours paced at real time
# (speed 1, about 24 h). Run B: the same day flat out into a fresh
# folder (throughput). Run C: the light worker's replay of the same day
# on the same box, then `worker verify` of A and B against it.
# Never run this on the collector host.
set -euo pipefail
bucket="$1"
day="$2"
speed="${3:-1}"
start="${day}T00"
end="$(date -u -d "${day} + 1 day" +%Y-%m-%d)T00"
feeds=$(python3 - <<'PY'
import tomllib
raw = tomllib.load(open("config/feeds.toml", "rb"))
kinds = {"trip_updates", "vehicle_positions", "service_alerts"}
print(" ".join(
    f"--feed {f['name']}" for f in raw["feeds"]
    if f.get("enabled", True) and f["kind"] in kinds
))
PY
)
log() { echo "$(date -u +%FT%TZ) $*" | tee -a data-bench/run_day.log; }
compose() { docker compose --profile bench "$@"; }

mkdir -p data-bench
# bronze.snapshot stores protobuf's error text, so the benchmark image is
# built with the worker image's protobuf and GTFS-realtime bindings, then
# checked (27 Nov rehearsal; the bindings since the 5 Dec run).
ver() { docker compose --profile "$1" run --rm --no-deps --entrypoint \
  python "$2" -c "from importlib.metadata import version as v; \
print(v('protobuf'), v('gtfs-realtime-bindings'))"; }
docker compose --profile worker build worker
a="$(ver worker worker)"
compose build --build-arg PROTOBUF_VERSION="${a%% *}" \
  --build-arg GTFS_RT_VERSION="${a##* }"
b="$(ver bench bench-produce)"
if [ "$a" != "$b" ]; then
  log "protobuf, bindings differ: worker $a, bench $b"
  exit 1
fi
log "protobuf, bindings $a in both images"

# A rerun must start clean, and is checked before the 24 h run, not
# after it: a run folder holds Spark checkpoints for offsets that no
# longer exist, the worker's lakehouse would resume instead of
# rebuilding, and stats files are appended to (review 2026-11-29, PR #7;
# second Codex review, D-067).
for dir in paced flat worker worker-scratch; do
  if [ -n "$(ls -A "data-bench/$dir" 2>/dev/null)" ]; then
    log "data-bench/$dir is not empty; move it away first"
    exit 1
  fi
done
if ls data-bench/stats-*.jsonl >/dev/null 2>&1; then
  log "data-bench holds stats files of an earlier run; move them away first"
  exit 1
fi

sampler=""
sample() {  # one stats file per run, so runs do not mix
  [ -n "$sampler" ] && kill "$sampler" 2>/dev/null || true
  scripts/bench/sample_stats.sh "data-bench/stats-$1.jsonl" 30 &
  sampler=$!
}
trap '[ -n "$sampler" ] && kill $sampler 2>/dev/null || true' EXIT

# Flat out, every micro-batch is full, and 400 snapshots per batch ran the
# pandas grouped-state step past the 6 GiB stream limit on an 8 GB box
# (6 Dec run; 100 also ran out, 50 held at about 4.5 GiB). The flat run takes BENCH_MAX_OFFSETS (default 50).
offsets() {
  if [ "$1" = flat ]; then echo "${BENCH_MAX_OFFSETS:-50}"; else echo 400; fi
}

run_stream() {  # $1 = folder under data-bench, $2 = speed
  local dir="$1" pace="$2" name="bench-stream-$1" code produced
  log "run $dir: speed $pace, $start to $end"
  compose down -v --remove-orphans
  docker rm -f "$name" >/dev/null 2>&1 || true
  sample "$dir"
  compose up -d redpanda
  compose run --rm -e BENCH_DATA_DIR="/bench/$dir" bench-produce topics
  # No --rm: the container must outlive a crash so its exit code and
  # logs can be read.
  compose run -d --name "$name" \
    -e BENCH_DATA_DIR="/bench/$dir" bench-stream \
    stream --trigger "${BENCH_TRIGGER_S:-15}" --idle-stop 300 \
    --max-offsets "$(offsets "$dir")"
  # Stop the producer at once if the stream dies part-way.
  ( while [ "$(docker inspect -f '{{.State.Running}}' "$name")" = true ]
    do sleep 30; done
    docker ps -q --filter label=com.docker.compose.service=bench-produce \
      | xargs -r docker kill >/dev/null ) &
  local watch=$!
  # The producer fails when the watcher kills it after a stream crash;
  # read its status here, so set -e does not exit before the stream's
  # log is kept and the watcher stopped (review 2026-11-29, PR #9).
  set +e
  compose run --rm -e BENCH_DATA_DIR="/bench/$dir" bench-produce \
    produce --bucket "$bucket" --start "$start" --end "$end" \
    --speed "$pace" | tee -a data-bench/run_day.log
  produced="${PIPESTATUS[0]}"
  set -e
  if [ "$produced" != 0 ]; then
    docker stop "$name" >/dev/null 2>&1 || true
  fi
  code="$(docker wait "$name")"
  kill "$watch" 2>/dev/null || true
  docker logs "$name" > "data-bench/stream-$dir.log" 2>&1
  docker rm "$name" >/dev/null
  if [ "$code" != 0 ] || [ "$produced" != 0 ]; then
    log "run $dir: stream exited $code, producer $produced;" \
      "see data-bench/stream-$dir.log"
    exit 1
  fi
  compose run --rm -e BENCH_DATA_DIR="/bench/$dir" bench-produce \
    report --stats "/bench/stats-$dir.jsonl" > "data-bench/report-$dir.md"
  log "run $dir done: data-bench/report-$dir.md"
}

worker() {  # the light worker under its 900 MB cap, as on the server
  docker compose --profile worker run --rm --entrypoint python \
    -v "$PWD/data-bench:/bench" worker -m transit_lakehouse.worker \
    --data-dir /bench/worker "$@"
}

run_stream paced "$speed"
run_stream flat 0
compose down -v

# replay compacts and expires as it goes since I-20 was fixed (D-056),
# so one run covers the whole day.
log "run worker: replay $start to $end"
sample worker
SECONDS=0
worker replay --bucket "$bucket" $feeds --scratch /bench/worker-scratch \
  --start "$start" --end "$end" | tee -a data-bench/run_day.log
log "worker replay took $SECONDS s"
for dir in paced flat; do
  log "verify worker vs $dir"
  worker verify --other "/bench/$dir" $feeds --start "$start" \
    --end "$end" | tee -a data-bench/run_day.log
done
log "all done"
