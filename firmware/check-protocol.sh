#!/bin/sh
# Arduino builds each sketch from its own folder, so protocol.h exists twice. They must match.
cd "$(dirname "$0")" || exit 1
if cmp -s node/protocol.h gateway/protocol.h; then
  echo "protocol.h: node and gateway match"
else
  echo "protocol.h differs between node/ and gateway/:"
  diff node/protocol.h gateway/protocol.h
  exit 1
fi
