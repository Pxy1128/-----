"""Fetch the two named OpenAIR mono files on a network-enabled computer."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from shutil import copyfileobj
from scipy.io import wavfile

ROOT=Path(__file__).resolve().parents[1]


def fetch(spec):
    target=ROOT/spec["file"]
    target.parent.mkdir(exist_ok=True,parents=True)
    if target.exists():
        rate,audio=wavfile.read(target)
        print("已有 WAV",target.name,rate,len(audio))
        return
    temp=None
    try:
        with urlopen(spec["source"],timeout=18) as response, NamedTemporaryFile(
                dir=target.parent,suffix=".part",delete=False) as stream:
            temp=Path(stream.name)
            copyfileobj(response,stream)
        rate,audio=wavfile.read(temp)
        if rate<=0 or audio.ndim!=1 or not len(audio):
            raise ValueError("文件与单声道 IR 条目不符")
        os.replace(temp,target)
        print("已下载",target.name)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


if __name__=="__main__":
    errors=0
    for item in json.loads((ROOT/"config.json").read_text(encoding="utf8"))["scenes"]:
        if item["kind"]=="公开 IR":
            try:
                fetch(item)
            except (OSError,ValueError,EOFError) as exc:
                errors+=1
                print(item["id"],exc)
    raise SystemExit(int(bool(errors)))
