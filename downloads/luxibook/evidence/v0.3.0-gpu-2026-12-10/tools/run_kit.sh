#!/bin/bash
# Runs on a RunPod GPU pod: download the published v0.3.0 binaries from the
# pinned LuxiDemo commit, check their sha256, then produce one evidence folder.
set -u
LABEL="$1"
cd /root/kit
B=https://raw.githubusercontent.com/RegularJoe-CEO/LuxiDemo/cb7e348fd890a0c52392393bda4e53f1dcaba24d/downloads/luxibook
mkdir -p dl out
{
for f in luxi-book-linux-x86_64 luxi-book-linux-x86_64-cuda; do
  if curl -fsSL --retry 3 -o dl/$f "$B/$f"; then echo "download $f: ok"; else echo "download $f: FAILED, using the copy sent by scp"; cp "$f" dl/$f; fi
done
sha256sum dl/luxi-book-linux-x86_64 dl/luxi-book-linux-x86_64-cuda
echo "expected b80c2fde4351aed0d4cb7b005cda05637564bdaac28c315a7d0b60202552128a  luxi-book-linux-x86_64"
echo "expected 7f8e39dc1ff6b61e012d0b88872314b45dc1a5145d7ad23c24f333ab66a98c3b  luxi-book-linux-x86_64-cuda"
} > download_check.txt 2>&1
chmod +x dl/* kernel_gpu_check
[ -f rust.txt ] || python3 -c "import lzma,shutil; shutil.copyfileobj(lzma.open('rust.txt.xz'), open('rust.txt','wb'))"
python3 make_evidence_gpu.py dl/luxi-book-linux-x86_64 dl/luxi-book-linux-x86_64-cuda testdata booka "out/$LABEL" "$LABEL" kernel_gpu_check rust.txt > "out/$LABEL.run.log" 2>&1
cp download_check.txt "out/$LABEL/download_check.txt"
tar czf "out/$LABEL.tgz" -C out "$LABEL" "$LABEL.run.log"
tail -1 "out/$LABEL.run.log"
echo KIT_DONE
