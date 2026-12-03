# 声音卷积｜从一面墙到四个空间
先看 **docs/01_理论讲解稿.md** 的第 2–4 节，再边听 results/theoretical_demo/B 的 input.wav 与 output.wav 边读 **docs/04_PPT逐页制作大纲.md**。正式汇报是同一句语音的四空间对照，当前可试听的是合成短音。

## 从项目根目录运行
Python 3.10+，建议独立虚拟环境。需要中文字体（Windows 微软雅黑，或安装 Noto Sans CJK SC）。
~~~powershell
python -m pip install -r requirements.txt
python src/generate_figures.py
python src/lecture_figures.py
python src/single_wall_demo.py
python src/verify_convolution.py
python -m unittest discover -s tests -v
~~~
单墙参数可改，例如 `python src/single_wall_demo.py --ld 2 --lr 5 --c 343 --a 0.5 --demo-delay 0.15 --fs 16000`。这会更新 theoretical_demo 下的结果，讲稿和 PPT 大纲内数字为默认设置。

## 接入录音
1. 按 docs/02_实验设计与数据要求.md 放入干声、教室与楼道单拍 WAV。默认路径见 config.json。公开 IR 可在可联网电脑运行 `python src/fetch_public_ir.py` 或从 docs/05 的直链保存原名。
2. 核对声道、底噪窗与可选起止时间后，运行 `python src/convolution_pipeline.py`。自定义入口为 `python src/convolution_pipeline.py --config config.json --output results/runs`。
3. 打开控制台打印的本轮目录。manifest.json 记录输入状态、来源、采样率、处理和验证参数。waveform_plots 放 IR 时域/频域图、可用 IR 总览、干湿波形；processed_audio 放共用增益的 WAV；verification 放有限片段的数值比较。目录随可用输入生成。合成回归测试只用临时文件。
4. 图 1–8 在 assets/diagrams，图 9–10 在 assets/ppt_figures。文件名前两位对应图号。优先插 SVG，兼容性不足时用同名 PNG。所有图都可从源码修改后重画。

## 当前验证与交付边界
- A 的理论延迟 8.7464 ms，采样后 8.75 ms；B 为 150 ms 的课堂放大示范。两个实验均保存输入、反射、叠加输出、卷积输出、IR 图、波形和误差对照。
- 种子固定的独立时频域测试，输出 1973 点，最大绝对差约 2.49e-14。以随包 JSON 为准。
- 正式语音、两处拍手、现场照片、四场景听感及空间结论待补；两份公开 WAV 需从已定位条目获取。按 04 各页状态替换素材。
