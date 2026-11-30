cd /root/h2h; export PATH=$HOME/.local/bin:$PATH HF_HUB_ENABLE_HF_TRANSFER=1
mkdir -p try1_hung && mv vllm_install.log vllm_bi.log vllm_pip_freeze.txt DONE try1_hung/ 2>/dev/null
echo "RETRY_VLLM_INSTALL $(date -u +%FT%TZ) (first install hung 45 min with no progress; killed)" >> run.log
timeout 1500 uv pip install --python /root/vv/bin/python vllm==0.34.0 hf_transfer --torch-backend=auto > vllm_install.log 2>&1; echo rc=$? >> vllm_install.log
/root/vv/bin/python -c "import torch,vllm;print('VENV',torch.__version__,torch.version.cuda,vllm.__version__,torch.cuda.is_available())" >> vllm_install.log 2>&1
echo "VLLM_INSTALL $(tail -2 vllm_install.log | tr '\n' ' ') $(date -u +%FT%TZ)" >> run.log
D=/root/h2h/luxi-replay-demo-1.0.1-linux-x86_64
timeout 3600 /root/vv/bin/python vllm_p17.py --model /root/m_r1 --ref $D/reference/nov09_h100_nvl_signed/full_suite --out vllm_bi.json --bi > vllm_bi.log 2>&1; echo "VLLM_BI rc=$? $(date -u +%FT%TZ)" >> run.log
uv pip list --python /root/vv/bin/python > vllm_pip_freeze.txt 2>&1; echo "END $(date -u +%FT%TZ)" >> run.log; touch DONE
