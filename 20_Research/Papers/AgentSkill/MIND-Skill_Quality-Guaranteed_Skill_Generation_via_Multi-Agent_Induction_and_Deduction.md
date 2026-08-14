---
date: "2026-08-06"
paper_id: "arXiv:2605.08670"
title: "MIND-Skill: Quality-Guaranteed Skill Generation via Multi-Agent Induction and Deduction"
authors: "Yixuan Li, Mingshu Cai, Ziyang Xiao, Wanyuan Wang, Yanchen Deng, Bo An"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill-induction
  - skill-deduction
  - reconstruction-loss
  - TextGrad
  - trace-to-skill
  - quality-guarantee
quality_score: "8.9/10"
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# MIND-Skill: Quality-Guaranteed Skill Generation via Multi-Agent Induction and Deduction

## 基础信息
- **论文ID**：arXiv:2605.08670
- **作者**：Yixuan Li, Mingshu Cai, Ziyang Xiao, Wanyuan Wang, Yanchen Deng, Bo An
- **机构**：南洋理工大学、早稻田大学、浙江大学、东南大学（源码 `neurips_2026.tex` 提取）
- **发布时间**：2026-05-09
- **会议/期刊**：NeurIPS 2026 投稿模板（`neurips_2026.sty`）
- **链接**：[arXiv](https://arxiv.org/abs/2605.08670) | [PDF](https://arxiv.org/pdf/2605.08670)

## 摘要

### 英文摘要
Large language model (LLM) powered AI agents have emerged as a promising paradigm for autonomous problem-solving, yet they continue to struggle with complex, multi-step real-world tasks that demand domain-specific procedural knowledge. Reusable agent skills, which encapsulate successful problem-solving strategies, offer a natural remedy by enabling agents to build on prior experience. However, curating such skills has largely remained a manual endeavor, requiring human experts to distill rich domain knowledge into actionable guidelines. In this work, we present Multi-agent INduction and Deduction for Skills (MIND-Skill), a framework that automatically induces generalizable skills from successful trajectories with robust quality guarantees. MIND-Skill consists of an induction agent which is tasked to abstract reusable skills from successful trajectories, and a deduction agent which aims to reconstruct trajectories by following the induced skills. To guarantee the quality of the generated skills, we introduce a reconstruction loss that compares input and reconstructed trajectories, an outcome loss that enforces the correctness of the reconstructed trajectories, and a rubric loss that assesses the documentation quality and regularizes the abstraction level of the generated skills according to predefined criteria. These textual losses are jointly optimized with TextGrad, and the resulting skills are evaluated on held-out tasks unseen during optimization. Experiments on AppWorld and BFCL-v3 show that MIND-Skill consistently outperforms concurrent skill generation methods.

### 中文翻译
由 LLM 驱动的 AI 智能体已成为自主求解问题的一种很有前景的范式，但它们在需要领域特定过程性知识（procedural knowledge）的复杂、多步真实任务上仍会挣扎。可复用智能体技能把成功的求解策略封装起来，是天然解药。但**手工提炼技能**目前仍主要靠人——需要领域专家把丰富的领域知识蒸馏成可操作的指南。本文提出 **MIND-Skill（Multi-agent Induction and Deduction for Skills）**，一个自动从成功轨迹中归纳出可泛化、且带**稳健质量保障**的技能的框架。它由一个 **induction agent（归纳智能体）** 负责把成功轨迹抽象成可复用技能，和一个 **deduction agent（演绎智能体）** 负责按归纳出的技能**重构轨迹**。为保证技能质量，引入三种损失：**重构损失**（对比输入轨迹与重构轨迹）、**结果损失**（强制重构轨迹的正确性）、**rubric 损失**（按预定义标准评估文档质量并正则化抽象层级）。这些文本损失用 **TextGrad 联合优化**，生成的技能在优化时未见过的 held-out 任务上评估。在 AppWorld 和 BFCL-v3 上的实验表明，MIND-Skill 一致地优于同期技能生成方法。

## 1. 解决什么问题？

### 背景
给 LLM 智能体配"技能"（skill）——把一套任务怎么做、怎么调 API、怎么应对反馈写成 Markdown 说明文档，注入到推理里，不重训模型——是提升复杂任务表现的标准做法。但一个问题长期没解决：**技能总要人来写**。业界一直在探索怎么自动生成技能，大致有三条路：一句提示直接生成（zero-shot）、从成功执行轨迹蒸馏（trajectory distillation）、以及在部署中终身进化（lifelong evolving）。

### 问题是什么
现有自动生成方法有个共同硬伤——**没有质量保障（quality guarantees）**，具体三点：
1. **没有闭环验证**：很多方法直接从规范/轨迹/经验生成技能，却缺少一个"显式验证、纠正、精炼"的闭环——生成完就上线，错误没人管。
2. **文档质量被忽略**：技能本应是可在智能体、模型甚至人之间共享的便携制品，但现有方法几乎不评估生成文档是否符合技术写作标准（逻辑流畅性、故障排查指南、完整性）。
3. **蒸馏的保真度从未被验证**：把执行轨迹压缩成技能天然是有损的，可能导致**过度泛化（over-generalization）**——但没有任何机制保证技能忠实保留了源轨迹的关键部分（如边界情况处理、前置检查）。

本文的核心洞察是：**任务表现并不能忠实地反映技能质量**。一个好智能体可能无视破技能照样做对（靠自己的推理补上了），一个弱智能体可能拿了好技能照样做错——两种情况都会把"任务结果"这个信号污染成噪音。要验证技能质量，得构造一个**受控环境**，让技能成为唯一的自变量。

## 2. 用了什么方法？

### 核心思想
把"技能生成"做成一个**归纳-演绎闭环**：**induction agent** 把成功轨迹抽象成技能，然后一个**冻结的 deduction agent** 只凭这条技能 + 任务规范去实时环境里"重走一遍"源轨迹。因为 deduction agent 被冻结、且除了技能外没有任何其他策略指导，重构轨迹和源轨迹之间的任何偏差都能**干净地归因到技能本身**——这就绕开了"agent 推理能力会补偿/掩盖技能问题"的混淆。用三个文本损失评判这个闭环，再用 TextGrad 迭代优化 induction 的 prompt。

### 方法架构

![[2605.08670_overview.png|900]]]]

> 图1：MIND-Skill 总览。**induction agent** $\mathcal{A}_I$（可优化 prompt $\mathcal{P}_I$）把成功轨迹 $\tau$ 抽象成结构化技能文档 $s$；**deduction agent** $\mathcal{A}_D$（冻结 prompt $\mathcal{P}_D$）只凭 $s$ 与任务规范在实时环境重构轨迹 $\hat{\tau}$；三个文本损失（重构/结果/rubric）评估，TextGrad 优化 $\mathcal{P}_I$。

**形式化**：对每个任务-轨迹对 $(t,\tau)$，做**字典序最小化**，结果是更新 induction prompt $\mathcal{P}_I$：
$$\mathcal{P}_I^* = \arg\min_{\mathcal{P}_I}\;\bigl(\mathcal{L}_{\text{outcome}}(\hat{\tau},t),\, \mathcal{L}_{\text{recon}}(\tau,\hat{\tau},t),\, \mathcal{L}_{\text{rubric}}(s,t)\bigr)$$
约束：$s=\mathcal{A}_I(t,\tau;\mathcal{P}_I)$，$\hat{\tau}=\mathcal{A}_D(t,s;\mathcal{P}_D)$。最终技能 $s^*=\mathcal{A}_I(t,\tau;\mathcal{P}_I^*)$。$\mathcal{L}_{\text{outcome}}$ 是主目标，$\mathcal{L}_{\text{recon}}$ 与 $\mathcal{L}_{\text{rubric}}$ 依次作 tiebreaker。

### 关键创新
1. **受控重构解决"信用分配"混淆** — 冻结 deduction agent，让它只凭技能行动。一旦重构轨迹和源轨迹分叉，**原因明确**：技能里缺了这块过程性知识。这比"跑一遍任务看结果"更干净——排除了 agent 自身推理能力的干扰。这是 trace→skill 方向"质量无监督信号"痛点的直接解法。
2. **三段式抽象层级归纳偏置** — induction prompt 内嵌一个**taxonomy**，把候选内容分三类：① 可跨任务泛化但非平凡的过程约定（要保留）；② 从任务规范可推出的（要抑制）；③ 只有从轨迹才知的 ground-truth 泄漏（如具体 API 路径、库选择、硬编码阈值，要压制）。这直接对抗"过度泛化"与"记忆源轨迹"两个失败模式。
3. **三维文本损失 + TextGrad 闭环** — **重构损失**（LLM judge 评过程对齐，容忍变量名/步数差异、只看 API 序列与控制流）、**结果损失**（唯一 ground-truth 信号，实时执行纠运行时错误/静默 API 失败）、**rubric 损失**（五维：GT独立性/可操作性/可迁移性/完整性/简洁性，正则化抽象层级）。联合迭代优化，inducer 的 prompt 从 $\sim$530 长到 $\sim$2.0K token（TextGrad 自动插入领域规则与 Bad/Good 示例）。
4. **防泄漏的优化设计** — gradient LLM 只看重构轨迹 $\hat{\tau}$ 不看源轨迹 $\tau$（源信息只经重构反馈间接到达），并显式拒绝"把正确的字段名写进技能"这种让执行通过但摧毁 GT 独立性的捷径。rubric 的 GT-Independence 维度作为总分的门槛（gate）。

## 3. 实验怎么设计的？

### 数据集
- **AppWorld**：交互式编码智能体基准，9 个生活 App、457 个 API。从 90 个训练任务提技能，在 test-normal（168）与 test-challenge（417）评估。指标 **TGC**（Task Goal Completion，任务内全部单测通过比例）与 **SGC**（Scenario Goal Completion，场景内所有变体通过）。
- **BFCL-v3**：多轮函数调用基准，base multi-turn 类别 200 实例（50 训练 / 150 测试），指标 ACC。

### 基线方法
- **ReAct**：任务 prompt + 单个演示示例。
- **ICL**：输入多样任务演示，让模型推断格式与输出。
- **Skill-extract**：用与 MIND-Skill 相同的 induction agent 单次提取技能、无迭代优化——隔离"闭环优化"贡献的消融。
- **ACE**：终身进化方法，生成-反思-策展循环累积成整本 playbook（offline 模式，训练时有 GT 解）。
- **Trace2Skill**：并行分析 + 层级合并转轨迹为结构化技能。

推理模型统一为 Qwen3.5-122B-A10B；跨模型块用 GPT-5.4 生成技能、Qwen 推理。$Q{=}8$ 轮优化，测试时检索 $K{=}3$ 个技能注入。

### 评估指标
**TGC / SGC / ACC（平均分）**：下游任务成功率，越高越好。提取的技能在优化时未见过的 held-out 任务上评估。

### 主要结果
**Qwen3.5-122B-A10B 生成技能（推理 Qwen）**：

| 方法 | Normal TGC | Normal SGC | Chal TGC | Chal SGC | BFCL ACC | 平均 |
|------|-----------|-----------|----------|----------|----------|------|
| ReAct | 55.4 | 35.7 | 36.7 | 23.0 | 63.3 | 42.8 |
| ICL | 58.9 | 39.3 | 42.7 | 26.6 | 64.7 | 46.4 |
| Skill-extract | 63.7 | 46.4 | 45.1 | 30.9 | 68.7 | 51.0 |
| ACE | 65.5 | 55.4 | 51.1 | 34.5 | 74.0 | 56.1 |
| Trace2Skill | 67.3 | 55.4 | 46.8 | 33.1 | 72.7 | 55.1 |
| **MIND-Skill** | **71.4** | **55.4** | **51.8** | **39.6** | **77.3** | **59.1** |

- **全线领先**：MIND-Skill 是唯一同时领跑两个 AppWorld split 的方法；Challenge SGC 显著最强（39.6 vs ACE 34.5 / Trace2Skill 33.1），说明学到的是**场景级**过程模式而非任务级捷径。
- **闭环优化 > 单次归纳**：MIND-Skill 平均比 Skill-extract 高 8.1（Qwen inducer）/ 7.2（GPT inducer）。
- **弱模型可追平强模型**：Qwen inducer（59.1）≈ GPT-5.4 inducer（58.9）。案例揭示原因是**自训练对齐**——弱生成器写出的技能与推理模型同分布、同能力画像，解码自然；强模型"外语式"的精确标签反而稀释过程信号。
- GPT-5.4 生成块：MIND-Skill 平均 58.9 仍最优（Trace2Skill 56.6 / ACE 56.3），Normal TGC 70.8、BFCL 78.7 领先。

### 消融（AppWorld）
| 方法 | Normal TGC | Normal SGC | Chal TGC | Chal SGC |
|------|-----------|-----------|----------|----------|
| Skill-extract | 63.7 | 46.4 | 45.1 | 30.9 |
| w/o outcome | 68.5 | 55.4 | 48.0 | 34.5 |
| w/o reconstruction | 66.1 | 46.4 | 45.8 | 31.6 |
| w/o rubric | 64.3 | 46.4 | 46.5 | 31.6 |
| **MIND-Skill (full)** | **71.4** | **55.4** | **51.8** | **39.6** |

- **重构损失最关键**：去掉后 Challenge TGC 51.8→45.8，几乎抹平对 Skill-extract 的全部增益——没有源/重构对比，优化器缺细粒度过程反馈。
- **rubric 损失管泛化**：去掉后 Normal TGC 71.4→64.3——没有抽象正则化，优化器把实例细节泄漏进技能，碰巧帮了某些 challenge 任务但伤整体泛化。
- **结果损失最温和但不可省**：w/o outcome 已超 Trace2Skill（68.5/48.0），但结果损失专抓运行错误与静默 API 失败，让 full 版 Challenge TGC 到 51.8、SGC 到 39.6。
- **优化曲线**：头 3 轮增益最集中，outcome loss 3 轮内近零，recon/rubric 持续下降；难任务从后期轮次持续获益。
- **紧凑性**：MIND-Skill 检索 $K{=}3$ 技能，注入 token 仍比 ACE playbook / Trace2Skill 目录小 3-6 倍（rubric 罚冗余 boilerplate）。

## 4. 消融实验与结论

### 消融设计
逐项删掉三个损失（w/o outcome / w/o reconstruction / w/o rubric），加上 Skill-extract 作为"无闭环优化"参考，在 AppWorld 上对比。

### 关键结论
- **保真度（重构）与抽象度（rubric）是质量保障的两根支柱**：一个管"忠实保留源轨迹"，一个管"别泄漏实例细节"，缺一不可；结果损失只负责"对"。
- **受控重构确实解开了信用分配**：因为 deduction agent 冻结、只凭技能，重构偏差可归因到技能，这是本方法能当优化信号的前提——与 Skill-α 的 rollback reward、SigLeak 的成对对比殊途同归。
- **自训练对齐超过原始能力**：弱生成器追平强生成器，提示"谁写技能谁用"比"写得多好"更重要。
- **紧凑优先**：显式罚冗余让技能小而可操作，避免 ACE/Trace2Skill 那种把所有训练知识塞进单一巨物的做法。

## 5. 借鉴价值

### 对该领域的贡献
**为 trace→skill 蒸馏补上了"可验证质量约束"这一环**。此前从轨迹提炼技能（Trace2Skill、SkillX、D2Skill）从不验证蒸馏保真度，也不管文档质量；MIND-Skill 用"受控重构 + 三维文本损失 + TextGrad"给了技能一个可验证的质量闭环，直接回应"蒸馏是有损压缩、可能过度泛化"这一根本毛病。

### 横向对比
- **vs 结构派（SkillDisCo PFSM 子图）**：SkillDisCo 用控制流子图压缩技能库（110→5 条），MIND-Skill 用受控重构验证保真度——一个结构约束、一个行为验证，都落进"筛选/保真比生成更关键"的共识。
- **vs RL 编辑派（Skill-α rollback reward）**：Skill-α 用"锚定查询上原/编后技能对比"做监督，MIND-Skill 用"冻结 deduction 重构源轨迹"做监督——**同一个"成对对比"思想，一个用在编辑逐动作上，一个用在归纳文档上**。
- **vs 基线（ACE 整本 playbook、Trace2Skill 目录）**：两者把全部训练知识塞进单一巨物、不验证保真；MIND-Skill 紧凑 + 可验证 + 场景级泛化更好。
- **与 SigLeak 成对对比呼应**：SigLeak 用"技能开/关轨迹对比"做逆向推断，MIND-Skill 用"诱导/重构轨迹对比"做正向验证——同源思想的正反两用。

### 局限性
1. **依赖成功轨迹** — 重构损失需参考轨迹给信号，技能库覆盖面受限于"能拿到成功轨迹"的任务集（虽可用 GT 解脚本兜底）。
2. **重构 judge 是 LLM** — 重构/文档质量靠 LLM 判断，虽容忍过程等价，仍存在判断偏差。
3. **每任务 8 轮优化成本高** — 每训练任务都要跑实时环境 + 多轮迭代，规模化成本不小。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]（2026-07-27 深读，2606.26669）
- [[Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]]（2026-08-06 深读，2608.01678）
- [[SigLeak_Inferring_Proprietary_Skills_from_Execution_Trajectories|SigLeak]]（2026-08-06 深读，2607.25560）
- [[Trace2Skill_Distill_Trajectory-Local_Lessons|Trace2Skill]]（轨迹→可迁移技能）

### 对比分析

| 对比维度 | MIND-Skill（本文） | Skill-α | SkillDisCo | SigLeak | 差异分析 |
|----------|------------------|---------|------------|---------|---------|
| 核心问题 | 从成功轨迹归纳**可验证质量**的技能 | 从异构证据学**编辑**出好技能 | 从成功轨迹提炼可执行结构 | 从无标签轨迹**逆向重构**技能 | MIND-Skill 聚焦"质量怎么保证"，其余聚焦"怎么生成/表示/推断" |
| 方法范式 | induction-deduction 闭环 + TextGrad 三维文本损失 | RL 顺序编辑 + rollback reward | 蒸馏+编译（PFSM 启发式流水线） | 诊断探针 + 成对轨迹对比 | **两条互补路径**：MIND-Skill 用"受控重构"验证归纳，Skill-α 用"逐编辑回滚"学编辑，SkillDisCo 用结构，SigLeak 用成对对比 |
| 监督信号 | 重构/结果/rubric 三维文本损失 | rollback reward（验证器对比） | 成功轨迹 + 结构约束 | 无标签、无监督成对对比 | MIND-Skill 同时含 LLM 判断 + 环境执行双信号，监督最强 |
| 信用分配解法 | 冻结 deduction，重构偏差归因到技能 | 锚定查询上原/编后技能对比 | 结构抽象滤噪声 | 技能开/关轨迹对比滤干扰 | **四家解法同源**：都靠"成对/受控对比"隔离技能贡献 |
| 实验设计 | AppWorld + BFCL-v3，跨模型生成 | CL-Bench + SpreadsheetBench + tau2 | ALFWorld + WebArena | 5 场景 × 3 模型 × 3 框架 | MIND-Skill 引入 SGC 场景级指标与"弱模型追平强模型"分析 |
| 结论一致性 | 保真+抽象是质量关键，紧凑优于巨物 | 删除/合并/Noop 胜于纯累积 | 压缩结构优于碎片库 | 技能可被行为推断 | **互相印证**："筛选/验证/保真比一次性生成更关键"这一共识 |

### 位置定位
- **本文在领域中的位置**：**已有路线的改进者 + 可验证质量范式的代表**——在 trace→skill 的蒸馏线（Trace2Skill、SkillX）上，第一个用"受控归纳-演绎闭环"把质量做成可优化变量，与 SkillDisCo（结构）、Skill-α（RL 编辑）构成三足鼎立。
- **与已有论文的演进关系**：Trace2Skill（蒸馏）→ SkillDisCo（结构抽象）→ **MIND-Skill（质量验证）** 是蒸馏线的逐层加固；Skill-α（RL 编辑）与 SigLeak（反向推断）是相并行的两条支线。四篇共同落到"**成对/受控对比**"这一归因思想。
- **后续研究方向**：① 把 MIND-Skill 的 rubric 质量约束嫁接到 Skill-α 的 RL 编辑上，构造"既学编辑又有可验证质量"的混合框架；② 用 Skill-α 的 rollback reward 替换 MIND-Skill 的 LLM 重构 judge，减少判断偏差；③ 用 SigLeak 逆向验证 MIND-Skill 产出的技能是否也被行为侧信道暴露。

## 我的评价

**8.9/10** — 用"冻结 deduction 的受控重构 + TextGrad 三维文本损失"系统解决了 trace→skill 的保真度与文档质量无保障问题，与 Skill-α / SkillDisCo / SigLeak 共享"成对对比归因"思想，是质量约束范式的代表。局限在依赖成功轨迹、重构/文档靠 LLM 判断、逐任务优化成本高。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 对比：结构抽象 vs 行为验证保真，同属 trace→skill
- [[Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]] — 对比：TextGrad 受控重构 vs RL 逐编辑回滚，共享"成对对比"归因
- [[SigLeak_Inferring_Proprietary_Skills_from_Execution_Trajectories|SigLeak]] — 呼应：成对对比思想的正向验证 vs 反向推断
- [[Trace2Skill_Distill_Trajectory-Local_Lessons|Trace2Skill]] — 基线：蒸馏线的前作

## 外部资源
- [arXiv](https://arxiv.org/abs/2605.08670)
- [PDF](https://arxiv.org/pdf/2605.08670)