#!/bin/bash
# usage: run_crawl.sh <tab>  — repeats crawl.py until finished
T=$1; cd /home/claude/app/qa
for i in $(seq 1 12); do
  python3 crawl.py $T 3 900 >> /home/claude/qa/crawl_$T.log 2>&1
  python3 -c "import json,sys; sys.exit(0 if json.load(open('/home/claude/qa/crawl_$T.json')).get('finished') else 1)" && break
done
echo DONE >> /home/claude/qa/crawl_$T.log
