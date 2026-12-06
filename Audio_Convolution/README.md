# 声音卷积｜从 LTI 系统响应到真实语音的多空间卷积

**当前状态（2026-12-05）**：六个空间 × 三次拍手的初步分析已完成；新干声已经通过质量审查；四个实测空间卷积、室外单墙理想双路径对照、句尾与频域分析、FFT/直接卷积数值验证均已完成。详细数据以 `results/formal_convolution/manifest.json` 为准。

**阅读顺序（推荐）**：
1. **[11 基于 LTI 的课程设计总报告](docs/11_基于LTI的实测空间语音卷积课程设计总报告.md)**：项目主线、核心理论、实验方法、真实结果和 PPT 重组建议。
2. [08 干声质量审查](docs/08_干声质量审查.md) 与 [06 实测拍手初步分析](docs/06_实测拍手初步分析.md)：原始数据和质量证据。
3. [09 正式语音卷积实验报告](docs/09_正式语音卷积实验报告.md)：量化结果与局限。
4. [10 PPT 实验结果素材说明](docs/10_PPT实验结果素材说明.md)：真实图件和试听位置。

旧版 `docs/01` 与 `docs/04` 仍保留此前“单墙详细推导”的教学方案，存在“干声待补”等过时措辞；**准备正式汇报时优先使用 11 和 10 的 LTI 实验主线**，不要混用旧页状态。理论模拟 `results/theoretical_demo/B` 的 150 ms 和实测单墙约 156 ms 也不是一项实验。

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

## 正式实验复现

在项目目录使用 Python 3.10+，安装 `requirements.txt` 与 FFmpeg：

~~~powershell
python src/review_voice.py
python src/convolution_pipeline.py
python -m unittest discover -s tests -v
~~~

当前 `config.json` 是四实测场景的**正式配置**，旧配置在 `config.legacy.json`。正式音频位于 `results/formal_convolution/processed_audio/`，核位于 `results/formal_convolution/ir/`，七张正式结果图位于 `results/formal_convolution/figures/`。原始录音保存在 `实践/`，请勿覆盖。

## 注意边界

实测拍手仅作为近似 IR，四组核各自单位二范数归一化。报告给出的晚段、频带差异是**这份输入及所选核的模拟输出**，不是跨场地校准的绝对声压或实际房间还原精度；缺少对应场地的真实语音接收“真值”。实验已经验证同一输入和核下直接卷积与补零 FFT 卷积的数值一致，但不等于验证实测响应的物理准确度。

