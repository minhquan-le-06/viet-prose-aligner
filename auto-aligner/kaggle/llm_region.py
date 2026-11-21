# Kaggle GPU job (T4 x2): proposal 7 — the LLM re-aligns suspicious windows (1 Hán sentence per row).
# Source of kaggle/llm_region/llm_region.ipynb (python kaggle/build_nb.py llm_region). Cells split on "# %%".
# Input dataset <user>/aa-llmfix-requests: llmfix_requests.jsonl {key, messages, max_tokens}
#   (auto-aligner llmfix-requests --work work/<book>)
# Output /kaggle/working/llmfix_raw.jsonl {key, out, engine} -> copy to work/<book>/, then auto-aligner llmfix
# Engine: vLLM + MODEL (TP=2, fp16) in its own venv so it cannot break the system torch; if that fails,
# transformers + FALLBACK (device_map=auto). Thinking is disabled (Qwen3 chat template flag).
MODEL = "Qwen/Qwen3-14B-AWQ"   # any vLLM-loadable chat model id (an AWQ/GPTQ 14B fits 2x T4)
FALLBACK = "Qwen/Qwen3-8B"     # transformers fallback, fp16
TP = 2                         # tensor parallel GPUs for vLLM
MAX_MODEL_LEN = 8192           # the longest window prompt is ~4k characters

# %%".
# Input dataset <user>/aa-llm: llm_requests.jsonl {key, messages, max_tokens}  (auto-aligner triage-requests)
# Output /kaggle/working/llm_raw.jsonl {key, out, engine}
# Engine: vLLM + Qwen/Qwen3-14B-AWQ (TP=2, fp16) in its own venv so it cannot break the system torch;
# if that fails, transformers + Qwen/Qwen3-8B fp16 (device_map=auto). Thinking is disabled.

# %%
import glob, json, os, subprocess, sys, time
src = glob.glob("/kaggle/input/**/llmfix_requests.jsonl", recursive=True)[0]
reqs = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
print(src, len(reqs))
OUT = "/kaggle/working/llmfix_raw.jsonl"

# %% try vLLM in an isolated venv
VLLM = r'''
import json, sys
from vllm import LLM, SamplingParams
reqs = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
MODEL, TP, MML = sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
llm = LLM(model=MODEL, tensor_parallel_size=TP, dtype="float16", max_model_len=MML, gpu_memory_utilization=0.92)
sp = [SamplingParams(temperature=0.0, max_tokens=int(r["max_tokens"])) for r in reqs]
outs = llm.chat([r["messages"] for r in reqs], sp, chat_template_kwargs={"enable_thinking": False})
with open(sys.argv[2], "w", encoding="utf-8") as f:
    for r, o in zip(reqs, outs):
        f.write(json.dumps({"key": r["key"], "out": o.outputs[0].text, "engine": "vllm:" + MODEL},
                           ensure_ascii=False) + "\n")
'''
t0 = time.time()
ok = False
try:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "uv"], check=True)
    subprocess.run(["uv", "venv", "/tmp/vv", "--python", "3.11"], check=True)
    subprocess.run(["uv", "pip", "install", "--python", "/tmp/vv/bin/python", "-q", "vllm"], check=True)
    open("/tmp/vllm_run.py", "w").write(VLLM)
    p = subprocess.run(["/tmp/vv/bin/python", "/tmp/vllm_run.py", src, OUT, MODEL, str(TP), str(MAX_MODEL_LEN)], capture_output=True, text=True,
                       timeout=4 * 3600)
    print(p.stdout[-3000:]); print(p.stderr[-6000:])
    ok = p.returncode == 0 and os.path.exists(OUT) and sum(1 for _ in open(OUT)) == len(reqs)
except Exception as e:  # noqa: BLE001
    print("vLLM path failed:", repr(e))
print("vLLM ok:", ok, round(time.time() - t0), "s")

# %% fallback: transformers + FALLBACK fp16
if not ok:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    MODEL = FALLBACK
    tok = AutoTokenizer.from_pretrained(MODEL)
    tok.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, device_map="auto").eval()
    prompts = [tok.apply_chat_template(r["messages"], tokenize=False, add_generation_prompt=True,
                                       enable_thinking=False) for r in reqs]
    order = sorted(range(len(reqs)), key=lambda k: len(prompts[k]))
    res = {}
    bs = 16
    with torch.no_grad():
        for b in range(0, len(order), bs):
            idx = order[b:b + bs]
            enc = tok([prompts[k] for k in idx], return_tensors="pt", padding=True).to(model.device)
            mx = max(int(reqs[k]["max_tokens"]) for k in idx)
            gen = model.generate(**enc, max_new_tokens=mx, do_sample=False)
            for k, g in zip(idx, gen[:, enc["input_ids"].shape[1]:]):
                res[k] = tok.decode(g, skip_special_tokens=True)
            if b % (bs * 10) == 0:
                print(b, time.strftime("%X"), res[idx[0]][:100], flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        for k, r in enumerate(reqs):
            f.write(json.dumps({"key": r["key"], "out": res[k], "engine": "transformers:" + MODEL},
                               ensure_ascii=False) + "\n")
print("done", round(time.time() - t0), "s")
for l in list(open(OUT, encoding="utf-8"))[:3] + list(open(OUT, encoding="utf-8"))[-2:]:
    print(l[:300])
