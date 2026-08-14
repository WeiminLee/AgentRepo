---
date: "2026-07-29"
paper_id: "2607.21461"
title: "AREX: Towards a Recursively Self-Improving Agent for Deep Research"
authors: "AREX Team (Beijing Academy of Artificial Intelligence, BAAI)"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Recursive-Self-Improvement
  - Deep-Research
  - Discovery-Verification-Asymmetry
  - Context-Update
  - Long-Horizon-RL
  - Key-Step
related_papers: []
quality_score: "8.2/10"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# AREX: Towards a Recursively Self-Improving Agent for Deep Research

## 核心信息
- **论文ID**：arXiv:2607.21461
- **作者**：AREX Team
- **机构**：北京智源人工智能研究院（BAAI）
- **发布时间**：2026-07-23（v2）
- **会议/期刊**：预印本（cs.AI）
- **链接**：[arXiv](https://arxiv.org/abs/2607.21461) | [PDF](https://arxiv.org/pdf/2607.21461) | [App](https://arex-research.com) | [模型](https://huggingface.co/collections/BAAI/arex)

## 摘要翻译

### 英文摘要
Deep research requires agents to find answers that jointly satisfy multiple constraints. Discovering such answers is costly, whereas verifying a candidate can often be decomposed into tractable constraint-wise checks. This discovery–verification asymmetry suggests that a research agent should do more than simply search longer: it should recursively improve its current answer by verifying intermediate results and using the partially verified state to guide subsequent refinement. We introduce AREX, a family of Recursively Self-Improving (RSI) deep research agents. … To sustain RSI over long horizons, AREX learns an autonomous context-update tool that compresses growing interaction history into a compact improvement state preserving verified evidence and unresolved constraints, without relying on an external model.

### 中文翻译
深度研究要求 agent 找到同时满足多个约束的答案。发现这样的答案代价高，而验证一个候选往往可分解为可处理的逐约束检查。这种**发现-验证不对称**表明：研究 agent 不应只是搜更久，而应通过验证中间结果、用部分验证状态引导后续精化来**递归地改进当前答案**。提出 **AREX**，一族递归自改进（RSI）深度研究 agent——在内层研究循环（收集证据、构造临时答案）与外层自改进循环（逐约束审计答案、定位未解决声明、发起定向后续研究）间交替。为在长时程维持 RSI，AREX 学习一个**自主上下文更新工具**，把增长的交互历史压缩为保留已验证证据与未解决约束的紧凑改进状态，不依赖外部模型。在已验证合成任务与高质量轨迹上经 agentic mid-training + 长时程 RL 训练；为缓解长时程学习的稀疏终末奖励，强调获取决定性证据或纠正错误研究方向的关键步。实例化 dense 4B 与 122B-A10B MoE 模型，在 BrowseComp/WideSearch/DeepSearchQA/HLE 等基准上大幅超同规模基线，与远大激活参数模型竞争。

### 核心要点提炼
- **研究背景**：深度研究答案须同时满足多耦合约束；现有系统靠延长单条搜索轨迹 + 更多推理，不保证系统进展（早期错误持续、耗尽方向被重访、部分有效候选被过早接受）。
- **研究动机**：发现-验证不对称——验证可分解为简单逐约束检查，且揭示哪些声明已支持/未解决/冲突；**验证可定义研究轮间的转移**。
- **核心方法**：双层 RSI——内层研究循环 + 外层自改进循环（置信度门控 Accept/Refine/Restart）+ 学习式自主上下文更新工具 + key-step 长时程 RL。
- **主要结果**：BrowseComp AREX-Base 82.5（超 Kimi-K2.6 83.2 同级、远超 Tongyi-DR 43.4）；HLE 52.4；WideSearch 82.0；多基准超同规模基线。
- **研究意义**：把验证从"终末过滤器"提升为"主动控制信号"，递归精化研究状态；为长时程 agent 记忆压缩与证据状态维护提供范式。

## 研究背景与动机

### 领域现状
- 深度研究难不仅在证据难定位，更在有效答案须同时满足多耦合约束：发现可行候选、整合分布且可能冲突的证据、验证每个条件被充分支持。
- 现有系统靠延长单条搜索轨迹 + 推理/工具/上下文（OpenAI、Jin、Wu 等）。更大推理时计算拓宽探索但不保证系统进展。

### 现有方法的局限性
- 早期错误可能持续，耗尽方向被重访，部分有效候选被过早接受。
- 现有工作用验证要么排序已完成候选轨迹，要么精化进行中轨迹内的决策——**未把验证用作研究轮间的转移**。
- 长时程上下文管理：固定启发式（按预设规则丢弃工具响应、固定 token 阈值触发摘要）把上下文管理当预算控制而非**研究状态维护**，导致重访无效候选、重发现旧结论、丢失后续精化所需信息。

### 研究动机
把临时答案转为部分验证状态，agent 可保留已建立进展、隔离剩余不确定性、构造更定向的下一研究问题。验证成为**主动控制信号**递归精化研究状态，而非搜索后终末过滤器。

## 研究问题

如何把多约束深度研究形式化为递归自改进过程，使部分验证解被递归转为更定向研究问题，并在长时程下维护紧凑可行动的研究状态？

## 方法概述

### 核心思想
双层递归：内层研究循环累积证据并外化临时答案 + 置信度；外层自改进循环用置信度门控决定 Accept/Refine/Restart，Refine 时保留可靠发现、定位剩余问题、转为定向目标 $q^{(k+1)}$。学习式 `update_context` 工具把轨迹压缩为保留已验证证据/未解决约束的改进状态。

### 方法框架

#### 整体架构：双层 RSI

![[method_recursive_page1.png|800]]

> 图2：AREX 递归自改进框架。内层研究循环维护研究状态并外化带支撑证据与置信度的临时答案；外层自改进循环基于置信度与轨迹评估决定 Accept/Refine/Restart。

#### 内层研究循环
递归轮 $k$ 步 $t$ 的交互轨迹：

$$h^{(k)}_t=\big\langle m^{(k)}_i, a^{(k)}_i, o^{(k)}_i \big\rangle_{i=1}^{t}$$

$(m,a,o)$ = 中间分析/研究动作/观测。研究策略：

$$(m^{(k)}_{t+1}, a^{(k)}_{t+1})=\pi_\theta(x, q^{(k)}, h^{(k)}_t),\quad o^{(k)}_{t+1}=\mathcal{T}(a^{(k)}_{t+1})$$

- 支持观测引导向剩余约束；矛盾观测使候选失效并转向替代；冲突时寻求更强权威/直接溯源/时间相关证据；无候选则扩大搜索/分解目标/重述查询。
- 终止时 `finish` 外化临时答案 + 证据 + 置信度 $s^{(k)}\in[0,100]$。

#### 自主上下文更新（核心长时程机制）
`update_context` 把累积轨迹压缩为刷新研究状态：

$$z^{(k)}_t=f_\theta(h^{(k)}_t)$$

保留：已验证发现 + 源标识、当前候选、未解决约束、有效性顾虑、被拒候选、下一步计划。移除：冗余观测、被取代结论、过时计划。更新后有效上下文：

$$\bar h^{(k)}_t=z^{(k)}_\tau\oplus\langle m,a,o\rangle_{i=\tau+1}^{t}$$

- 模型**自主决定何时调用**（解决子问题后/排除主候选后/调和冲突证据后/改变计划后）；可多次调用或不调用。
- 非通用摘要，而是**轨迹巩固 + 研究状态刷新**——长时程研究无需从完整历史重建进展，发现与未解约束可跨递归轮复用。

#### 结构化答案外化
内层终末输出 $r^{(k)}=F_\theta(\bar h^{(k)}_{T_k})=(y^{(k)}, E^{(k)}, s^{(k)})$：临时答案 $y$、支撑证据 $E$、置信度 $s$。`finish` 终止当前内层而非整个递归过程。

#### 外层自改进循环
轨迹评估：

$$g^{(k)}=G_\theta(x, r^{(k)}, \bar h^{(k)}_{T_k})=(v^{(k)}, P^{(k)}, I^{(k)}, q^{(k+1)})$$

$v$=是否可恢复，$P$=应保留信息，$I$=需进一步调查问题，$q^{(k+1)}$=下轮目标。决策规则：

$$d^{(k)}=\begin{cases}\text{Accept}, & s^{(k)}\ge\tau\\ \text{Refine}, & s^{(k)}<\tau\wedge v^{(k)}=1\\ \text{Restart}, & s^{(k)}<\tau\wedge v^{(k)}=0\end{cases}$$

- **Refine**：保留可靠发现 $P$、定位剩余问题 $I$、转为定向目标 $q^{(k+1)}$；下轮从刷新状态初始化 $h^{(k+1)}_0=\mathrm{Refresh}(\bar h^{(k)}_{T_k}, P^{(k)}, I^{(k)})$。
- **Restart**：轨迹太噪/误导/无信息，丢弃累积轨迹，$h^{(k+1)}_0=\mathrm{Init}(x)$。
- 有最大轮数上界；无答案达阈值则返回最高置信度已完成答案。

### 关键创新

1. **发现-验证不对称 → 验证作研究轮转移**——把验证从终末过滤器提升为主动控制信号，部分验证解递归转为更定向研究问题。
2. **学习式自主上下文更新工具**——非外部模型、非固定启发式，模型自主决定何时把轨迹巩固为保留证据/未解约束的改进状态。
3. **置信度门控 Accept/Refine/Restart + 轨迹可恢复性评估**——区分"有进展可精化"与"太噪需重启"。
4. **key-step 长时程 RL**——缓解稀疏终末奖励，强调获取决定性证据/纠正错误方向的关键步，集中重放于困难且信息丰富的中间决策。

## 实验结果

### 设置
- **Backbone**：AREX-Turbo = Qwen3.5-4B；AREX-Base = Qwen3.5-122B-A10B MoE。
- **训练**：已验证合成任务 + 教师轨迹质量控制 + 多阶段 agentic mid-training + 长时程 RL（key-step 强调）。
- **基准**：BrowseComp、WideSearch、DeepSearchQA、HLE、GAIA、xbench-2510 等。

### 主要结果（Figure 1）

| 基准 | AREX-Base | AREX-Turbo | 对比 |
|---|---|---|---|
| BrowseComp | 82.5 | 70.7 | Kimi-K2.6 83.2；Tongyi-DR 43.4 |
| GAIA | 85.4 | 81.6 | Miro-H1 88.5；Gemini-3.1 80.6 |
| DeepSearchQA | 89.9 | 78.5 | Gemini-3.1 93.3；GPT-5.4 88.5 |
| WideSearch | 82.0 | 68.5 | Kimi-K2.6 80.8；GPT-5.4 77.5 |
| HLE | 52.4 | 40.6 | GLM-5 50.4；Qwen-397B 48.3 |
| xbench-2510 | 71.0 | 57.0 | DeepSeek-Pro 80.0；Miro-1.7 62.0 |

- AREX-Base 在 BrowseComp/WideSearch/HLE 上领先或并列同级；与远大激活参数模型竞争。
- AREX-Turbo（4B dense）在多基准超同规模基线。

### 实验结果图

![[arex_benchmark_results_paper_page1.png|700]]

> 图1：AREX 基准性能。AREX-Base/AREX-Turbo 在深度研究/宽搜索/推理/工具使用基准上相对同规模基线的一致增益。

![[confidence_histograms_page1.png|500]]

> 图：置信度直方图——答案级置信度作为外层循环的证据接地信念状态紧凑摘要。

![[key_step_loss_page1.png|500]]

> 图：key-step 强调对长研究轨迹信用分配的作用——关键步（获取决定性证据/纠正错误方向）的损失与奖励。

## 深度分析

### 研究价值评估

#### 理论贡献
- **发现-验证不对称 → 验证作轮间转移**：把多约束深度研究形式化为 RSI，验证从过滤器升级为控制信号。
- **学习式上下文更新**：把上下文管理从预算控制重构为研究状态维护，模型自主决定何时巩固。
- **key-step 长时程 RL**：缓解稀疏终末奖励的信用分配难题。

#### 实际应用价值
- 深度研究 agent（多源证据整合、多跳推理、学术文献综合）。
- 长时程 agent 的证据状态维护与记忆压缩范式可迁移。

#### 领域影响
- 短期：为深度研究 benchmark 提供强基线（BrowseComp/WideSearch/HLE）。
- 中期：验证作控制信号的 RSI 范式可迁移到其他"可分解验证"任务。
- 长期：长时程 agent 记忆压缩 + 证据状态维护是智能体记忆研究方向。

### 方法优势详解
1. **验证驱动定向续作**：不搜更久，而用部分验证状态构造定向下一研究问题。
2. **Refine/Restart 区分**：轨迹可恢复性评估避免在噪声轨迹上死磕，也避免丢弃有用进展。
3. **自主上下文更新**：模型自主决定何时巩固，保留证据与未解约束跨轮复用。

### 局限性分析
1. **置信度阈值 τ 敏感**：Accept/Refine/Restart 依赖置信度质量，置信度本身是模型自估（呼应 self-authored verification 风险）。
2. **合成任务覆盖**：训练依赖已验证合成任务，真实开放研究问题的约束可验证性可能更弱。
3. **教师轨迹质量**：依赖强教师模型在同环境采样 + 质量控制，教师偏差可能传递。
4. **Restart 丢弃全轨迹**：极端噪声下丢弃累积轨迹可能损失可恢复信息。

### 适用性与场景分析
- **适用**：多约束、多源证据、需迭代验证的深度研究；长时程需状态维护的 agent。
- **不适用**：单跳检索/约束不可分解验证的任务；无可靠置信度估计的场景。

## 与相关论文对比

### [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] - 互补
- **差异**：AREX 的验证是逐约束分解检查（外生于模型自估的部分），置信度是模型自估；SEAL 警告内生验证不可靠、需外生封闭审计。
- **互补**：AREX 的"验证作控制信号"是 RSI 核心，但其置信度门控可加 SEAL 式外生审计防 self-authored 风险。

### [[Knowledge-Centric_Self-Improvement|KSI]] - 对比
- **差异**：KSI 把改进对象外化为 curated 知识库；AREX 把改进对象定为递归精化的研究状态（证据+未解约束）。
- **互补**：AREX 的 `update_context` 产出的改进状态本身是一种轻量 curated 知识；KSI 的 forum 仲裁可启发 AREX 的置信度校准。

### [[Mako_A_Self-Evolving_Agentic_Operating_System_for_Autonomous_Web_Exploitation|Mako]] - 对比
- **差异**：Mako 在可验证安全域用 fresh-flag 门；AREX 在研究域用逐约束验证 + 置信度门。
- **互补**：Mako 的"能力在被证明时准入"与 AREX 的"验证作轮间转移"都是验证驱动自进化，但 AREX 验证信号更软（置信度）。

### 对比总结
AREX 独特处：发现-验证不对称 → 验证作 RSI 轮间转移 + 学习式自主上下文更新 + key-step 长时程 RL，是 L4-L5 在深度研究域的强证据。

## 技术路线定位

### 所属技术路线
本文属于 **"L4-L5 递归自改进 agent"** 路线，子方向为 **验证驱动的研究状态递归精化 + 长时程上下文维护**。

### 技术路线发展历程
```
延长单搜索轨迹 + 更多推理 → 验证排序/精化候选(终末过滤)
   → AREX(验证作轮间转移 + RSI + 自主上下文更新 + key-step RL) → 可验证递归自改进研究 agent
```

### 本文位置
- **承上**：继承深度研究 agent + 验证思想 + 长时程 RL。
- **启下**：验证作控制信号的 RSI 范式可迁移；与 SEAL/Mako 共同界定"可验证自进化"在不同域的形态。

## 未来工作建议

1. **置信度校准/外生化**：引入 SEAL 式外生审计或 Blind Curator 式 judge 审计校准置信度，防 self-authored 风险。
2. **跨任务改进状态迁移**：`update_context` 产出的改进状态能否跨任务复用（呼应 KSI 知识迁移）。
3. **Restart 策略优化**：部分保留而非全丢弃极端噪声轨迹的可恢复信息。
4. **真实开放任务验证**：在约束可验证性更弱的真实研究问题上验证 RSI 有效性。

## 我的综合评价

### 价值评分
- **总体评分**：8.2/10 — 范式清晰（验证作轮间转移 + RSI），自主上下文更新与 key-step RL 工程价值高；置信度自估与合成任务覆盖是潜在短板。

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 8/10 | 发现-验证不对称→验证作转移 + 学习式上下文更新，范式级 |
| 技术质量 | 8/10 | 双层 RSI 形式化完整；key-step RL 信用分配设计合理 |
| 实验充分性 | 8/10 | 多基准 + 同规模/跨规模对比 + key-step 消融；合成任务覆盖待真实验证 |
| 写作质量 | 8/10 | 结构清晰，公式与图配合 |
| 实用性 | 8/10 | 开源模型 + App；深度研究 agent + 长时程记忆范式可迁移 |

### 突出亮点
- BrowseComp 82.5、HLE 52.4、WideSearch 82.0，超同规模、与远大模型竞争。
- 验证从终末过滤升级为主动控制信号。
- 自主上下文更新（模型自决何时巩固）解决长时程状态维护。

### 重点关注
- **验证作轮间转移**：RSI 的核心——部分验证状态构造定向下一研究问题。
- **置信度门控 Accept/Refine/Restart**：轨迹可恢复性评估是关键判断。

### 可借鉴点
- `update_context` 工具：保留已验证发现/未解约束/被拒候选/下一步计划的结构化状态。
- key-step 长时程 RL：强调决定性证据获取/错误方向纠正的关键步。
- 逐约束分解验证 + 证据接地置信度。

### 批判性思考
- 置信度是模型自估，存在 self-authored verification 风险（呼应 SEAL）。
- 训练依赖已验证合成任务，真实开放问题约束可验证性可能更弱。
- Restart 全丢弃可能损失可恢复信息。

## 我的笔记

%% 用户阅读后手动补充 %%

## 相关论文

### 直接相关
- [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] — 置信度门控可加外生审计防 self-authored 风险
- [[Mako_A_Self-Evolving_Agentic_Operating_System_for_Autonomous_Web_Exploitation|Mako]] — 验证驱动自进化的可验证域对照（fresh-flag vs 置信度）
- [[Knowledge-Centric_Self-Improvement|KSI]] — 改进状态 vs 外部 curated 知识库

### 背景相关
- 深度研究 agent（BrowseComp/DeepSearchQA 基线）
- 长时程 RL + 信用分配

### 后续工作
- 置信度外生化、跨任务改进状态迁移、Restart 策略优化、真实开放任务验证

## 外部资源
- App：https://arex-research.com
- 主页：https://vectorspacelab.github.io/arex-model/
- 模型：https://huggingface.co/collections/BAAI/arex
- 基准：BrowseComp、WideSearch、DeepSearchQA、HLE、GAIA、xbench-2510

> [!tip] 关键启示
> 深度研究的瓶颈不是搜更久，而是识别哪些约束仍未解决并用该诊断构造定向下一研究问题——把验证从终末过滤器升级为递归自改进的主动控制信号，用学习式上下文更新维护长时程证据状态。

> [!warning] 注意事项
> - 置信度是模型自估，存在 self-authored verification 风险
> - 训练依赖已验证合成任务，真实开放问题约束可验证性可能更弱
> - Restart 全丢弃极端噪声轨迹可能损失可恢复信息

> [!success] 推荐指数
> ⭐⭐⭐⭐ 推荐。L4-L5 递归自改进在深度研究域的强证据，"验证作控制信号 + 自主上下文更新"对长时程 agent 记忆研究有迁移价值。
