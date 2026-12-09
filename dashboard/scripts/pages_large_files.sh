#!/usr/bin/env bash
# Make an Evidence build fit Cloudflare Pages' 25 MiB per-file limit
# (D-086).
#
#   dashboard/scripts/pages_large_files.sh dashboard/build
#
# The only files over the limit are DuckDB-WASM's engines
# (duckdb-eh.wasm and duckdb-mvp.wasm, about 32 MB each), which every
# Evidence page loads to run its queries in the browser. Each one is
# checked byte for byte against the npm package the build used, then
# removed from the build and served instead from jsDelivr's copy of
# that same package version, through a redirect in _redirects. Any
# other file over the limit stops the deploy.
set -euo pipefail

BUILD=${1:?build directory}
LIMIT=$((25 * 1024 * 1024))
PKG=$(dirname "$BUILD")/node_modules/@duckdb/duckdb-wasm
VERSION=$(node -p "require('./$PKG/package.json').version")
CDN="https://cdn.jsdelivr.net/npm/@duckdb/duckdb-wasm@${VERSION}/dist"

status=0
while IFS= read -r -d '' file; do
  name=$(basename "$file")
  kind=$(sed -nE 's/^duckdb-(eh|mvp|coi)\..*\.wasm$/\1/p' <<<"$name")
  src="$PKG/dist/duckdb-${kind}.wasm"
  if [ -z "$kind" ] || ! cmp -s "$file" "$src"; then
    echo "over 25 MiB and not a known DuckDB-WASM engine: $file"
    status=1
    continue
  fi
  path=/${file#"$BUILD"/}
  echo "$path $CDN/duckdb-${kind}.wasm 302" >>"$BUILD/_redirects"
  rm "$file"
  echo "served from jsDelivr: $path -> duckdb-wasm@${VERSION} duckdb-${kind}.wasm"
done < <(find "$BUILD" -type f -size +"${LIMIT}"c -print0)
exit "$status"
