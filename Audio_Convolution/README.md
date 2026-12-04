# 声音卷积｜从实测单墙回声到多空间卷积
建议先看 **docs/07_室外单墙课堂展示与互动.md**：用本组实际采集的室外单拍、约 156 ms 的可重复延迟声团，引出理想双路径冲激响应和卷积，并提供可现场提问的题目。再读 **docs/01_理论讲解稿.md** 的第 2–4 节与 **docs/04_PPT逐页制作大纲.md** 的 P3–P6。

2026-12-03 已采集六个场景的三次拍手，**docs/06_实测拍手初步分析.md** 记录实际测量，**results/field_claps/** 保存 18 份独立双声道 WAV、逐拍统计和 SVG 图。室外单墙首次片段 `results/field_claps/室外单面墙/clap1.wav` 可用于真实回声播放。**这不是已经完成的语音卷积**；正式统一干声尚待加入。旧版 `results/theoretical_demo/B` 中的 150 ms 声音仍是合成短音教学演示，不可称为实测 156 ms。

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

## 现场拍手分析与下一阶段

在项目目录运行 `node src/field_claps.mjs`（需要 Node 20+ 和 FFmpeg），可从 `实践/` 六段 M4A 复现逐拍截取、波形和统计。分析不修改原始 M4A。**暂时不要把三拍整段作为一个 IR 核**；正式卷积前仍需首达校正、合理截尾，并注明拍手只是 IR 的近似激励。两张现场照片属于车库和走廊，不能冒充室外单墙拍摄。

## 当前验证与交付边界
- A 的理论延迟 8.7464 ms，采样后 8.75 ms；B 为 150 ms 的课堂放大示范。两个实验均保存输入、反射、叠加输出、卷积输出、IR 图、波形和误差对照。
- 种子固定的独立时频域测试，输出 1973 点，最大绝对差约 2.49e-14。以随包 JSON 为准。
- 六个实测场景的拍手及两张现场照片已加入，独立片段分析已完成；**统一干声、正式语音卷积、听感结论仍待补**。原四场景卷积配置尚未自动接入六个新实测场景；两份公开 WAV 仍需获取。按 04 各页状态替换素材。
