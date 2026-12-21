#!/bin/bash
set -euo pipefail
if [[ $# -lt 2 ]]; then echo 'usage: build-worker.sh SOURCE OUTPUT [RATTLE_OPTIONS...]' >&2; exit 2; fi
port=${RATTLE_PORT_ROOT:?set RATTLE_PORT_ROOT}
compiler=${RATTLE_BIN:-"$port/build/rattle"}
source_path=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
output_path=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
shift 2
lib="$port/rattle/library"
exec "$compiler" build --unproved --target arm64-macos --crate-name app --output "$output_path" --threads 2 -O3 --library-crates core,os,access,heap,global,alloc,std "$@" \
  "core=$lib/core/src/lib.rt" "os=$lib/os/src/lib.rt,core" "global=$lib/global/src/lib.rt,core" \
  "access=$lib/access/src/lib.rt,core,os" "alloc=$lib/alloc/src/lib.rt,core,global" \
  "heap=$lib/heap/src/lib.rt,core,os,access,alloc" "std=$lib/std/src/lib.rt,core,os,access,heap,global,alloc" \
  "app=$source_path,core,os,std"
