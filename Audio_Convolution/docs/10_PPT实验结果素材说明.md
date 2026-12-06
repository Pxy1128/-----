# 正式实验素材在 16 页大纲中的位置

第 1 页先播放同一句话；第 10–12 页再把听到的差异与实测核对起来。正片保留 **03、05、07** 三张关键图，其余可按时间使用或放入备份。PNG 均为中文、180 dpi；图号与文件名对应。

| 页码 | 直接使用的文件 | 投影时要讲清的事 |
|---|---|---|
| 1 / 11 | [原声](../results/formal_convolution/processed_audio/dry.wav)、[走廊](../results/formal_convolution/processed_audio/corridor.wav)、[电梯间](../results/formal_convolution/processed_audio/elevator.wav) | 按同一设备音量依次播放。留意同一个停顿和末字，等尾部播放完再切换。 |
| 4–5 或备份 | [08 单墙 A/B 波形](../results/formal_convolution/figures/08_wall_AB.png)、[理想双路径 A](../results/formal_convolution/processed_audio/ideal.wav)、[实测单墙 B](../results/formal_convolution/processed_audio/wall.wav) | A 叠加 156 ms、0.244 倍副本。B 的晚段仍明显，拍手、设备和额外到达均可能贡献。 |
| 8 | [01 干声双声道、能量和时频图](../results/dry_speech_review/01_voice_review.png) | 原始有效语音约 0.89–3.80 s。右声道估计 SNR 45.1 dB，四组共用这一输入。 |
| 9 | [02 从三拍中截一拍](../results/formal_convolution/figures/02_single_clap.png) | 上图从三次中选第 1 拍，下图从独立 WAV 中保留首达与尾部。 |
| 10 | [03 四组近似 IR](../results/formal_convolution/figures/03_ir.png) | 沿同一横轴找分离回声、密集早期声团和长尾。四组核均为单位二范数。 |
| 11 | [04 原声与四个输出](../results/formal_convolution/figures/04_outputs.png)、[阶梯教室音频](../results/formal_convolution/processed_audio/classroom.wav) | 对齐发声位置，指出虚线对应末字收音。整句使用同一幅度刻度与播放增益。 |
| 12 | [05 句尾、停顿及能量](../results/formal_convolution/figures/05_tail.png) | 首选下方 RMS 曲线。收音后头 100 ms，电梯间和教室仅差 0.3 dB；200–400 ms 两者差 11.5 dB。回放同一末字验证观众能否辨认。 |
| 13 | [07 时域与 FFT 逐点误差](../results/formal_convolution/figures/07_verification.png) | 真实发声段 4096 点 × 每个完整实测核，最大绝对误差不超过 3.34×10⁻¹⁶。 |
| 13 备份 / 14 | [06 输入、核与输出的频域对照](../results/formal_convolution/figures/06_spectra.png) | 单墙输出在 100–500 Hz 频带减少 0.87 dB，在 500–2000 Hz 增加 5.69 dB。图示幅度，实际 FFT 相乘还保留相位。 |

第 14 页结论可直接引用「相同语音的句尾差异与核中迟到能量的分布相符」。幅度比较限于这份单位能量核实验；课上若播放四组录音，统一关闭播放器的响度自动匹配。完整读数、截窗和局限见 [正式实验报告](09_正式语音卷积实验报告.md)。
