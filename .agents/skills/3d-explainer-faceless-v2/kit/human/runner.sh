#!/bin/bash
# the one long-render queue. jobs/NN_NAME.job = NAME|COUNT|LAST|SCRIPT.py|W|H|SAMPLES|FRAMES|OPTIONS   (lowest number first). touch jobs/STOP ends it when the jobs are done
cd "$(dirname "$0")"; export BLENDER_USER_RESOURCES="$PWD/blender-home" PYTHONUNBUFFERED=1; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p out jobs clips; rm -f jobs/STOP
exec 9>"${TMPDIR:-/tmp}/3dexplainer-runner.lock"; /usr/bin/lockf -s -t 0 9 || { echo "another render queue is running: one at a time"; exit 1; }
while true; do j=$(ls jobs/*.job 2>/dev/null | head -1); [ -z "$j" ] && { [ -f jobs/STOP ] && break; sleep 2; continue; }
IFS='|' read -r d n last s w h sp fr op < "$j"; for try in 1 2 3; do [ "$(ls clips/$d 2>/dev/null | wc -l)" -ge "$n" ] && break; "$B" -b --python $s -- $w $h $sp "$PWD/clips/$d" "$fr" "$op" > out/q_$d.log 2>&1 9>&- & p=$!; l=-1; still=0; while kill -0 $p 2>/dev/null; do sleep 3; c=$(ls clips/$d 2>/dev/null | wc -l); if [ "$c" = "$l" ]; then still=$((still+3)); else still=0; l=$c; fi; [ $still -ge 170 ] && kill -9 $p; done; done
python3 - "$d" "$last" <<'P'
import sys,os,shutil
d='clips/'+sys.argv[1]; L=None
for i in range(1,int(sys.argv[2])+1):
    p=f'{d}/{i:04d}.jpg'
    if os.path.exists(p): L=p
    elif L: shutil.copy(L,p)
P
echo "$(date +%H:%M:%S) $d $(ls clips/$d 2>/dev/null | wc -l)" >> out/runner.log; mv "$j" "$j.done"; done; echo "RUNNER STOPPED" >> out/runner.log
