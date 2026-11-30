#!/bin/bash
# Luxi vs vLLM head-to-head on one pod. Usage: LABEL=a40 bash h2h_pod.sh   (kit unpacked in /root/h2h)
cd /root/h2h; exec >> run.log 2>&1
say(){ echo "$* $(date -u +%FT%TZ)"; }
say START $LABEL
nvidia-smi > nvidia-smi.txt; nvidia-smi --query-gpu=name,driver_version,vbios_version,compute_cap,memory.total,power.limit --format=csv > gpu.csv
lscpu > cpu.txt; cat /etc/os-release > os.txt
export HF_HUB_ENABLE_HF_TRANSFER=1
D=/root/h2h/luxi-replay-demo-1.0.1-linux-x86_64
tar xzf luxi-replay-demo-1.0.1-linux-x86_64.tar.gz
command -v uv >/dev/null || (curl -LsSf https://astral.sh/uv/install.sh | sh) > uv.log 2>&1
export PATH=$HOME/.local/bin:$PATH
# vLLM install in the background while Luxi installs and runs
( uv venv -q --python 3.12 /root/vv && uv pip install -q --python /root/vv/bin/python vllm==0.34.0 hf_transfer --torch-backend=${TB:-auto} > vllm_install.log 2>&1; echo rc=$? >> vllm_install.log; /root/vv/bin/python -c "import torch,vllm;print('VENV',torch.__version__,torch.version.cuda,vllm.__version__,torch.cuda.is_available())" >> vllm_install.log 2>&1 ) &
VI=$!
(cd $D && ./install.sh --gpu > /root/h2h/luxi_install.log 2>&1); say LUXI_INSTALL rc=$?
(cd $D && ./luxi fetch-model --model /root/m_r1 > /root/h2h/luxi_fetch.log 2>&1); say LUXI_FETCH rc=$?
(cd $D && ./luxi inspect --device gpu --check-weights --model /root/m_r1 > /root/h2h/luxi_inspect.log 2>&1); say LUXI_INSPECT rc=$?
(cd $D && timeout 5400 ./luxi full-suite --device gpu --model /root/m_r1 --out /root/h2h/luxi_full > /root/h2h/luxi_full.log 2>&1); say LUXI_FULL rc=$?
wait $VI; say VLLM_INSTALL $(tail -2 vllm_install.log | tr '\n' ' ')
timeout 5400 /root/vv/bin/python vllm_p17.py --model /root/m_r1 --ref $D/reference/nov09_h100_nvl_signed/full_suite --out vllm_bi.json --bi > vllm_bi.log 2>&1; say VLLM_BI rc=$?
/root/vv/bin/pip freeze > vllm_pip_freeze.txt 2>/dev/null || uv pip list --python /root/vv/bin/python > vllm_pip_freeze.txt
say END; touch DONE
