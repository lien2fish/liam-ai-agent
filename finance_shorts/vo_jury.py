#!/usr/bin/env python3
"""第二、三個聽寫模型（Paraformer＋Breeze ASR 25），給 check_vo.py 呼叫，不單獨用。

    ~/聲音素材/asr2/.venv/bin/python finance_shorts/vo_jury.py tw-08 3 17 40

Whisper 會靠語意把唸錯的字寫回正確的字（12-21 實測：稅→序、類似→瑞士、跟著→跟住，Whisper 全寫對）。
換兩個不同家、不同訓練資料的模型再聽一次；check_vo 只在兩個都聽到別的音時列 ⚠️ 抽聽。
單一模型的意見不採：Paraformer 不認得台灣用詞（青安→氫胺、保險→寶典），Breeze 寫法常不同（得→了）。
模型裝在獨立環境 ~/聲音素材/asr2/.venv，不動配音用的 tts 環境。
結果快取在 <集>/audio/_jury.json（音檔改過就重聽）。
"""

import json, os, sys
from pathlib import Path

os.environ.setdefault(
    "TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1"
)  # paraformer 舊格式權重，12-21 已檢查只含張量
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # xet 下載通道 12-21 回 403
ROOT = Path(__file__).resolve().parent


def main():
    eid, *only = sys.argv[1:]
    adir = ROOT / eid / "audio"
    cache_f = adir / "_jury.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    n = len(json.loads((ROOT / "scripts.json").read_text())["episodes"][eid]["lines"])
    todo = []
    for i in range(1, n + 1):
        if only and str(i) not in only:
            continue
        wav = adir / f"l{i}.mp3"
        stamp = f"{wav.stat().st_mtime_ns}-{wav.stat().st_size}"
        if cache.get(str(i), {}).get("stamp") != stamp:
            todo.append((i, wav, stamp))
    if todo:
        import librosa, torch
        from funasr import AutoModel
        from transformers import WhisperProcessor, WhisperForConditionalGeneration

        para = AutoModel(
            model="funasr/paraformer-zh", hub="hf", disable_update=True, device="cpu"
        )
        rid = "MediaTek-Research/Breeze-ASR-25"
        proc = WhisperProcessor.from_pretrained(rid)
        breeze = (
            WhisperForConditionalGeneration.from_pretrained(rid, dtype=torch.float16)
            .to("mps")
            .eval()
        )
        for i, wav, stamp in todo:
            w, _ = librosa.load(str(wav), sr=16000)
            f = proc(w, sampling_rate=16000, return_tensors="pt").input_features
            with torch.no_grad():
                ids = breeze.generate(
                    f.to("mps", torch.float16),
                    language="zh",
                    task="transcribe",
                    max_new_tokens=220,
                )
            cache[str(i)] = {
                "stamp": stamp,
                "paraformer": para.generate(input=w)[0]["text"].replace(" ", ""),
                "breeze": proc.batch_decode(ids, skip_special_tokens=True)[0],
            }
            cache_f.write_text(json.dumps(cache, ensure_ascii=False, indent=0))
    out = {k: v for k, v in cache.items() if not only or k in only}
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
