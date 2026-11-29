#!/bin/bash
# usage: alt_run.sh TAG ALT  (cu126|cu130): swap torch wheel in the package venv, rerun short replay
T=$1; A=$2; O=/root/out_$T; cd /root/luxi-replay-demo-1.0.1-linux-x86_64
uv=$(command -v uv || echo ./.uv/uv)
$uv pip install -q --python .venv/bin/python "torch==2.13.0+$A" --index-url https://download.pytorch.org/whl/$A > $O/alt_install_$A.txt 2>&1; echo alt_install_rc=$? >> $O/alt_install_$A.txt
.venv/bin/python -c "import torch;print('torch',torch.__version__,'cuda',torch.version.cuda,'cudnn',torch.backends.cudnn.version(),'avail',torch.cuda.is_available())" | tee $O/torch_$A.txt
rm -rf luxi_out; ./luxi demo --device gpu > $O/demo_$A.txt 2>&1; echo demo_rc=$? >> $O/demo_$A.txt; tail -6 $O/demo_$A.txt
mkdir -p $O/records_$A; cp -r luxi_out/* $O/records_$A/ 2>/dev/null
echo ALT_DONE $A
