# Kaggle GPU job (T4 x2): Hy-MT2-7B zh->vi translation + BGE-M3 span embeddings.
# Source of kaggle/signals.ipynb (build with: python kaggle/build_nb.py). Cells split on "# %%".
# Input dataset: <user>/aa-units containing 02_units.jsonl (+ mt_vi.jsonl when EMB_ONLY).
# Outputs in /kaggle/working:
#   mt_vi.jsonl  {id, mt_vi}                      (only when EMB_ONLY is False)
#   emb.npz      zh/mt: float16 [n_zh, SPAN_ZH, 1024]; vi: float16 [n_vi, SPAN_VI, 1024];
#                [k, L-1] = span of L atoms starting at k (same section only; zero rows where the span
#                leaves the section); ids_zh, ids_vi
# Atoms: Hán sentences (spans 1..3), Việt clauses (spans 1..SPAN_VI).
EMB_ONLY = True   # --emb-only: reuse mt_vi.jsonl from the input dataset, skip Hy-MT2
SPAN_ZH, SPAN_VI = 3, 12  # v2 grid: up to 12 Việt clauses per bead (8 = v1 cache; signals.span_vi reads the width)
CTX = 2  # previous Hán units given to Hy-MT2 as background

# %%
import subprocess, sys
if not EMB_ONLY:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers>=5.6.0", "sentence-transformers>=3"],
                   check=True)
else:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "sentence-transformers>=3"], check=True)

# %%
import glob, json, time
import numpy as np
import torch

src = glob.glob("/kaggle/input/**/02_units.jsonl", recursive=True)[0]
units = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
zh = [u for u in units if u["side"] == "zh"]
vi = [u for u in units if u["side"] == "vi"]
print(src, len(zh), len(vi), torch.cuda.device_count(), torch.__version__)

# %% Hy-MT2 translation, CTX previous units of the same section as background (skipped when EMB_ONLY)
if EMB_ONLY:
    mp = glob.glob("/kaggle/input/**/mt_vi.jsonl", recursive=True)[0]
    rows = {r["id"]: r["mt_vi"] for r in map(json.loads, open(mp, encoding="utf-8")) }
    mt = {i: rows[u["id"]] for i, u in enumerate(zh)}
    t0 = time.time()
else:
    from transformers import AutoModelForCausalLM, AutoTokenizer

    MODEL = "tencent/Hy-MT2-7B"
    tok = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, device_map="auto",
                                                 trust_remote_code=True).eval()


    def prompt(i: int) -> str:
        u = zh[i]
        ctx = [zh[j]["text"] for j in range(max(0, i - CTX), i) if zh[j]["sec"] == u["sec"]]
        if ctx:
            body = ("【背景信息】\n" + "".join(ctx) + "\n请结合背景信息将以下文本翻译为越南语，"
                    "注意只需要输出翻译后的结果，不要额外解释，不要翻译背景信息：\n【待翻译文本】\n" + u["text"])
        else:
            body = "将以下文本翻译为越南语，注意只需要输出翻译后的结果，不要额外解释：\n\n" + u["text"]
        return tok.apply_chat_template([{"role": "user", "content": body}], tokenize=False,
                                       add_generation_prompt=True)


    @torch.no_grad()
    def translate(idx: list[int], bs: int = 24) -> dict[int, str]:
        out = {}
        order = sorted(idx, key=lambda i: len(zh[i]["text"]))
        for b in range(0, len(order), bs):
            batch = order[b:b + bs]
            enc = tok([prompt(i) for i in batch], return_tensors="pt", padding=True,
                      add_special_tokens=False).to(model.device)
            maxlen = min(512, 8 * max(len(zh[i]["text"]) for i in batch) + 32)
            gen = model.generate(**enc, max_new_tokens=maxlen, do_sample=False, repetition_penalty=1.05)
            for i, g in zip(batch, gen[:, enc["input_ids"].shape[1]:]):
                out[i] = tok.decode(g, skip_special_tokens=True).strip()
            if b % (bs * 10) == 0:
                print(b, time.strftime("%X"), out[batch[0]][:80], flush=True)
        return out


    t0 = time.time()
    probe = translate(list(range(6)), bs=6)
    for i in range(6):
        print(zh[i]["text"], "=>", probe[i])
    assert all(probe[i] for i in range(6)), "empty MT output (fp16 overflow?)"
    mt = translate(list(range(len(zh))))
    print("MT done", round(time.time() - t0), "s")
    with open("/kaggle/working/mt_vi.jsonl", "w", encoding="utf-8") as f:
        for i, u in enumerate(zh):
            f.write(json.dumps({"id": u["id"], "mt_vi": mt[i]}, ensure_ascii=False) + "\n")
    del model
    torch.cuda.empty_cache()

# %% BGE-M3 dense embeddings for spans of 1..SPAN consecutive atoms within a section
from sentence_transformers import SentenceTransformer

emb_model = SentenceTransformer("BAAI/bge-m3", device="cuda")
emb_model.half()


def span_embed(texts: list[str], secs: list[str], sep: str, span: int) -> np.ndarray:
    n = len(texts)
    keys, strs = [], []
    for k in range(n):
        for L in range(1, span + 1):
            if k + L <= n and secs[k + L - 1] == secs[k]:
                keys.append((k, L - 1))
                strs.append(sep.join(texts[k:k + L]))
    vecs = emb_model.encode(strs, batch_size=64, normalize_embeddings=True, show_progress_bar=False,
                            convert_to_numpy=True)
    arr = np.zeros((n, span, vecs.shape[1]), dtype=np.float16)
    for (k, l), v in zip(keys, vecs):
        arr[k, l] = v
    return arr


zsec = [u["sec"] for u in zh]
E = {
    "zh": span_embed([u["text"] for u in zh], zsec, "", SPAN_ZH),
    "vi": span_embed([u["text"] for u in vi], [u["sec"] for u in vi], " ", SPAN_VI),
    "mt": span_embed([mt[i] for i in range(len(zh))], zsec, " ", SPAN_ZH),
}
np.savez_compressed("/kaggle/working/emb.npz", **E, ids_zh=np.array([u["id"] for u in zh]),
                    ids_vi=np.array([u["id"] for u in vi]))
print({k: v.shape for k, v in E.items()}, "total", round(time.time() - t0), "s")
