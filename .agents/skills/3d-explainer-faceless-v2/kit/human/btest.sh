#!/bin/bash
# quick look only: btest.sh SCRIPT.py W H SAMPLES OUTDIR "[frames]" "dict(...)"   one test at a time for everybody, it waits its turn
cd "$(dirname "$0")"; export BLENDER_USER_RESOURCES="$PWD/blender-home" PYTHONUNBUFFERED=1; mkdir -p out; s=$1; shift; n=$(basename $s .py)
/usr/bin/lockf -t 600 "${TMPDIR:-/tmp}/3dexplainer-btest.lock" /usr/bin/perl -e 'alarm 170; exec @ARGV' /Applications/Blender.app/Contents/MacOS/Blender -b --python $s -- "$@" > out/t_$n.log 2>&1; grep -hE "TOO FAR|KEYED|FILM|Error|line [0-9]+, in|!!|^PX" out/t_$n.log | cut -c1-240 | head -25
