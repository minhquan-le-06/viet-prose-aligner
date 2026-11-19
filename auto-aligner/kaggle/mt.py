# Kaggle GPU job (T4 x2): Hy-MT2-7B zh->vi for the stale Hán sentences (auto-aligner mt-refresh).
# Source of kaggle/mt/mt.ipynb (python kaggle/build_nb.py mt). Cells split on "# %%".
# Input dataset <user>/aa-mt-requests: mt_requests.jsonl {id, text, ctx: [up to 2 previous sentences]}
# Output /kaggle/working/mt_refresh.jsonl {id, text, mt_vi}. Same prompt and decoding as kaggle/signals.py.

# %%
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers>=5.6.0"], check=True)

# %%
import glob, json, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

src = glob.glob("/kaggle/input/**/mt_requests.jsonl", recursive=True)[0]
reqs = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
print(src, len(reqs))
MODEL = "tencent/Hy-MT2-7B"
tok = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, device_map="auto",
                                             trust_remote_code=True).eval()


def prompt(r) -> str:
    if r["ctx"]:
        body = ("【背景信息】\n" + "".join(r["ctx"]) + "\n请结合背景信息将以下文本翻译为越南语，"
                "注意只需要输出翻译后的结果，不要额外解释，不要翻译背景信息：\n【待翻译文本】\n" + r["text"])
    else:
        body = "将以下文本翻译为越南语，注意只需要输出翻译后的结果，不要额外解释：\n\n" + r["text"]
    return tok.apply_chat_template([{"role": "user", "content": body}], tokenize=False, add_generation_prompt=True)


# %%
t0 = time.time()
out = {}
order = sorted(range(len(reqs)), key=lambda k: len(reqs[k]["text"]))
bs = 16
with torch.no_grad():
    for b in range(0, len(order), bs):
        batch = order[b:b + bs]
        enc = tok([prompt(reqs[k]) for k in batch], return_tensors="pt", padding=True,
                  add_special_tokens=False).to(model.device)
        maxlen = min(768, 8 * max(len(reqs[k]["text"]) for k in batch) + 32)
        gen = model.generate(**enc, max_new_tokens=maxlen, do_sample=False, repetition_penalty=1.05)
        for k, g in zip(batch, gen[:, enc["input_ids"].shape[1]:]):
            out[k] = tok.decode(g, skip_special_tokens=True).strip()
with open("/kaggle/working/mt_refresh.jsonl", "w", encoding="utf-8") as f:
    for k, r in enumerate(reqs):
        f.write(json.dumps({"id": r["id"], "text": r["text"], "mt_vi": out[k]}, ensure_ascii=False) + "\n")
print("done", len(out), round(time.time() - t0), "s")
for k in range(min(3, len(reqs))):
    print(reqs[k]["text"], "=>", out[k])
