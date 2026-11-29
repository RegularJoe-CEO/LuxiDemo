#!/bin/bash
# full 136-answer suite on one GPU. usage: bash fs_run.sh TAG
T=$1; O=/root/fs_$T; mkdir -p $O; exec > >(tee $O/run.log) 2>&1
echo START $(date -u +%FT%TZ)
nvidia-smi --query-gpu=index,name,pci.bus_id,compute_cap,memory.total,driver_version,power.limit --format=csv > $O/gpu.csv; cat $O/gpu.csv
nvidia-smi | head -5 > $O/nvidia_smi_head.txt; lscpu | grep "Model name" > $O/cpu.txt
cd /root; curl -sSL -o pkg.tgz https://raw.githubusercontent.com/RegularJoe-CEO/LuxiDemo/main/downloads/luxi-replay-demo/luxi-replay-demo-1.0.1-linux-x86_64.tar.gz
echo "c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3  pkg.tgz" | sha256sum -c - || exit 9
tar xzf pkg.tgz; cd luxi-replay-demo-1.0.1-linux-x86_64; sha256sum --quiet -c SHA256SUMS && echo PKG_FILES_OK
./install.sh --gpu 2>&1 | tail -4; ./luxi fetch-model 2>&1 | tail -2
.venv/bin/python -c "import torch;print('torch',torch.__version__,'cuda',torch.version.cuda,'cudnn',torch.backends.cudnn.version())" | tee $O/torch.txt
echo FULLSUITE_START $(date -u +%FT%TZ)
./luxi full-suite --device gpu --out $O/suite_out > $O/fullsuite.txt 2>&1; echo fullsuite_rc=$? >> $O/fullsuite.txt
tail -30 $O/fullsuite.txt
echo FULLSUITE_DONE $(date -u +%FT%TZ)
