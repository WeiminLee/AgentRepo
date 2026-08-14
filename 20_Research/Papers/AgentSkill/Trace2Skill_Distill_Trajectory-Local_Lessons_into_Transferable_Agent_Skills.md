---
date: "2026-07-30"
paper_id: "arXiv:2603.25158"
title: "Trace2Skill: Distill Trajectory-Local Lessons into Transferable Agent Skills"
authors: "Ni et al. (Qwen Applications)"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - L2-Skill进化
  - Trace2Skill
  - Trajectory-Distillation
  - SKILL-md
quality_score: "8.5/10"
created: "2026-07-30"
updated: "2026-07-30"
status: analyzed
---

# Trace2Skill: Distill Trajectory-Local Lessons into Transferable Agent Skills

## 核心信息

- **论文ID**：arXiv:2603.25158
- **作者**：Ni et al.
- **机构**：Qwen Applications（阿里）
- **链接**：[arXiv](https://arxiv.org/abs/2603.25158) | [代码](https://github.com/Qwen-Applications/Trace2Skill)

> 📄 **来源**：本笔记基于 **arXiv 源码包**（`sections_v2/method.tex`、`appendix.tex`）逐节精读，非摘要推断。
>
> ⚠️ **重名警告**：另有一篇同名论文 **arXiv:2605.21810**（Trace2Skill: Verifier-Guided Skill Evolution for Long-Context EDA Agents），是**完全不同的工作**。Rutgers 技能进化综述引用的是本篇（2603.25158）。

---

## 一句话

**不切轨迹**——把每条完整轨迹交给一个分析员产出**一条 patch**（对 SKILL.md 的修改建议），再把成百条 patch **层级式合并**成一份无冲突的技能文档。

---

## 为什么它在 trace→skill 里是个异类

主流做法都在问「**一条轨迹该在哪里下刀**」，切出子目标段、Thought 串、动作段……

**Trace2Skill 不下刀。** 它的抽取单元不是轨迹的片段，而是**一条 patch**——即「读完这条轨迹后，我建议把技能文档改成什么样」。

| | 别人 | Trace2Skill |
|---|---|---|
| 抽取单元 | 轨迹的**一个片段** | 一条 **patch**（文档 diff） |
| 一条轨迹产出 | 可能多条候选技能 | **一条 patch** |
| 产物形态 | 可执行代码 / 伪工具 / 策略 | **SKILL.md 目录**（文档 + 附件） |
| 用的时候 | 检索取用 | **直接替换原技能，无需检索** |

---

## 形式化

技能是一个**人类可读的目录** $\mathcal{S}=(M,\mathcal{R})$：$M$ 是根 `SKILL.md`，$\mathcal{R}$ 是附属参考、脚本、资产。根文档存广泛适用的过程性知识，附属文件存确定性工具或低频细节。

设 $\pi_\theta$ 是使用技能 $\mathcal{S}$ 的固定 LLM agent，$\mathcal{P}(\mathcal{S};\pi_\theta,\mathcal{D})$ 是其在任务集 $\mathcal{D}$ 上的通过率。技能进化的目标是**不更新 $\theta$** 的前提下：

$$\mathcal{S}^* = \mathcal{E}(\mathcal{S}_0,\mathcal{D}_\text{evolve};\pi_\theta),\qquad \mathcal{P}(\mathcal{S}^*;\pi_\theta,\mathcal{D}_\text{test}) > \mathcal{P}(\mathcal{S}_0;\pi_\theta,\mathcal{D}_\text{test})$$

> 注意 $\mathcal{D}_\text{evolve}$ 与 $\mathcal{D}_\text{test}$ **不相交**——这一点在 L4「留出集」讨论里值得引用。

**两种起点**：`Skill deepening`（从人写的技能出发）/ `Skill creation`（从 LLM 凭参数知识草拟的弱初稿出发）。

---

![[截屏2026-08-07 16.08.43.png]]
## 三阶段

### Stage 1：轨迹生成

ReAct 式 harness。每个进化集任务用 $\mathcal{S}_0$ 跑一次，产出轨迹 $\tau_i$（含 query、推理/工具使用历史、最终输出、**二元正确性**）。语料按结果切成**失败集 $\mathcal{T}^-$ 与成功集 $\mathcal{T}^+$**。

### Stage 2：并行 patch 提议（本文的抽取阶段）

一群分析员**各自独立**从单条轨迹提 patch，形成 patch 池 $\mathcal{P}=\mathcal{P}^-\cup\mathcal{P}^+$。

**两类分析员是刻意不对称的**——这是本文最值得学的设计：

| | 成功分析员 $\mathcal{A}^+$ | 错误分析员 $\mathcal{A}^-$ |
|---|---|---|
| 工作方式 | **单遍**（single-pass） | **ReAct 循环** |
| 能做什么 | 识别可复用的行为模式 | 检查 trace 与工件、**对照 ground truth**、**验证候选修复方案**后才提 patch |
| 特殊规则 | — | **无法因果解释的失败直接排除** |

> 💡 原文明确说明这样做的理由：确保 $\mathcal{P}^-$ **建立在已验证的失败机制上，而不是只看日志的猜测**（"grounded in verified failure mechanisms rather than log-only guesses"）。

### Stage 3：patch 合并（本文的聚合阶段）

层级式合并，共 $L=\lceil \log_{B_\text{merge}} \vert\mathcal{P}\vert \rceil$ 层，每层把至多 $B_\text{merge}$ 条 patch 合成一条：

$$p^{(\ell+1)} = \mathcal{M}\left(\pi_\theta,\; \mathcal{S}_0,\; \{p_1^{(\ell)}, \ldots, p_{B_\text{merge}}^{(\ell)}\}\right)$$

合并算子 $\mathcal{M}$ 负责**去重、解冲突、保留不重叠的洞见**。

**判同依据（归纳泛化）**——这是回答「凭什么算同一件事」的关键：

> 因为每条 patch 只来自**一条**轨迹，**跨独立 patch 反复出现的编辑，就是任务系统性属性的证据，而非一次性修补**。$\mathcal{M}$ 被指示**偏好高频模式、丢弃特异性编辑**。

> ⚠️ **成色要说准**：这是**写在 prompt 里的偏好**（附录原文 "Prevalent pattern bias… treat this recurrence as evidence of a *systematic* property"），**不是硬计数阈值**。网上流传的「只保留出现 ≥2 次的编辑」来自**社区复现版**（Hert4/trace2skill），非原论文。

**应用时的确定性护栏**：最终 $p^*$ 转成 diff 式编辑后应用，会**拒绝改不存在的文件、扣下行号冲突、校验更新后的技能格式**。合并 prompt 还要求**编辑必须行级独立**（不得有两处编辑指向重叠行）。

> 💡 **一个工程亮点**：$\pi_\theta$ 同时充当轨迹生成器、分析员、合并算子——**不需要外部 teacher/evolution 模型**。

---

## 实验结果

**主基准**：SpreadsheetBench-Verified，400 样本切成 **200 进化 / 200 留出**，三个随机种子平均。另报告完整 SpreadsheetBench 的 Soft/Hard 分数，以及 OOD 迁移到 WikiTableQuestions 与 HiTab。

**最亮眼的数字**：

> 从 **Qwen3.5-35B** 轨迹进化出的技能，让 **Qwen3.5-122B** agent 在 WikiTableQuestions 上提升最高 **+57.65pp**。

**跨模型族**：Gemma-4-31B-it 与 GPT-5.5-high 既能从自己的轨迹自我改进，**也能直接用 Qwen3.5 写出来的技能**受益。

**分析员消融**：`+Error` 与 `+Success` 都有帮助，**`+Combined` 通常增益最大**；数学域上 **`+Error` 是最稳定的信号**，能在 122B 与 35B 之间干净迁移。

**SoP 集中度**（323 条 patch 的分析）：最高频的四条 SoP 分别被 **55.1% / 54.8% / 42.7% / 16.4%** 的 patch 引用。最高频那条是「每次写公式后跑 `recalc.py` 并用 `data_only=True` 重开确认」——**该 run 中最常见的单一错误模式**。

**对比基线**：优于**顺序式技能编辑**（有顺序依赖偏置）与 **ReasoningBank 式检索记忆**（知识碎片化）。

---

## 局限性

1. **产物绑定文档形态**：产出是 SKILL.md 的 diff，只适用于「技能 = 可读文档」这一形态；不产出可执行单元。
2. **必须有起点 $\mathcal{S}_0$**：无论 deepening 还是 creation，都需要先有一份技能（人写或 LLM 草拟），不是从零归纳。
3. **合并全程由 LLM 承担**：「高频优先」是 prompt 偏好而非可验证的计数机制，合并质量受主干模型能力约束。
4. **主基准偏单一**：主实验集中在 spreadsheet 域，数学与 VQA 为补充验证。

---

## 对宣讲材料的价值

**它补上了另外四篇的两个共同盲区**：

| 盲区 | 其余四篇 | Trace2Skill |
|---|---|---|
| 只吃成功轨迹 | SkillDisCo/推理原语/EvoSOP 都只用成功 | **成功 + 失败双通道**，且失败侧更严格 |
| 抽取单元必须是轨迹片段 | 都在「切」 | **不切，抽的是 patch** |

**与 MSCE 的对照最有讲头**：两者用的是**同一条逻辑**——「独立证据的重复出现才算规律」，但落点不同：

- **MSCE**：要求同一签名桶中凑齐来自 $n_{\min}$ 个**不同 episode** 的证据（**硬计数**）
- **Trace2Skill**：要求跨独立 **patch** 反复出现（**prompt 偏好**）

---

## 相关笔记

- [[Agent_Skill_Evaluation_and_Evolution_Frameworks_and_Benchmarks|技能进化综述]] — 把本文归入 Trajectory Distillation 范式
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 同为跨轨迹聚合，但切片段、判据是覆盖率
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — 同为「独立证据」逻辑，但用硬计数 $n_{\min}$
- [[From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]] — 同为「合并 + 淘汰」，但靠执行结果淘汰
- [[Agent自进化-演讲稿]] — 宣讲材料，本文用于 L2 的 Segment/Aggregate 两表

> [!tip] 关键启示
> 「抽取」不一定意味着「切」。把整条轨迹读成**一条修改建议**，再靠**跨独立建议的重复**来筛出系统性规律——这条路绕开了「子目标边界怎么定」这个所有切分法都绕不开的难题。

> [!warning] 注意事项
> - 与 arXiv:2605.21810 同名但完全不同
> - 「高频优先」是 prompt 偏好，**不是** ≥2 次的硬阈值（该说法来自社区复现版）
> - 产物是文档 diff，不是可执行技能
