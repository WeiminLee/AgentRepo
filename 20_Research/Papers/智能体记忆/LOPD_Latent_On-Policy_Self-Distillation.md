---
date: "2026-08-18"
paper_id: "arXiv:2608.13040"
title: "Latent On-Policy Self-Distillation"
aliases: [LOPD]
authors: "Guibin Zhang, Jiayang Lyu, Ran Sun, Xinlei Yu, Haoyu Zhao, Qibing Ren, Shuicheng Yan"
institution: "新加坡国立大学（NUS）、北京邮电大学、上海交通大学"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - self-distillation
  - on-policy
  - latent-context
  - privileged-information
  - reinforcement-learning
  - memory-internalization
  - agentic-reasoning
  - 特权上下文
  - 潜在表示蒸馏
quality_score: "8.6/10"
pdf_path: "2608.13040.pdf"
created: "2026-08-18"
updated: "2026-08-18"
status: analyzed
---

# Latent On-Policy Self-Distillation

## 基础信息
- **论文ID**：arXiv:2608.13040
- **作者**：Guibin Zhang, Jiayang Lyu, Ran Sun, Xinlei Yu, Haoyu Zhao, Qibing Ren, Shuicheng Yan
- **机构**：新加坡国立大学（NUS）、北京邮电大学、上海交通大学
- **发布时间**：2026-08-13
- **会议/期刊**：arXiv (cs.LG, cs.CL)，按 ICLR 2026 投稿格式
- **链接**：[arXiv](https://arxiv.org/abs/2608.13040) | [GitHub](https://github.com/bingreeky/LOPD) | [本地PDF](2608.13040.pdf)
- **已发布模型**：[Qwen3-8B-LOPD](https://huggingface.co/liunanfu1992/Qwen3-8B-LOPD) | [OLMo-3-7B-Think-LOPD](https://huggingface.co/liunanfu1992/OLMo-3-7B-Think-LOPD)

## 摘要

### 英文摘要
Enabling agents to learn from experience and internalize it into their policy has become a central problem in self-evolving AI. On-policy self-distillation (OPSD) offers an effective pathway by using a privileged self-teacher to provide dense supervision on the student's own trajectories; however, existing methods still rely heavily on designer-specified privileged artifacts (e.g., answers, feedback, skills, or trajectories), limiting the end-to-end learnability and scalability required for continual self-improvement. In this work, we introduce Latent On-Policy Self-Distillation (LOPD), which, rather than proposing another hand-crafted OPSD variant with a newly prescribed form of privileged context, makes the teacher's privileged context itself learnable end-to-end from experience. Technically, LOPD retrieves relevant experiences and composes them into continuous latent tokens that condition a self-teacher, while the student generates trajectories from the task and interaction history and receives dense token-level supervision at every visited prefix. We further introduce a privileged-margin objective to stabilize and regulate the learning of latent context. Empirically, LOPD demonstrates (I) strong performance, outperforming RLVR and representative OPSD methods including OPSD, SDPO, and Skill-SD across both agentic tool use and code generation; and (II) high learning efficiency, surpassing GRPO and Skill-SD with less than 30% of their rollout budget. Ablation studies further provide direct evidence that making privileged context learnable is necessary for realizing these gains. Together, these results position LOPD as a step toward a more scalable and self-directed paradigm for agent evolution.

### 中文翻译
让 agent 从经验中学习并将其内化进策略，已成为自进化 AI 的核心问题。**在线策略自蒸馏（OPSD）**通过用特权 self-teacher 在学生的自身轨迹上提供密集监督，提供了一条有效路径；然而，现有方法仍严重依赖**设计者指定的特权工件**（如答案、反馈、技能或轨迹），限制了持续自改进所需的端到端可学习性与可扩展性。本文提出 **Latent On-Policy Self-Distillation（LOPD）**：不再提出另一种手工设计的 OPSD 变体、给定一种新形式的特权上下文，而是让**教师的特权上下文本身端到端地从经验中可学习**。技术上，LOPD 检索相关经验并把它们组合成**连续 latent tokens** 来条件化 self-teacher；学生从任务与交互历史生成轨迹，并在每个访问过的 prefix 上接收密集 token 级监督。作者进一步提出 **privileged-margin（特权裕度）目标**来稳定与调节 latent 上下文的学习。实验上，LOPD 展示（I）强性能：在 agentic 工具使用与代码生成上超越 RLVR 和代表性 OPSD 方法（OPSD、SDPO、Skill-SD）；（II）高学习效率：以不到 GRPO 与 Skill-SD **30% 的 rollout 预算**超越它们。消融实验直接证明：让特权上下文可学习是获得这些增益的必要条件。

## 1. 解决什么问题？

### 背景
多轮 agent（工具使用、代码生成、长程任务）的核心难题是"如何从经验中学习"。一个自然的答案是：给学生展示过往成功轨迹、纠错反馈或专家示范，再训练它把这些行为内化。在线策略蒸馏（OPD）把这条直觉变成主流的后训练范式：学生先采样自己的轨迹，教师再在学生**实际访问过的状态**上提供密集的 token 级监督。相比 offline imitation，OPD 消除了训练与推理的分布失配；相比纯结果 RL（RLVR），它把稀疏的 episode 级结果转成细粒度的分布信号。

OPSD（on-policy **self**-distillation）更进一步：不再依赖外部更强教师，而是**从同一模型的两个上下文视角**实例化教师与学生——学生只看任务与交互历史，教师额外看到**特权信息**（已验证的推理轨迹、最终答案、环境反馈或成功的历史 rollout）。特权上下文让教师分布比学生更"知情人"，从而在不查询外部模型的情况下提供密集反馈。因此 OPSD 的中心问题就从"哪个教师够强？"变成了"**该给 self-teacher 什么样的特权上下文？**"

### 问题是什么
现有 OPSD 方法（OPSD/SDPO/Skill-SD 等）的特权上下文都是**设计者规则预先决定的离散工件**：一个 oracle 答案、一段文本反思、一条成功 rollout、一份检索文档或一个技能总结。论文指出这些"substrate（基底）"在不完美上有一个更根本的问题：

1. **信息格式被设计者锁定**。上下文一经指定为答案/反馈/技能/轨迹，蒸馏就被限制在设计师选择的格式里，而不是让教师去学"当前学生轨迹到底哪些过往经验有用、该怎么编码它们"。
2. **没有一种手工上下文普适最优**。论文实验给出证据：SDPO 在 Qwen3-4B 上把 BFCL-v3 从 22.88 拖到 15.75、LiveCodeBench 从 45.61 拖到 38.78；OPSD 的同一个 oracle trace 在 BFCL-v3 长上下文中涨 7 分、却在整体 BFCL-v3 和 LiveCodeBench 上低于 vanilla。同一格式在一种 regime 有用、在另一种就稀疏/错配/过度指令化。
3. **端到端可学习性与可扩展性缺失**。持续自改进要求系统自己决定"哪些经验该保留、如何编码"，而不是每换一个场景就再手写一个新工件。

论文形式化的研究问题（Research Question，正文用 insightbox 高亮）：

> **特权上下文本身能否端到端地从经验中学习**，让 self-teacher（而不是设计者指定的规则）决定要保留哪些经验知识、以及如何把经验编码为密集的在线策略监督？

## 2. 用了什么方法？

### 核心思想
LOPD 把 OPSD 的特权上下文从"手工文本工件"重铸为"**端到端可学习的连续 latent substrate**"：从经验库检索出的成功轨迹经一个可微的 composer（冻结骨干 + LoRA 编码器 + QFormer 压缩器）压成少量连续 latent tokens，作为 self-teacher 的额外上下文；学生在自己访问的每个 prefix 上做 reverse-KL 蒸馏。同一训练既改进学生、也教会 composer"保留经验的哪些方面、如何组织成有效的教师监督"。用 **privileged-margin 约束**（要求教师无论何时都保持对学生的可验证 log 概率优势）防止教师坍缩到学生。训练结束后**只保留学生**——推理时不需要经验库、检索器、composer 或 latent 上下文。

一句话：**不是再换一种特权工件，而是把"特权上下文"本身变成训练目标的一部分——经验怎么被压缩、怎么支持监督，全部通过梯度学出来，学完就内化进参数。**

### 方法架构

范式对比（Figure 1）——从固定到可学习的特权上下文：

![[2608.13040_lopd-intro-paradigms_page1.png|800]]

> 图1：现有 OPSD 方法把教师条件化在设计师指定的答案/技能/轨迹上；LOPD 从过往经验**学习 latent 上下文**，并把它的密集监督蒸馏进同一个 on-policy 学生。insights/tips 表示可兼容的经验来源，LOPD 只用轨迹这一最小基底来实例化。

整体框架（Figure 2）：

![[2608.13040_lopd_framework_final_page1.png|800]]

> 图2：LOPD 总览。学生从任务与交互历史生成 on-policy 轨迹；固定骨干的教师用"检索经验压缩出的 latent 上下文"重新评估相同的 prefix，再把 top-M 加尾部桶的分布用 reverse-KL 蒸馏给学生。推理时只部署学生，无检索、无 composer、无 latent 上下文。

工作流：

```mermaid
graph LR
    A[经验库 B<br/>仅成功轨迹 任务+动作结果] -->|检索 top-J<br/>Qwen3-Embedding-8B + FAISS| B[当前任务 x 的检索集 E]
    B -->|Enc_ψ 冻结骨干+LoRA| C[每条的隐藏状态 H_j]
    C -->|Comp_χ QFormer 8层共享参数| D[latent tokens E_j<br/>K=32 tokens/条, 共 J×K=96]
    D -->|注入占位符位置| E[教师 π_θ̄<br/>冻结骨干]
    E -->|对每个学生 prefix 重打分| F[top-M=20+尾部桶 分布]
    F -->|reverse-KL 蒸馏| G[学生 π_θ<br/>仅任务+历史]
    G -->|on-policy 轨迹| H[轨迹 τ + 验证奖励 r]
    H -->|成功轨迹回写经验库| A
    E -->|privileged-margin Δ 约束| D
```

### 数学公式（Markdown LaTeX）

**问题设定**（固定特权上下文版 OPSD）：
$$\boldsymbol{c}_{\mathrm{fix}}=\Phi_{\mathrm{fix}}(x,\mathcal{E}),\qquad \pi_\theta^{T}(\cdot\mid \boldsymbol{s}_t,\boldsymbol{c}_{\mathrm{fix}})=\pi_\theta(\cdot\mid [\boldsymbol{s}_t;\boldsymbol{c}_{\mathrm{fix}}])$$

$$\mathcal{L}_{\mathrm{OPSD}}(\theta)=\mathbb{E}_{\boldsymbol{\tau}\sim\pi_\theta^{S}}\left[\sum_{t=1}^{|\boldsymbol{\tau}|}\sum_{n=1}^{L_t}D\!\left(\operatorname{sg}\!\left[\pi_\theta^{T}(\cdot\mid \boldsymbol{s}_t,\boldsymbol{c}_{\mathrm{fix}},a_{t,<n})\right]\;\middle\|\;\pi_\theta^{S}(\cdot\mid \boldsymbol{s}_t,a_{t,<n})\right)\right]$$

**可学习上下文**（把 $\Phi_{\mathrm{fix}}$ 参数化为 composer $\Phi_\phi$）：
$$\boldsymbol{c}_{\phi}=\Phi_\phi(x,\mathcal{E})=\langle e_1\rangle\oplus\langle e_2\rangle\oplus\cdots\oplus\langle e_K\rangle$$

**经验编码与压缩**（每条经验 $m_j$）：
$$\mathbf{H}_j=\operatorname{Enc}_{\psi}(x,m_j)\in \mathbb{R}^{T_j\times d},\qquad \mathbf{E}_j=\operatorname{Comp}_{\chi}(\mathbf{H}_j;\mathbf{Q}_{\chi})=[\langle e_{j,1}\rangle,\ldots,\langle e_{j,K}\rangle]\in \mathbb{R}^{K\times d}$$

教师条件化（固定骨干 $\bar\theta$ 上把 latent tokens 当普通上下文位置）：
$$\boldsymbol{c}_{\phi}(x,\mathcal{E})=\bigoplus_{j=1}^{J}(\langle e_{j,1}\rangle\oplus\cdots\oplus\langle e_{j,K}\rangle),\qquad \pi_{\bar{\theta},\phi}^{T}(\cdot\mid \boldsymbol{s},\boldsymbol{c}_{\phi})=\pi_{\bar{\theta}}(\cdot\mid [\boldsymbol{s};\boldsymbol{c}_{\phi}])$$

关键点：$\bar\theta$ 冻结、$\phi$ 可训练——教师前向激活保留在计算图中，$\boldsymbol{p}^T_{t,n}$ 对 $\phi$ 可微，蒸馏梯度经冻结网络流回 latent 输入（同 prefix-tuning 机制）。

**蒸馏损失**（top-M+尾部桶，reverse KL）：
$$\mathcal{L}_{\mathrm{distill}}(\theta,\phi)=\mathbb{E}_{x\sim\mathcal{D}}\mathbb{E}_{\boldsymbol{\tau}\sim\pi_\theta^{S}(\cdot\mid x)}\left[\frac{\sum_{t=1}^{|\boldsymbol{\tau}|}\sum_{n=1}^{L_t}\omega_{t,n}\,D_{\mathrm{KL}}\!\left(\tilde{\boldsymbol{p}}^{S}_{t,n}\middle\|\tilde{\boldsymbol{p}}^{T}_{t,n}\right)}{\sum_{t=1}^{|\boldsymbol{\tau}|}\sum_{n=1}^{L_t}\omega_{t,n}}\right]$$

**Privileged-Margin 约束**（核心创新）。per-token 特权：$\delta_{t,n}(\phi)=\log\pi^{T}_{\bar{\theta},\phi}(a_{t,n}\mid \boldsymbol{s}_t,\boldsymbol{c}_{\phi},a_{t,<n})-\operatorname{sg}\!\left[\log\pi^{S}_{\theta}(a_{t,n}\mid \boldsymbol{s}_t,a_{t,<n})\right]$——只需一个 gather，无额外前向。用轨迹级验证信号 $A(\boldsymbol{\tau})=2r(\boldsymbol{\tau})-1\in[-1,1]$ 加权：
$$\Delta(\phi)=\mathbb{E}_{\boldsymbol{\tau}}\!\left[\frac{\sum_{t,n}\omega_{t,n}\,A(\boldsymbol{\tau})\,\delta_{t,n}(\phi)}{\sum_{t,n}\omega_{t,n}}\right]$$

完整目标（min-max，对偶变量 $\beta$ 更新 $\beta\leftarrow[\beta+\eta_\beta(m-\Delta(\phi))]_+$）：
$$\min_{\theta,\phi}\;\max_{\beta\ge 0}\;\;\mathcal{L}_{\mathrm{distill}}(\theta,\phi)\;+\;\beta\!\left(m-\Delta(\phi)\right)+\;\lambda\left\|\boldsymbol{c}_{\phi}-\operatorname{sg}\!\left[\boldsymbol{c}_{\phi_0}\right]\right\|_2^2$$

**冷启动初始化**（composer 先用成功轨迹 SFT，骨干冻结，如 prefix-tuning）：
$$\mathcal{L}_{\mathrm{init}}(\phi)=-\mathbb{E}_{(x,\boldsymbol{y}^\star)\sim\mathcal{D}_{\mathrm{exp}},\;\mathcal{E}=\operatorname{Ret}(x)}\!\left[\log\pi_{\bar{\theta}}\!\left(\boldsymbol{y}^\star\mid\boldsymbol{s},\boldsymbol{c}_\phi(x,\mathcal{E})\right)\right]$$

### 关键创新
1. **特权上下文可学习化（Context Re-formulation，核心洞见）** — 不再另造一种特权工件，而是把问题上升到 substrate 层面：用什么信息格式监督学生，由可微 composer 通过梯度决定。OPSD 家族的中心问题正式从"which privileged artifact?"变为"can privileged context itself be learned?"。这是对 OPSD 范式的层级性改造——此前所有变体（OPSD 答案、SDPO 同组成功兄弟、Skill-SD 技能、SDFT 示范）都是在"换更好的文本工件"这个平面内打转。
2. **privileged-margin 目标（核心创新，防坍缩的机制保证）** — 单靠蒸馏损失，无约束 composer 只需把 $\boldsymbol{p}^T$ 拉向 $\boldsymbol{p}^S$ 就能最小化损失，得到无信息上下文而不提升学生。LOPD 用 min-max 对偶：要求教师对学生采样 token 保持可验证的 log 概率优势 $\Delta(\phi)\ge m$，且优势用轨迹结果 $A(\tau)$ 加权（成功轨迹上的优势被鼓励、失败轨迹上的被抑制）；若 composer 退化为无信息上下文，$\pi^T\to\pi^S\Rightarrow \Delta\to0<m$，对偶惩罚被激活，**结构性地排除平凡解**。配合 latent 空间锚定项 $\lambda\|\boldsymbol{c}_\phi-\operatorname{sg}[\boldsymbol{c}_{\phi_0}]\|^2$（$\lambda=0.2$）限制从冷启动漂移。
3. **最小经验基底 + 检索压缩管线** — 故意用最简单的经验源：经验库只存**成功** rollout 的"任务描述 + 紧凑动作-结果轨迹"（省略冗长观察）；检索用现成 dense retriever（Qwen3-Embedding-8B，FAISS 精确内积）取 top-3。论文明确说这不是贡献本身——更富的技能/代码库/可学习检索器都能无缝接入——而是要证明"直接用最小处理的轨迹就能学出有用的特权上下文"，无需手工规则。
4. **推理零依赖的内化路径** — 训练完只保留 student：无经验库、无检索、无 composer、无 latent context。行为分析证实蒸馏出的学生继承了 latent 上下文诱导的交互模式（更少每步工具调用、更短首步、更少重复调用），说明程序性指导被**写进权重**而非推理时借用上下文。

## 3. 实验怎么设计的？

### 数据集
- **训练（agentic tool use）**：EnvScaler-derived tool-interactive 语料，2,349 个任务（保险/物流/电商/医疗等多轮 API 交互）；奖励为 $[0,1]$ 连续分（子任务完成比例）。
- **训练（coding）**：TACO 子集（DeepCoder），约 7K 个已验证 Python 问题；奖励为二进制（全部测试通过为 1）。
- 骨干：Qwen3-4B、Qwen3-8B、Olmo3-7B，三族模型两个域。
- 经验库严格只用训练 split 的成功 rollout，评估任务/轨迹/结果一律不入库。

### 基线方法
- **Vanilla**：未适配骨干。
- **GRPO**：结果奖励 RL 基线（每组 $G{=}4$ 条 rollout，group-normalized advantage + PPO-clip）。
- **SDFT**：示范条件蒸馏（教师为 EMA 影子，特权上下文是文本示范）。
- **OPSD**：特权自蒸馏，教师看完整 oracle 轨迹（文本，forward KL）。
- **SDPO**：反馈条件自蒸馏，教师是同组成功兄弟样本（reverse KL top-K + 尾部桶）。
- **Skill-SD**：技能条件自蒸馏，UCB1 从技能库选技能注入教师。
- 对照覆盖 "答案/轨迹 / 反馈 / 示范 / 技能" 五种手工特权格式，正好是 LOPD 声称要摆脱的那一族。

### 评估指标
- **EnvScaler**：200 个 held-out 任务的完成成功率（0–100）。
- **BFCL-v3**：4×200 子集（base / missing-function / missing-parameter / long-context），函数调用模式。
- **ACEBench**：50 任务（20 multi-step + 30 multi-turn），用户模拟器驱动，M-Step/M-Turn/Avg。
- **LiveCodeBench**：pass@1，v5（279 题）+ v6（131 题）。
- **EvalPlus**：HumanEval+（164）+ MBPP+（378）pass@1。

### 主要结果

**Tool-use 结果（Table 1，0–100 越高越好）**：

| 骨干 | 方法 | EnvScaler | BFCL-v3 Avg | ACEBench Avg |
|------|------|------|------|------|
| Qwen3-4B | Vanilla | 48.6 | 22.88 | 50.6 |
| | GRPO | 61.8 | 25.25 | 56.0 |
| | Skill-SD | 59.1 | 24.63 | 56.0 |
| | OPSD | 51.2 | 25.13 | 48.6 |
| | SDPO | 50.6 | 15.75 | 38.0 |
| | SDFT | 50.3 | 21.75 | 50.0 |
| | **LOPD** | **63.7** | **27.38** | **60.6** |
| Qwen3-8B | Vanilla | 49.2 | 28.38 | 54.6 |
| | GRPO | 57.3 | 29.00 | 58.0 |
| | Skill-SD | 60.2 | 27.38 | 56.0 |
| | OPSD | 52.0 | 25.75 | 52.7 |
| | SDPO | 55.3 | 25.00 | 52.0 |
| | SDFT | 56.2 | 26.88 | 54.7 |
| | **LOPD** | **66.4** | **29.88** | **62.7** |

**Code 结果（Table 2，pass@1 %）**：

| 骨干 | 方法 | LiveCodeBench Avg | EvalPlus Avg |
|------|------|------|------|
| Qwen3-4B | Vanilla | 45.61 | 78.79 |
| | GRPO | 48.29 | 79.34 |
| | Skill-SD | 47.32 | 79.70 |
| | OPSD | 40.24 | 79.33 |
| | SDPO | 38.78 | 77.86 |
| | SDFT | 47.07 | 80.07 |
| | **LOPD** | **48.78** | **81.36** |
| Olmo3-7B | Vanilla | 46.34 | 75.28 |
| | GRPO | 48.29 | 77.67 |
| | Skill-SD | 47.80 | 76.75 |
| | OPSD | 44.39 | 76.75 |
| | SDPO | 47.80 | 77.49 |
| | SDFT | 46.58 | 77.86 |
| | **LOPD** | **50.98** | **78.41** |

关键发现：
- **10/10 骨干-基准组合全最优**：LOPD 在所有十个聚合比较中取得最佳。Qwen3-8B 上 EnvScaler 66.4（vs 最强基线 60.2）、ACEBench 62.7（vs 58.0），Qwen3-4B 上相对最强竞争者 EnvScaler +1.9、BFCL +2.13、ACEBench +4.6；Olmo3-7B 的 LiveCodeBench 超最强替代 2.69 点。
- **手工特权上下文绝不普适**：SDPO 在 Qwen3-4B 上把 BFCL-v3 从 22.88 拉到 15.75、LiveCodeBench 从 45.61 拉到 38.78；OPSD 在 BFCL-v3 长上下文涨 7 分却在整体 BFCL/LiveCodeBench 低于 vanilla——同一格式跨 regime 效果翻转。这直接支持 LOPD 的反对手工工件的论点。
- **可学习上下文重要**：LOPD 在全部十个聚合设置里都保持在 vanilla 之上（增益从 BFCL-v3 +1.50 到 EnvScaler +17.2），且一致胜过量产上下文基线（Qwen3-8B EnvScaler 超 OPSD/SDFT/Skill-SD 各 14.4/10.2/6.2）。

## 4. 消融实验与结论

### 消融设计
围绕"联合优化是否真带来更好的特权上下文，还是只是加了可训练参数"这一核心主张拆解：
- **联合优化效果**：冻结 composer（$\phi_0$）vs 不同 margin $m$ 的联合优化变体，评估去掉检索/composer/latent 后的纯学生，隔离上下文学习向策略的迁移。

联合优化消融（Figure 4，EnvScaler 各 margin 下的效果）：

![[2608.13040_joint_optimization_bars_page1.png|600]]

> 图4：联合优化效果。冻结 composer（$\phi_0$）得 0.573；去掉 margin（$m{=}0$）降到 0.551；$m\ge 0.02$ 起超过冻结基线，$m{=}0.05$ 达最高 0.637。margin 约束是联合优化带来增益的必要条件。

EnvScaler 训练动态（Figure 5，1,600 次 rollout 内的均奖曲线）：

![[2608.13040_envscaler_training_curve_page1.png|600]]

> 图5：训练动态。LOPD 在 320 次 rollout 即超 0.61、576 代到 0.637 后稳定在 0.63–0.64；GRPO 与 Skill-SD 缓升到 0.611/0.588——以不到它们 30% 的 rollout 预算达超越。

敏感性分析（Figure 6，latent 容量与检索条数）：

![[2608.13040_sensitivity_analysis_page1.png|800]]

> 图6：敏感性。左：latent token 容量——8/16 tokens 时 EnvScaler 停在 ~0.56，32 tokens 陡升到 0.637，64/128 无一致增益（容量瓶颈）。右：检索条数——$n_{\mathrm{ret}}{=}3$ 时 EnvScaler 0.637 最优，更多检索无单调增益。虚线为默认设置。

Latent 解码 case study（Figure 7，代表性 latent 解码示例）：

![[2608.13040_latent_decode_case_study_page1.png|800]]

> 图7：latent 解码。每行把当前任务与结构相关的 rank-2 检索配对，展示 32 个 latent tokens 的 LM-head 投影（有/无任务条件）。投影保持碎片化、混合多语与代码 token，不逐字复现检索过程——分布式 latent 表示。
- **训练动态与样本效率**：固定 1,600-generation 预算对比 LOPD/GRPO/Skill-SD 的奖励曲线。
- **敏感性**：latent 容量 $K\in\{8,16,32,64,128\}$；训练时检索条数 $n_{\mathrm{ret}}\in\{1,\dots,10\}$。
- **行为内化**：Vanilla vs Base+Composer（未适配骨干 + latent 条件）vs LOPD 学生的细粒度交互指标。

### 关键结论

1. **联合优化是增益来源，privileged-margin 不可或缺（核心结论）**。冻结 composer 得 0.573；去掉 margin（$m{=}0$）学生掉到 0.551（无约束蒸馏梯度反而劣化 latent 上下文）；弱 margin（$m\le 0.01$）挡不住退化；$m\ge 0.02$ 起超过冻结基线，在 $m{=}0.05$ 达 0.637、$m{=}0.10$ 为 0.626。**没有 margin，把教师拉向学生是比学更有信息量的表示更省力的路线**——min-max 约束结构性排除平凡解。

2. **样本效率远超 RL/前代 OPSD**。LOPD 在 320 generations 即超 0.61 均奖，576 代到 0.637，之后稳定在 0.63–0.64 区间（排除了"只是训练更短"的解释）；GRPO 与 Skill-SD 缓升到 0.611/0.588。以不到 GRPO/Skill-SD **30% 的 rollout 预算**超越它们——latent 教师从每条访问过的轨迹提取更稠密的学习信号。

3. **latent 容量存在阈值效应**。EnvScaler 在每条经验 8/16 tokens 时停在 ~0.56，32 tokens 陡升到 0.637，64/128 无一致增益——K=32 是逃出低容量 regime 的最小设置（压缩瓶颈具有真实的信息容量需求）。检索条数 $n_{\mathrm{ret}}{=}3$ 最优（1 条 0.605 → 3 条 0.637），更多不单调增益。

4. **内化有行为证据**。LOPD 学生 vs vanilla：环境步数 17.04 vs 11.12（更多），但每步工具调用 1.11 vs 3.50（更少）、首步长度 -37.5%（6,210 vs 9,937）、重复工具调用 8.89→5.25、每工具调用奖励 0.038→0.050——从"一口气发一堆试探调用"转向"顺序执行计划"。latent 条件 base 模型与最终学生呈现同一模式：**教师的程序性指导被写进权重，特权上下文移走后依然以稳定的行为改变存续**。

5. **latent 表示是分布的、不可逐字解读**。case study 将 LM head 投影到 32 个 latent tokens：agentic 例当前任务与检索轨迹共享 add–update–change–withdraw 操作 schema，coding 例 Josephus 递推与目标问题的循环消除结构匹配；但投影是碎片化的多语+代码 token 混合，不复制检索解——分布式 latent 表示，功能上教师确实在用（通过性能验证），但不可解码成可读过程，也非拷贝。

## 5. 借鉴价值

### 对该领域的贡献
1. **把 OPSD 的中心问题从"哪个工件"推进到"能不能学"**。LOPD 不声称再发明一种特权格式，而是证明特权上下文本身可以作为可微计算端到端优化——经验该保留什么、如何编码，由训练目标决定而非设计者启发式。这对"持续自改进的规模化"是个方向性主张：不能靠日益复杂的人工经验格式堆叠。
2. **privileged-margin 目标作为通用防坍缩机制**。在"蒸馏梯度可学上下文"的场景里，min-max 对偶 + 结果加权优势 + latent 锚定给出结构性的保证（平凡解被排除、教师优势与可验证结果绑定）。这套机制可迁移到任何"learnable teacher conditioning"的后续工作。
3. **原始轨迹是最小可用基底**。证明不依赖手工技能/答案，仅"检索成功轨迹 → 压缩成 latent → 蒸馏"就足以跨两个域三族模型取得 10/10 最优——为"经验表示应针对其所要改进的策略做端到端优化"提供了实证。
4. **工程可落地**：SGLang/vLLM 上的占位符注入（placeholder + embedding replacement）、等价性验证、LoRA 双用隔离（编码时开、生成时关），是 latent-context 训练从"HF 原型"走向生产推理引擎的可复用实践。

### 横向对比
- 相比 **OPSD / SDPO / Skill-SD**（手工特权工件家族）：LOPD 不只是换上下文，而是把上下文变成梯度可调的连续表示。前者的"格式切换"在论文里被证明有 regime 翻转（同格式一域涨一域跌），LOPD 用可学习表示规避了预设格式风险。
- 相比 **GRPO/RLVR**（纯结果 RL）：LOPD 用密集 token 级监督覆盖结果级稀疏信号，且样本效率高出数倍。
- 相比 **latent computation 家族**（latent reasoning / latent memory）：LOPD 是 latent 计算的新角色——latent 状态不是推理时增强（如感知机/长思考），也不是推理时记忆（如 MemGen/TokMemo/FlashMem），而是**训练时才存在的可学习特权上下文**，学生永不见它；最接近 latent memory 但用途不同。
- 相比 **Experience Compression Spectrum**（见下节）：LOPD 是自蒸馏轴上的"压缩级可学习化"，朝谱系的 missing diagonal（非预设压缩级/表示）踏出具体一步。

### 局限性
- **经验源仍是最简基底且检索器外置**：只用"成功轨迹 + 任务"做入库、离线 Qwen3-Embedding-8B 做检索；更富的技能库/可学习检索被论文声明为可接入但未实现——"可学习"目前严格限定在压缩/编码端，选择哪些经验仍是固定检索。
- **教师骨干冻结**：fixed-reference teacher 的学生演化 drіft 后信号是否过时（对应 Seed 的自进化主张）未讨论；教师是冷启动时初始化、之后不再动。
- **领域覆盖**：实证限于 agentic tool use + 单轮代码生成；未含长程多回合复杂环境、多模态、持续在线流式场景。
- **可解释性弱**：latent tokens 是分布式碎片表示，无法提供人类可读的"技能/规则"审计（对比 SkillTrace 等需要可读性的治理诉求）。
- **评估子集规模有限**：ACEBench 仅 50 题、BFCL-v3 每子集 200，部分聚合差异（如 Qwen3-4B 代码 avg +0.49）幅度不大。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — 自进化 on-policy 蒸馏（hindsight 自然语言技能）
- [[UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation|UCOB]] — 信用感知双向自蒸馏（按状态价值差选教师方向）
- [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|SKALD]] — 抽象技能卡作为特权信号（数学 RLVR）
- [[PMD_Procedural_Memory_Distillation|PMD]] — 程序性记忆蒸馏（三级文本记忆）
- [[Experience_Compression_Spectrum_Unifying_Memory_Skills_and_Rules|Experience Compression Spectrum]] — 经验压缩谱系（理论坐标系）

### 对比分析

**（1）特权上下文的形式：可学习 latent tokens vs 手写特权信号**

这是 LOPD 与整个 OPSD 谱系的分水岭。下表从"特权基底/上下文从哪来、是什么"这一维度横向拆解：

| 对比维度 | 本文 (LOPD) | Seed | UCOB | SKALD | PMD |
|----------|------------|------|------|-------|-----|
| 特权/基底形式 | **连续 latent tokens**（经验→检索→LoRA+QFormer 压缩→96 tokens） | 自然语言 **hindsight 技能**（策略自身同步分析轨迹产出） | 技能条件 vs 无技能的**双上下文视角**（技能库外置） | **抽象技能卡**（离线更大模型 Qwen3-14B 提取筛选的文本） | **三级文本记忆**（experience/insight/behavior） |
| 上下文是否端到端可学习 | **是（可微 composer，蒸馏梯度流回 latent）** | 否（技能是文本产物，作者用外部分析器/SFT 习得） | 否（技能库文本检索） | 否（技能卡离线固定） | 否（文本记忆在线累积但非可微） |
| 教师如何防"无信息" | **privileged-margin min-max 约束**（Δ≥m，失败轨迹加权抑制） | 置信门 g=σ(β·Δ) 门控 OPD（只强化教师认可 token） | 同 anchor-state 回报差选**双向**教师方向（高回报视角当教师） | 退火倾斜交叉熵（低学生似然 token 降权）+ 经验门控（正优势才激活） | 共进化（策略更新记忆、记忆塑造监督）；冻结任一侧掉 10%+ |
| 检索/经验源 | 成功轨迹库（Qwen3-Embedding-8B + FAISS top-3） | 当前策略在线轨迹（自进化闭环） | 双级技能库（任务级+状态级）+ UCB 效用检索 | 离线技能卡库（17,384→11,382 卡，93.1% 题覆盖） | 三级在线记忆库 + 稠密检索 top-K |
| 推理依赖 | **零（无库/无检索/无 latent）** | 零（技能内化） | 保留外置双级技能库 | 零（技能进权重） | 零（memory-free） |

**核心差异一句话**：Seed/UCOB/SKALD/PMD 都是"换或选一种**文本/离散**特权信号"，LOPD 是"让特权信号本身成为**可微参数**，由蒸馏目标决定它的内容与形式"。其中 SKALD 最接近 LOPD 的动机（都用抽象中间物而非完整解当教师条件），但 SKALD 的技能卡仍由离线更大模型以文本形式构建并在训练中固定；LOPD 的 latent 上下文在训练时随学生轨迹分布持续被梯度重塑。

**（2）privileged-margin 目标与采样效率（<30% rollout budget vs GRPO/Skill-SD）**

- Seed 用门控 OPD（$g=\sigma(\beta_{opd}\Delta)$ 只在教师认可 token 上强化），LOPD 用 min-max 对偶的**硬约束**（$\Delta\ge m$，不满足则 β 惩罚激活）：两者都防"教师迎合学生"，但 Seed 是软门控、LOPD 是带理论排除语义的对偶约束且把结果奖励直接加权进 Δ。
- UCOB 的"信用感知"用同 anchor-state 回报差当教师方向信号，本质是**离散路由**（哪边回报高谁当教师）；LOPD 的 margin 是**连续约束**（teacher 必须保持多少优势），且监督方向固定（latent→student），不做双向。
- 采样效率硬指标：LOPD 在 <30% 的 rollout 预算下超 GRPO 与 Skill-SD（320 generations 即 0.61+，576 代 0.637 封顶稳定）；对比 SKALD 在"GRPO 零方差组（63–68% 训练组无组相对信号）"提供密集监督的互补表述——两篇都针对"纯结果信号失效处"给密集信号，LOPD 的证据是训练曲线早分离、SKALD 的证据是"仅零方差组蒸馏恢复 84.7% 增益"。
- 从信用分配视角看家族谱系：GRPO（组相对结果）→ SDPO（同组反馈）→ OPSD（完整解）/ Skill-SD（技能条件）→ UCOB（局部回报选教师）→ Seed/SKALD（门控/倾斜+技能特权）→ **LOPD（特权表示本身可学习 + 结果加权优势约束）**。LOPD 在"监督信号越来越按结果/状态校准"这条线上走到"连表示一起学"。

**（3）LOPD 在自蒸馏谱系中的位置（对照 Experience_Compression_Spectrum）**

Experience Compression Spectrum 的核心洞见是：memory / skills / rules 是**同一压缩轴上不同压缩级**（L1 5–20x 情景记忆、L2 50–500x 程序化技能、L3 1000x+ 声明式规则），而所有被映射系统都固定在预设压缩级——"missing diagonal"（自适应跨级压缩，包括表示/级别的动态选择）无人实现。用这把坐标系看 LOPD：

| 谱系问题 | Experience Compression Spectrum 的诊断 | LOPD 的回答 |
|----------|--------------------------------------|------------|
| 压缩级由谁定 | 所有系统由设计者预设（L1/L2 文本格式） | **压缩表示由训练目标端到端决定**（可微 composer 学"保留什么、如何编码") |
| 表示载体 | 文本（memory 条目 / skill 文本 / rule 文本） | **连续 latent tokens**（96 tokens ≈ 远超文本压缩比的稠密表示） |
| 是否有 missing diagonal 的解法 | 只提出问题，无实现 | 给出具体机制：同一可微 substrate 可被梯度重定型，是"压缩级可学习化"的实例化 |
| 内化终点 | 谱系关注存储/检索端（推理时消耗上下文） | 蒸馏进参数，推理零上下文开销——压缩比趋于无限（"权重即记忆"） |
| 生命周期 | 谱系要求记忆/技能随经验治理 | LOPD 的经验库只进成功轨迹、推理不依赖库——治理负担转移到了"训练期压缩" |

**LOPD 在 OPSD 家族谱系中的准确位置**：

```
经验压缩谱系（Experience_Compression_Spectrum）
L0 原始轨迹 ── L1 情景记忆 ── L2 技能文本 ── L3 规则文本 ── [缺失: 自适应跨级]
                                  │
OPSD 家族（特权上下文的形式轴）    │
  固定离散工件: OPSD(答案/轨迹) → SDPO(同组反馈) → Skill-SD(技能) → SKALD(技能卡)
                                  │
  部分可学:    Seed(策略自进化产技能) / UCOB(按回报选教师方向) / PMD(三级记忆在线累积)
                                  │
  ════════════► LOPD: 特权表示本身可学习（latent substrate）+ 结果加权优势约束 ════════► 参数内化，推理零依赖
```

位置判断：LOPD 是"技能/记忆内化进参数"路线（与 Siri/Seed/UCOB/PMD 同为"训练时特权、推理免检索"阵营）中最激进的一支——前四者内化的是**内容**（技能文本进权重），LOPD 连**表示形态**一起学。同时它向 Experience Compression Spectrum 指出的 missing diagonal（压缩级/表示不再由设计者固定）迈出具体一步：虽然输出容量（K×J）仍固定，但"编码成什么"已交给梯度。保守地说，LOPD 是"missing diagonal"在 OPSD substrate 端的一个实例化尝试，尚未做到谱系要求的完整跨级动态（编码容量仍固定、检索器仍外置冷启动）。

**演进关系**：技能形成（trace→skill）→ 内化进参数（Siri → Seed/UCOB/PMD 文本内化 → **LOPD latent 内化**）→ 并行主线是外置技能库（SkillCenter/SkillTrace/双级库）。LOPD 处于"内化"主线的表示再学习端，与 SKALD（离线技能卡 + 倾斜交叉熵）构成"防教师坍缩"的两个独立技术方案（对偶 margin vs 退火倾斜+经验门控）。

**后续研究方向**：
1. 把 LOPD 的 latent substrate 与 Seed/UCOB 的"教师随策略自进化"结合——当前教师骨干冻结，可让 composer 与学生按轨迹分布共进化（两个 team 的防过时机制合并）。
2. 让检索端也可学习（可微检索 / 经验选择），补齐"learnable"两端，逼近 Experience Compression Spectrum 的全谱系动态压缩。
3. 把 privileged-margin 对偶约束移植到文本内化家族（Seed 门控、SKALD 倾斜）统一为"防教师迎合学生"的通用约束库。
4. latent 可解释性治理：与 SkillTrace 式溯源/审计结合，为分布式 latent 表示提供可读的证据链（目前无法回答"这个 token 代表什么经验"）。

## 我的评价

**8.6/10** — 一篇把 OPSD 的中心问题从"选哪个特权工件"提升到"特权表示能否端到端学习"的方法论文：以"检索+可微压缩=latent 特权上下文 + privileged-margin min-max 约束"实现 10/10 骨干-基准全最优、<30% rollout 预算超 GRPO/Skill-SD，消融直接证明联合优化与 margin 的必要性，行为分析给出内化证据。与 Seed/UCOB/PMD/Siri 同为"内化进参数"阵营里最激进的一支（表示也学）。扣分项：经验检索仍外置、教师骨干冻结、latent 不可解释、成熟度评估域偏窄。作为"I经验是学习得出的 substrate，而非设计者指定的工件"这一设计原则的实证，与 SKALD（退火倾斜防坍缩）和 UCOB（信用感知选教师）互为三方印证。

## 相关论文
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — 自进化 on-policy 蒸馏（文本 hindsight 技能），内化路线对照
- [[UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation|UCOB]] — 信用感知双向自蒸馏，教师方向选择对照
- [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|SKALD]] — 抽象技能卡特权信号 + 退火倾斜防坍缩，最接近的动机对照
- [[PMD_Procedural_Memory_Distillation|PMD]] — 三级程序性记忆蒸馏，记忆内化进参数
- [[Experience_Compression_Spectrum_Unifying_Memory_Skills_and_Rules|Experience Compression Spectrum]] — 经验压缩谱系（missing diagonal 理论坐标）
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化，同"技能进参数"结论

## 外部资源
- [论文链接](https://arxiv.org/abs/2608.13040)
- [GitHub](https://github.com/bingreeky/LOPD)
- [HuggingFace: Qwen3-8B-LOPD](https://huggingface.co/liunanfu1992/Qwen3-8B-LOPD) | [OLMo-3-7B-Think-LOPD](https://huggingface.co/liunanfu1992/OLMo-3-7B-Think-LOPD)