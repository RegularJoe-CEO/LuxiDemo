#!/bin/bash
# On a GPU pod: verify another GPU's receipts here, in GPU mode.
# usage: cross_verify.sh OTHER_LABEL   (receipts in /root/kit/other/<label>/)
L=$1
cd /root/kit
mkdir -p xv && cp testdata/example_book.csv testdata/stress_book_a.csv booka/book_2025-02-18.csv xv/
cd xv
for s in ex sa bookA; do
  case $s in ex) b=example_book.csv;; sa) b=stress_book_a.csv;; bookA) b=book_2025-02-18.csv;; esac
  cp ../other/$L/${s}_gpu.json ./${L}_${s}_gpu.json
  LUXIQUANT_HOME=/root/kit/xv/kh ../dl/luxi-book-linux-x86_64-cuda verify --book $b --receipt ${L}_${s}_gpu.json --mode gpu > ${L}_${s}_xverify.log 2>&1
  echo "$L $s exit=$? $(grep -c '^\s*\[OK' ${L}_${s}_xverify.log) ok-lines $(grep RESULT ${L}_${s}_xverify.log)"
done
