#!/bin/bash
# Run on each web instance. Loads every CPU core for 15 minutes to trigger scaling.
for i in $(seq "$(nproc)"); do
  timeout 900 sha256sum /dev/zero &
done
echo "CPU load started. Stop early with: pkill sha256sum"
