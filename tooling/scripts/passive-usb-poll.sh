#!/bin/zsh
# Passive USB timeline for macOS: reads the IORegistry only and never opens a device.
# Usage: tooling/scripts/passive-usb-poll.sh <output-dir> [seconds=300] [name=poll]
# Writes <name>.txt (one line of vendor:product IDs per poll) and, on every change of the
# device set, <name>-snap-N-HHMMSS-ioreg.txt and -interfaces.txt. Snapshots contain USB
# serial numbers: keep the output under the ignored evidence/ tree.
set -u
out=${1:?output directory required}
deadline=$(( $(date +%s) + ${2:-300} ))
name=${3:-poll}
mkdir -p "$out"
log="$out/$name.txt"
prev=""
n=0
while (( $(date +%s) < deadline )); do
  ts=$(date '+%H:%M:%S')
  snap=$(ioreg -p IOUSB -l -w0)
  ids=$(print -r -- "$snap" | awk '
    function flush() { if (seen) printf "%04x:%04x ", v, p; v=0; p=0; seen=0 }
    /\+-o / { flush() }
    /"idVendor" =/ { split($0, a, " = "); v=a[2]; seen=1 }
    /"idProduct" =/ { split($0, a, " = "); p=a[2]; seen=1 }
    END { flush() }')
  print -r -- "$ts ${ids:-none}" >> "$log"
  if [[ $ids != "$prev" && -n $ids ]] && (( n < 12 )); then
    n=$(( n + 1 ))
    stamp=${ts//:/}
    print -r -- "$snap" > "$out/$name-snap-$n-$stamp-ioreg.txt"
    ioreg -r -c IOUSBHostInterface -l -w0 > "$out/$name-snap-$n-$stamp-interfaces.txt"
  fi
  prev=$ids
  sleep 0.2
done
print -r -- "$(date '+%H:%M:%S') poller stopped" >> "$log"
