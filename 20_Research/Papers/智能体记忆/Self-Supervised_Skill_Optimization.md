---
date: "2026-08-08"
paper_id: "arXiv:2607.28777"
title: "Self-Supervised Skill Optimization"
authors: "Siran Peng, Cuiyu Yang, Tianyu Fu, Tianshuo Zhang, Haoyuan Zhang, Weisong Zhao, Anyang Su, Minghui Wu, Huiying Li, Xiangyu Zhu, Chenxu Zhao, Zhen Lei"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Self-Supervised
  - Skill-Optimization
  - GT-free
  - Behavior-Evidence
  - Comparative-Learning
  - Skill-Refinement
  - LLM-Judge
quality_score: "7.9/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# Self-Supervised Skill Optimization (SSO)

## 基础信息
- **论文ID**：arXiv:2607.28777
- **作者**：Siran Peng, Cuiyu Yang, Tianyu Fu, Tianshuo Zhang, Haoyuan Zhang, Weisong Zhao, Anyang Su, Minghui Wu, Huiying Li, Xiangyu Zhu, Chenxu Zhao, Zhen Lei
- **机构**：中科院自动化所（MAIS/CASIA）、中国科学院大学、明略科技、吉林大学、中科院信工所、澳门科技大学
- **发布时间**：2026-07-30
- **会议/期刊**：AAAI 2027 投稿
- **链接**：[arXiv](https://arxiv.org/abs/2607.28777) | [PDF](https://arxiv.org/pdf/2607.28777)

## 摘要

### 英文摘要
Agent skills provide frozen large language model (LLM) agents with reusable procedural guidance, and recent work shows that such skills can be optimized with ground-truth (GT) feedback. Many applications, however, lack GT labels, task scores, rewards, or reliable task-specific evaluators. We therefore introduce Self-Supervised Skill Optimization (SSO), a comparative framework that learns a reusable skill from unlabeled task instances alone. At each step, SSO runs the current skill on an unlabeled batch, uses a subset of the resulting executions to generate complete skill probes, and runs the probes on the same batch. An LLM judge compares the resulting answers, trajectories, artifacts, or terminal states. A separate behavior extractor identifies behavioral differences without seeing the judge's decisions. SSO uses these decisions to aggregate evidence for and against the observed behaviors across instances. It then ranks the behaviors by the resulting evidence and renders a new complete skill from the highest-ranked behaviors. The update is accepted only if the new skill outperforms the current one on an unlabeled validation set. SSO outperforms existing GT-free prompt optimizers on both closed-ended and open-ended tasks. On closed-ended benchmarks, it approaches and sometimes exceeds the strongest GT-based skill optimizer without using any GT feedback.

### 中文翻译
智能体技能为冻结的 LLM agent 提供可复用程序性指导，近期工作表明这类技能可以用 ground-truth（GT）反馈优化。但很多应用没有 GT 标签、任务分数、奖励或可靠的任务特定评估器。本文提出**自监督技能优化（SSO）**——一个仅从无标签任务实例学习可复用技能的对比式框架。每一步，SSO 在当前技能上运行一个无标签批次，用其中部分执行结果生成完整技能探针（probe），再把探针跑在同一批次上。一个 LLM judge 比较得到的答案、轨迹、产物或终端状态；一个独立的**行为提取器**在不看 judge 决策的情况下识别行为差异。SSO 用这些决策跨实例聚合「支持/反对」某行为的证据，按证据强度排序行为，从最高分行为渲染出新的完整技能。只有新技能在无标签验证集上胜过当前技能才接受更新。SSO 在封闭式和开放式任务上都优于现有 GT-free 提示优化器；在封闭式基准上，它无需任何 GT 反馈即逼近、有时超越最强的基于 GT 的技能优化器。

## 1. 解决什么问题？

### 背景
技能优化（skill optimization）是近期的热点：SkillOpt 直接把技能文档当作冻结 agent 的「可训练状态」，用带评分回滚的有界编辑 + 验证集改进来优化。实验证明技能可以被跨模型、基准、执行 harness 优化。但它有个前提：**更新方向和接受决策都依赖 GT 反馈**（任务分数或任务特定评估器）。

### 问题是什么
GT 反馈在现实中经常不可得：
1. **开放式任务**没有参考答案；
2. **企业任务**只暴露源文档和执行轨迹；
3. **交互式/产物型任务**缺乏可靠的任务特定评估器。

而收集标签、构建评估器本身就会侵蚀「通过技能文档适配冻结 agent」的实践收益。所以要问：**能否仅从无标签任务实例优化一个可复用技能？** 这需要解决两个子问题：
- 无 GT 时如何产生「更新方向」信号？
- 无 GT 时如何决定「是否接受」更新？

现有 GT-free 提示优化器（SPO、PDO、UPA）用成对比较做候选级选择，但这是响应级偏好的自然处理；在需要扩展执行、工具调用、环境交互、产物操作的 agent 场景里，候选级选择不够——复杂技能执行暴露了可以跨候选、跨任务比较的**行为差异**，需要把比较的证据在**行为级**聚合，而不是只选候选。

## 2. 用了什么方法？

### 核心思想
SSO 把优化反馈从「GT」换成「无标签实例上可观察执行的两两比较」。核心是把「候选级选择」升级为「**行为级证据聚合**」：探针执行与锚点执行两两比较 → 行为提取器找出差异行为 → 聚类 → 用 judge 决策给每个行为聚合正/负证据 → 按证据排序 → 用最高分行为渲染新技能 → 无标签验证集接受门。

### 方法架构
![[2607.28777_main_pic_page1.png|800]]

> 图1：SSO 优化循环。当前技能和 K 个完整探针在同一无标签训练批上执行；LLM judge 产出锚定成对决策；行为提取器（不看决策）识别可观察差异；聚类器对等价描述分组；SSO 结合决策与行为激活来排序行为、渲染新技能，仅在验证批上胜过当前技能时接受。

### 关键创新
1. **GT-free 技能优化的问题形式化** — 首次把「无 GT 下优化冻结 agent 的可复用技能」定义为正式问题，明确禁止用 GT 生成、排序或接受更新。
2. **行为级证据聚合取代候选级选择** — 现有 GT-free 优化器在响应级/候选级操作；SSO 把两两比较的每个决定性差异归因到行为簇，用「证据质量 + 证据总量」排序，可组合不同探针支持的多个行为，渲染出**不必匹配任何单个探针**的新技能。
3. **分离 judge 与行为提取器** — 行为提取器不看 judge 决策，防止成对结果偏置「报告哪些差异、怎么描述」；judge 决策只用于给行为赋证据，保持证据归因的相对中立。
4. **无标签验证门** — 接受决策也用无 GT 的比较判断（新技能 vs 当前技能在验证批上的成对胜率），不依赖任何 GT。

### 数学公式（Markdown LaTeX）

**执行**（冻结 LLM 的执行函数，产出答案/轨迹/产物/终端状态）：
$$r=f_{\mathrm{exec}}(S,x)$$

**锚定成对判断**（+1 探针更优，-1 锚点更优，0 平局）：
$$y_{i}^{k}=f_{\mathrm{judge}}\!\left(x_i,r_i^{k},r_i^{o}\right)\in\{-1,0,+1\}$$

**行为记录**（描述 + 激活映射，1=存在 0=缺失 ⊥=不清）：
$$\mathcal{B}_i=\{(\beta_{ij},\alpha_{ij})\}_{j=1}^{J_i}=f_{\mathrm{beh}}\!\left(x_i,r_i^{o},\{r_i^{k}\}_{k=1}^{K}\right)$$

**激活差异**（行为在探针中出现为 +1、消失为 -1）：
$$d_{ic}^k=\alpha_{ic}(r_i^k)-\alpha_{ic}(r_i^o)\in\{-1,+1\}$$

**归一化证据归因**（每个决定性比较总影响为 1）：
$$e_{ic}^k=\frac{y_i^k d_{ic}^k}{|\mathcal{A}_i^k|}, \qquad \sum_{c\in\mathcal{A}_i^k}|e_{ic}^k|=1$$

**行为簇得分**（净方向 + 证据质量）：
$$Q_c=\sum_{i,k}e_{ic}^k,\quad E_c=\sum_{i,k}|e_{ic}^k|$$

**更新方向**：
$$\operatorname{intent}(c)=
\begin{cases}
\mathrm{encourage}, & Q_c>0,\\
\mathrm{suppress}, & Q_c<0,\\
\mathrm{neutral}, & Q_c=0.
\end{cases}$$

**无标签接受门**（候选赢多输少才接受）：
$$S_{t+1}=
\begin{cases}
\widetilde{S}_{t+1}, & W_t>L_t,\\
S_t, & \mathrm{otherwise}.
\end{cases}$$

## 3. 实验怎么设计的？

### 数据集
- **6 个封闭式基准**：SearchQA（检索QA）、SpreadsheetBench（表格产物操作）、OfficeQA（企业QA）、DocVQA（多模态文档QA）、LiveMathematicianBench（数学）、ALFWorld（具身决策）
- **3 个开放式任务**（来自 MT-Bench-101）：Context Memory (CM)、Content Rephrasing (CR)、Proactive Interaction (PI)
- **3 个冻结目标模型**：GPT-5.5、GPT-5.4-mini、Qwen3.5-4B；额外 GPT-5.5 在 Codex harness 下评估

### 基线方法
- **GT-based**：Human skill、Trace2Skill、TextGrad、GEPA、EvoSkill、SkillOpt
- **GT-free**：No skill、SPO、PDO（都适配成本文技能的优化）

### 评估指标
- 封闭式：hard accuracy（SearchQA/OfficeQA/DocVQA/LiveMath）、官方任务精度（SpreadsheetBench）、任务成功率（ALFWorld），未加权平均
- 开放式：LLM judge 两两胜率（>50 表示 SSO 更优）

### 主要结果

**封闭式（无 GT）**：

| 目标模型 | No skill | SPO | PDO | **SSO (GT-free)** | SkillOpt (GT-based) |
|---------|---------|-----|-----|-------|---------|
| GPT-5.5 | 58.8 | 69.4 | 68.7 | **79.2** | 82.3 |
| GPT-5.4-mini | 48.9 | 59.9 | 60.5 | **65.5** | 64.3 |
| Qwen3.5-4B | 38.6 | 47.6 | 46.0 | **52.8** | 57.9 |
| Codex/GPT-5.5 | 54.0 | -- | -- | **76.9** | 78.8 |

**关键发现**：
- **SSO 全面超越 GT-free 基线**：三个模型上比 SPO/PDO 高 4.8~9.8 分。
- **逼近甚至超越 GT-based 最强基线**：GPT-5.4-mini 上 SSO (65.5) 超过 SkillOpt (64.3)；GPT-5.5 上 79.2 vs 82.3 只差 3.1 分、Codex 上 76.9 vs 78.8 差 1.9 分——**不用任何 GT 就接近 GT 优化器**。
- **SpreadsheetBench 提升最大**：GPT-5.5 上 GT-free 里从 41.8(No skill)/43.9(SPO) 到 78.9，几乎追平 GT-based SkillOpt 的 80.7。
- **开放式**：MT-Bench-101 三任务上 SSO 对 SPO/PDO 的成对胜率均 >50。

## 4. 消融实验与结论

### 消融设计
- **证据归一化**：每个决定性比较总证据质量归一为 1，防止「涉及更多行为的比较」影响力更大。
- **行为提取器盲化**：不给 judge 决策，防止归因偏置。
- **零证据簇丢弃**：$Q_c=0$ 的行为簇直接丢弃，不参与渲染。
- **无标签验证门**：与 SkillOpt 的 GT 验证对照，验证「无 GT 接受门」的有效性。

### 关键结论
- **行为级聚合优于候选级选择**：SSO 可组合不同探针支持的行为渲染新技能，突破「只能选一个探针」的限制——这是其超越 SPO/PDO 的关键。
- **无 GT 也能逼近 GT**：封闭式基准上逼近/超越 SkillOpt 说明「比较式证据」在 agent 场景下能替代 GT 监督，只要把证据从响应级升级到行为级。
- **盲化行为提取器有效**：分开 judge 与 extractor 让行为归因更中立，避免「只看胜利者行为」的偏差。
- **开放式任务收益**：CM/CR/PI 三任务都偏好 SSO，说明无 GT 比较式优化在开放式多轮对话也成立。

## 5. 借鉴价值

### 对该领域的贡献
把「无 GT 技能优化」从概念变成可行方法：形式化问题、提供行为级证据聚合范式、用无标签接受门保证更新质量。对「没有 GT 标签/奖励/评估器的真实应用」提供了直接可用的技能优化路径，且不牺牲太多性能。

### 横向对比
- 与 **SkillOpt**：SkillOpt 是 GT-based 技能优化标杆，SSO 是它的 GT-free 对应物——SSO 用自己的行为级比较 + 无标签验证门复刻了 SkillOpt 的「有界编辑 + 验证接受」范式，代价是 1-3 分的差距。
- 与 **SPO/PDO**：这些是 GT-free 提示优化器，操作单位是完整候选；SSO 把单位降到「行为」，可组合跨探针证据，是本质升级。
- 与 **SKILL-KD**：SKILL-KD 用教师-学生轨迹对比（有教师监督）；SSO 用 LLM judge 两两比较（无 GT）。两者都强调「反馈内容决定技能质量」，但监督来源不同。
- 与 **Feedback Dynamics**：Feedback Dynamics 用受控实验证明「反馈组成决定进化结果」；SSO 是「无 GT 反馈怎么做」的工程答案，两者互补。

### 局限性
1. **LLM judge 依赖**：用 GPT-5.5 做 judge，judge 偏差/成本/可用性未充分讨论；成对比较对序敏感（作者提到做了序随机化缓解）。
2. **优化成本**：每步跑 K 探针 + 验证批，计算量大于单次蒸馏。
3. **未与更强 GT-free 方法充分对齐**：UPA 等新方法未纳入对比；SPO/PDO 结果是复现的。
4. **开放域实测有限**：MT-Bench-101 是较窄的开放集，领域覆盖有限。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]]（智能体记忆）— 失败驱动修订技能
- [[Skill_hone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]]（智能体记忆）— 持续技能进化的 harness
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|When Self-Evolution Backfires (VaG)]]（自进化智能体）— 准入治理
- [[SKILL-KD_Contrastive_Skill_Distillation_for_LLM_Agents|SKILL-KD]]（自进化智能体）— 对比式技能蒸馏

### 对比分析

| 对比维度 | 本文 (SSO) | SkillOpt 类（SkillRevise/SkillHone）| 差异分析 |
|----------|-----------|----------------|----------|
| 核心问题 | 无 GT 如何优化技能 | 有 GT/失败反馈如何修技能 | **发散**：SSO 解决反馈可获得性，SkillRevise 解决修订质量 |
| 监督来源 | LLM judge 两两比较（无 GT） | 失败轨迹/GT 分数 | **无监督 vs 有监督**：SSO 是 GT-free 路径 |
| 方法范式 | 行为证据聚合 + 无标签验证门 | 失败定位 + 验证接受 | **递进**：SSO 把验证门也做成无 GT |

| 对比维度 | 本文 (SSO) | SKILL-KD | 差异分析 |
|----------|-----------|----------|----------|
| 核心问题 | 无 GT 优化单一技能 | 教师-学生差距蒸馏 | **互补**：一个无监督自优化，一个有教师对比蒸馏 |
| 信号来源 | LLM judge 成对比较 | 教师轨迹对比 | **监督层级不同**：SSO 更省，SKILL-KD 更精确 |
| 操作单位 | 行为簇 | 技能补丁 | **对照**：都是「行为/补丁级」而非「候选级」 |

### 位置定位
- **本文在领域中的位置**：技能优化的「无监督」分支开拓者——在 SkillOpt 确立 GT-based 优化后，SSO 补上 GT-free 路径。
- **与已有论文的演进关系**：技能优化线从「GT-based（SkillOpt）」→「无 GT（SSO）」；从「候选级优化（SPO/PDO）」→「行为级证据聚合（SSO）」。
- **后续研究方向**：① SSO + SKILL-KD 结合——无 GT 场景用 SSO 优化、教师可得时切 SKILL-KD；② SSO 的 judge 换成更便宜模型、做 judge 偏差分析；③ 与 VaG 治理门组合成完整生命周期。

## 我的评价

**7.9/10** — 干净的 GT-free 技能优化范式，行为级证据聚合适配 agent 场景，无 GT 下逼近 GT-based 优化器是扎实的贡献。局限在 judge 依赖与优化成本，但补上了「无监督技能优化」这块空白。

## 相关论文
- [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]] — 相关：有监督修订，SSO 是 GT-free 对照
- [[SKILL-KD_Contrastive_Skill_Distillation_for_LLM_Agents|SKILL-KD]] — 互补：教师对比蒸馏
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|When Self-Evolution Backfires (VaG)]] — 互补：准入治理
- [[SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]] — 相关：持续进化 harness

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.28777)
- [PDF](https://arxiv.org/pdf/2607.28777)