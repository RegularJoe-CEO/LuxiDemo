#!/bin/bash
# driver/CUDA matrix: run on a fresh pod. usage: bash pod_run.sh TAG
T=$1; O=/root/out_$T; mkdir -p $O; exec > >(tee $O/run.log) 2>&1
echo START $(date -u +%FT%TZ)
nvidia-smi --query-gpu=index,name,pci.bus_id,compute_cap,memory.total,driver_version,power.limit --format=csv > $O/gpu.csv; cat $O/gpu.csv
nvidia-smi | head -5 > $O/nvidia_smi_head.txt
(nvcc --version 2>&1 | tail -2) > $O/nvcc_system.txt
getconf GNU_LIBC_VERSION > $O/glibc.txt; lscpu | grep "Model name" > $O/cpu.txt; uname -r > $O/kernel.txt
cd /root
[ -f pkg.tgz ] || curl -sSL -o pkg.tgz https://raw.githubusercontent.com/RegularJoe-CEO/LuxiDemo/main/downloads/luxi-replay-demo/luxi-replay-demo-1.0.1-linux-x86_64.tar.gz
echo "c2114aa7bd6c47822bdf94de2f7d77f1aa773a32dcc3268072cfb979c2e5c8b3  pkg.tgz" | sha256sum -c - || exit 9
tar xzf pkg.tgz; cd luxi-replay-demo-1.0.1-linux-x86_64
sha256sum --quiet -c SHA256SUMS && echo PKG_FILES_OK
./install.sh --gpu 2>&1 | tail -12
./luxi fetch-model 2>&1 | tail -3
./luxi inspect --device gpu --check-weights > $O/inspect.txt 2>&1; tail -25 $O/inspect.txt
.venv/bin/python -c "import torch;print('torch',torch.__version__,'cuda',torch.version.cuda,'cudnn',torch.backends.cudnn.version())" | tee $O/torch_cu129.txt
rm -rf luxi_out; ./luxi demo --device gpu > $O/demo_cu129.txt 2>&1; echo demo_rc=$? >> $O/demo_cu129.txt; tail -12 $O/demo_cu129.txt
mkdir -p $O/records_cu129; cp -r luxi_out/* $O/records_cu129/ 2>/dev/null
echo CU129_DONE $(date -u +%FT%TZ)
# CUDA axis: swap torch wheel (unsupported variant; label as such)
if [ -n "$ALT" ]; then
 uv=$(command -v uv || echo ./.uv/uv)
 $uv pip install -q --python .venv/bin/python "torch==2.13.0+$ALT" --index-url https://download.pytorch.org/whl/$ALT > $O/alt_install.txt 2>&1; echo alt_install_rc=$? >> $O/alt_install.txt; tail -3 $O/alt_install.txt
 .venv/bin/python -c "import torch;print('torch',torch.__version__,'cuda',torch.version.cuda,'cudnn',torch.backends.cudnn.version())" | tee $O/torch_$ALT.txt
 rm -rf luxi_out; ./luxi demo --device gpu > $O/demo_$ALT.txt 2>&1; echo demo_rc=$? >> $O/demo_$ALT.txt; tail -12 $O/demo_$ALT.txt
 mkdir -p $O/records_$ALT; cp -r luxi_out/* $O/records_$ALT/ 2>/dev/null
fi
echo ALL_DONE $(date -u +%FT%TZ)
