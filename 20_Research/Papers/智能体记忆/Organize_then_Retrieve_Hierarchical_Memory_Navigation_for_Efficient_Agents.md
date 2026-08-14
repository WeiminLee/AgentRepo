---
date: "2026-07-08"
paper_id: "arXiv:2606.11680v1"
title: "Organize then Retrieve: Hierarchical Memory Navigation for Efficient Agents"
authors: "Hao-Lun Hsu, Nikki Lijing Kuang, Boyi Liu, Zhewei Yao, Yuxiong He"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 工作记忆
  - HORMA
  - 分层记忆
  - RL检索
quality_score: "8.4/10"
created: "2026-07-08"
updated: "2026-07-08"
status: analyzed
---

# Organize then Retrieve: Hierarchical Memory Navigation for Efficient Agents

## 核心信息
- **论文ID**：arXiv:2606.11680v1
- **作者**：Hao-Lun Hsu, Nikki Lijing Kuang, Boyi Liu, Zhewei Yao, Yuxiong He
- **机构**：以论文为准（作者含高效训练/推理方向背景，正文未硬编码，此处标 --）
- **发布时间**：2026-06-10
- **领域分类**：cs.AI（主）, cs.CL, cs.LG
- **链接**：[arXiv](https://arxiv.org/abs/2606.11680) | [PDF](https://arxiv.org/pdf/2606.11680)
- **一句话**：把 Agent 的工作记忆做成"文件系统 + 会导航的检索员"，并把**记忆构建**和**记忆检索**解耦、分别优化。

## 摘要翻译

### 英文摘要
Large language model (LLM) agents struggle with long-horizon tasks due to their inherent statelessness... we present HORMA, a Hierarchical Organize-and-Retrieve Memory Agent that organizes experience into a file-system-like hierarchical structure, where summarized entities are linked to the corresponding raw trajectories... Across ALFWorld, LoCoMo, and LongMemEval, HORMA improves task performance under constrained context budgets while requiring at most 22.17% of the baseline token usage in long conversation tasks.

### 中文翻译
LLM 智能体因其固有的"无状态"特性，在长程任务中举步维艰：所有任务相关信息都必须编码进不断膨胀的输入上下文中，导致推理质量下降、推理成本升高、延迟增大，因而需要高效的**工作记忆**机制。然而现有方法要么依赖有损压缩，要么依赖基于相似度的检索——二者都难以捕捉多步智能体任务所需的**时间结构**与**因果依赖**。本文提出 **HORMA**（分层"组织—检索"记忆智能体），将经验组织成**类文件系统的层级结构**，其中被摘要的实体链接回对应的原始轨迹，从而在不丢失细节的前提下实现高效访问。HORMA 把工作记忆拆成两个阶段：结构化记忆构建 + 基于导航的检索。构建模块通过区分"信息缺失导致的失败"与"误导/过载上下文导致的失败"来迭代改进记忆组织方式；检索模块用一个经强化学习训练的轻量智能体遍历层级结构，选出"最小但充分"的上下文，从而降低关键执行路径上的延迟。在 ALFWorld、LoCoMo、LongMemEval 上，HORMA 在受限上下文预算下提升任务表现，长对话任务中 token 用量最低仅为基线的 **22.17%**。

### 核心要点提炼
- **研究背景**：LLM Agent 无状态，长程任务靠把历史塞进上下文窗口，导致上下文过载、信息稀释、"lost-in-the-middle"、高延迟高成本。
- **研究动机**：现有外部记忆多为**扁平条目 + 相似度检索**，丢失时间层级与因果依赖；且把"构建"与"检索"当作**单一系统联合优化**，用稀疏任务奖励训练会产生严重的**信用分配鸿沟**（credit assignment gap）。
- **核心方法**：把记忆做成**分层文件系统**；**解耦**为记忆管理器 $M_m$（靠"技能进化"式提示词迭代，不做不稳定的长程 RL）与检索智能体 $M_r$（用 GRPO 强化学习训练，走 Bash 导航）。
- **主要结果**：ALFWorld 大窗口 SR 从 34.3 → **73.9**；LongMemEval Overall 从 34.1 → **58.0（trained）/55.9（claude4.5）**；长对话 token 用量仅基线的 **3.07%~22.17%**。
- **研究意义**：验证了"可学习的组织技能 + 有根基的导航先验"是严格容量约束下维持工作记忆的更优机制。

## 研究背景与动机

### 领域现状
长程 Agent 的工作记忆当前有三条路线：(1) **history hoarder**——把原始轨迹全塞进上下文（ReAct 类），造成 token 无界增长与信息稀释；(2) **有损压缩**——摘要 / context folding，不可逆地丢弃后期推理才用得到的细节；(3) **外部记忆系统**（MemGPT、Mem0、A-MEM、MemoryOS、Memory-R1 等）——扩展了存储，但多以**扁平条目 + 语义相似度**检索。

### 现有方法的局限性
1. **扁平结构 + 相似度检索**：无法表达时间层级和因果依赖，检索退化为"浅层语义匹配"，容易召回时间上不一致或因果无关的内容。
2. **构建与检索联合优化**：二者功能与时间尺度根本不同——构建是"慢变量、延迟见效"，检索在"关键执行路径、即时影响决策"。用稀疏任务奖励一起训练，失败时无法归因（是组织烂、检索错、还是推理差？），即**信用分配鸿沟**。
3. **有损压缩不可逆**：细节一旦丢弃无法恢复。

### 研究动机
把二者**解耦**，各用最合适的优化方式：构建交给"已经很强的前沿 LLM + 对比式技能迭代"，检索交给"轻量模型 + RL"，并给检索一个**独立、细粒度**的证据对齐奖励，绕开稀疏奖励的信用分配问题。

## 研究问题
**核心研究问题**：在严格上下文预算下，如何为长程 LLM Agent 构建"既不丢细节、又能高效精准检索"的工作记忆？关键子问题：能否通过**解耦记忆构建与检索**并**分别优化**，同时提升任务表现与 token 效率？

## 方法概述

### 核心思想
类比"备考的学生"：差学生每题都重读整本书（history hoarder）；投机的学生用浓缩讲义（有损压缩）或关键词索引（相似度检索）；**高效的学生做结构化笔记**——建立"可导航的地图"，既综合高层概念，又保留指回时间戳档案的精确指针以便核对。HORMA 就是把这套"组织—导航"搬进 Agent 的记忆。

### 方法框架

#### 整体架构

![[2606.11680_horma_frameworkv3_page1.png|900]]

> 图1（HORMA 总览）：面对长程问题 (0)，系统把工作记忆显式解耦为两个模块——(1) **分层管理智能体** $M_m$：用递归式技能精炼把原始轨迹组织成"结构化、互相链接的笔记"，落在文件系统工作区里；(2) **分层检索智能体** $M_r$：用 Bash 工具 + 终止动作在层级中导航，选出任务相关上下文。(3)(4) 为其配套的检索训练与验证基准。

**形式化（M-MDP）**：把框架建模为记忆增强的马尔可夫决策过程 $(\mathcal{S}, \mathcal{O}, \mathcal{A}, \mathcal{T}, \mathcal{R}, \mathcal{F})$，其中 $\mathcal{F}_t$ 是外部记忆状态，随交互演化：

$$\mathcal{F}_{t+1} = \mathcal{T}_{\mathcal{F}}(\mathcal{F}_t, a_t, o_t)$$

策略被分解为"检索 + 执行"两段，主智能体 $M_\theta$ 参数冻结：

$$\pi(a_t \mid o_t, \mathcal{F}_t, q) = M_r(\mathbf{C}_t \mid \mathcal{F}_t, q)\; M_\theta(a_t \mid o_t, \mathbf{C}_t, q; \mathcal{P}_{\text{main}})$$

即检索模块 $M_r$ 从 $\mathcal{F}_t$ 里选出上下文 $\mathbf{C}_t \subseteq \mathcal{F}_t$ 来 ground 主智能体。该框架也自然推广到长对话 QA（把交互史换成 user/assistant 轮次）。

#### 各模块详细说明

**模块0：有根基的分层工作区（Grounded Workspace）**
- **功能**：把记忆 $\mathcal{F}_t$ 组织成**层级文件系统**而非扁平缓冲区。
- **处理流程**：对每个交互 $(a_t,o_t)$ 或对话轮 $(u_t,r_t)$，$M_m$ 先把原始轨迹归档到**带时间戳的目录**；再按任务相关性合成结构化笔记；每条笔记存"紧凑的任务相关抽象 + 时间元数据 + 指回原始轨迹的引用"。
- **关键特性**：可解释的记忆操作、显式**溯源（provenance）**、摘要与原始轨迹**双向可达**（不丢可恢复性）。

**模块1：记忆管理器 $M_m$（靠"技能进化"）**
- **功能**：把原始轨迹变成语义化组织的记忆结构，支撑长程推理。
- **实现**：作为工具型 Agent，通过 Bash（`mkdir`/`nano`/`mv` 等）操作工作区。
- **为何不用 RL**：构建是长时间尺度、延迟见效的"结构归纳问题"，用稀疏奖励直接优化极不稳定。
- **递归技能精炼**：对比"原始历史 $\mathbf{H}$（无约束基线）"与"受管理上下文 $\mathbf{H'}$（HORMA）"的成败，划分两类对比子集：
  - $\mathcal{D}_{\text{exo}}$（外生集）：$\mathbf{H}$ 成功但 $\mathbf{H'}$ 失败 → 说明**构建过程丢了信息**；
  - $\mathcal{D}_{\text{end}}$（内生集）：$\mathbf{H'}$ 成功但 $\mathbf{H}$ 失败 → 说明**结构化记忆缓解了幻觉 / lost-in-the-middle**。
- **数学形式**（可视为"文本梯度下降"）：

  $$\text{Feedback}_i = \text{LLM}(\text{Feedback Instruction}, \mathbf{H}, \mathbf{H'})$$
  $$\mathcal{P}_m^{(k+1)} = \text{LLM}(\text{Skill Augmentation Instruction}, \mathcal{P}_m^{(k)}, \{\text{Feedback}_i\}_{i=1}^{n})$$

  由此累积出一个**领域特定记忆管理技能库**（外生技能 + 内生技能），跨任务复用无需从零重学。

**模块2：检索智能体 $M_r$（靠 RL）**
- **功能**：在工作区里导航，构造任务相关上下文 $\mathbf{C}_t$。
- **有根基的动作空间**：Bash 命令 `ls`/`grep`/`cd`/`cat` + 两个终止动作 `{select, done}`：`select` 把核验过的内容加入 $\mathbf{C}_t$，`done` 在证据充分时结束检索。
- **为何能用 RL**：检索在执行路径上、有**局部化**反馈，天然适合序列决策优化。
- **优化算法**：GRPO（Group Relative Policy Optimization）。
- **证据对齐检索奖励**（与下游推理解耦的细粒度信号，本质是 IoU / Jaccard）：

  $$J(\mathbf{C}_t, E) = \frac{|\mathbf{C}_t \cap E|}{|\mathbf{C}_t \cup E|}$$

  其中 $E$ 是 ground-truth 证据。鼓励召回相关证据、惩罚冗余/无关上下文，学到分层探索、失败命令恢复、搜索轨迹精炼等策略。

### 设计上的关键取舍（异构架构）
- **管理**：非延迟敏感，可异步/后台执行 → 用**强的、提示驱动**的大模型（如 Claude 4.5）。
- **检索**：在关键路径、是延迟瓶颈 → 用**轻量开源模型**（Qwen 3.5 4B）做 RL 后训练。
- 经验结论：**提升管理质量**能在各检索后端上带来一致增益；而在差的管理之上单独优化检索收益有限——即"管理是结构天花板"。

## 实验结果

### 实验设置
- **基准**：ALFWorld（具身交互）、LoCoMo（10K 上限）、LongMemEval（50K 上限，长对话 QA）。
- **主智能体骨干**：Claude 4.5（冻结）。
- **基线**：Truncation、Slide Window、Embedding 检索、ReSum、Acon、A-MEM、Mem0、Manage-embed 等。
- **指标**：ALFWorld 用 Success Rate；长对话用 LLM-as-Judge 分数 + token 用量。
- **HORMA 变体**：`HORMA(qwen)` 未训练轻量检索、`HORMA(trained)` RL 训练检索、`HORMA(claude4.5)` 用强模型检索。

### 主要结果

#### LoCoMo / LongMemEval（LLM-as-Judge，↑越高越好）

| 方法 | LoCoMo Overall | LongMemEval Overall |
|------|:---:|:---:|
| No limit（不限上下文） | 55.9 | 20.4 |
| Truncation（截断基线） | 32.2 | 34.1 |
| A-MEM | 30.4 | 51.8 |
| Mem0 | 43.4 | 43.6 |
| Acon | 32.6 | 40.6 |
| **HORMA (trained)** | **42.2** | **58.0** |
| **HORMA (claude4.5)** | **51.6** | 55.9 |

> 关键读数：HORMA(claude4.5) 在 LoCoMo Overall 达 **51.6**（相对 Truncation **+19.4**），HORMA(trained) 在 LongMemEval Overall 达 **58.0**（**+23.9**）。注意 "No limit" 在 LongMemEval 上仅 20.4——**塞满全部历史反而更差**，佐证了"信息稀释 / lost-in-the-middle"的动机。

#### ALFWorld 成功率（SR %，All 列）

| 方法 | Small 窗口 (1950) | Large 窗口 (2200) |
|------|:---:|:---:|
| Truncation | 17.9 | 34.3 |
| HORMA w/o skill | 49.3 | 51.5 |
| **HORMA** | **56.7**（+38.8） | **73.9**（+39.6） |

> HORMA 在大窗口把 All-SR 从 34.3 拉到 **73.9**；消融显示去掉"技能进化"（w/o skill）会掉到 51.5，说明**管理端的技能进化贡献显著**。

![[2606.11680_motivation_page1.png|760]]

> 图2（动机对比）：左侧对比基线的三类失败（lost-in-the-middle、时间检索失败、不可逆压缩）与本文思路；右侧 LongMemEval 上各方法的表现与平均 token 用量。

### 效率
长对话任务中，HORMA 的输入 token 用量**最低仅为基线的 3.07%**，摘要中报告"至多 22.17%"，实现更优的**效率—性能 Pareto 前沿**。

![[2606.11680_alfworld_token_page1.png|520]]
![[2606.11680_navigated_retrieval_gain-2_cropped_page1.png|420]]

> 图3：左为 ALFWorld 上 token/步数的 Pareto 效率；右为"导航式检索"带来的增益。

### 消融与分析要点
- **技能进化（skill）**：去掉后 ALFWorld 明显下降 → 管理端技能库是主要增益来源之一。
- **检索后端差异**：更强检索对不同管理模型的增益不均（GPT-4o mini 提升大，弱模型提升有限），说明"能否用好检索到的信息"因模型而异。
- **OOD 泛化**：轻量检索 Agent 在 LongMemEval 上（含不限窗口设置）超过所有基线，泛化良好。

## 深度分析

### 研究价值评估

#### 理论贡献
- **贡献1：异构解耦架构**。用"功能角色 × 时间尺度 × 延迟约束"三重理由，论证记忆构建与检索应**分开、用不同优化范式**，并给出 credit-assignment 视角的清晰动机。
- **贡献2：可学习抽象（对比式技能进化）**。把记忆构建当"结构归纳"，用成/败轨迹对比生成自然语言反馈迭代提示词（"文本梯度下降"），产出可复用的 **exo / endo 技能库**，规避不稳定的长程 RL。
- **贡献3：有根基的记忆先验**。把检索建成 Bash 可执行的**导航**，用结构元数据（层级/时间/溯源）作先验，配合**证据对齐 IoU 奖励**做 RL，显著降低语义漂移。

#### 实际应用价值
- **长程/长对话 Agent**：客服、个人助理、长任务编排等，token 成本与延迟敏感场景收益直接。
- **可解释 + 可溯源**：文件系统式记忆天然带 provenance，便于审计与调试——对生产系统很实用。
- **即插即用**：管理端用提示驱动的强模型，无需微调即可迁移。

#### 领域影响
- **短期**：给"外部记忆 Agent"提供一个"解耦 + 分层 + RL 检索"的强基线与设计范式。
- **中长期**：推动记忆系统从"扁平向量库 + 相似度"转向"结构化、可导航、可溯源"的记忆操作系统；与"记忆作为文件系统/OS"（MemGPT、MemoryOS）路线合流。

### 方法优势详解
- **优势1：不丢细节又高效**——摘要与原始轨迹双向链接，检索"最小充分"上下文，兼顾召回与省 token。
- **优势2：优化更稳**——构建不做稀疏奖励 RL，检索有独立稠密奖励，整体训练信号更清晰。
- **优势3：延迟友好**——重活（管理）可后台异步，关键路径只跑轻量检索。

### 局限性分析
- **局限1：依赖强管理模型**——增益很大程度来自 Claude 4.5 级别的组织能力；弱模型做管理时天花板明显（论文自身数据支持）。
- **局限2：检索奖励需 ground-truth 证据 $E$**——训练期依赖证据标注，在无标注/开放域任务上如何获得该信号是问题。
- **局限3：Bash / 文件系统接口的工程复杂度与安全性**——可执行操作带来 sandbox、并发、错误恢复等系统开销；`Adversarial`/`SS-prefer` 等子项 HORMA 并非全面领先，说明并非对所有任务类型都占优。
- **局限4：基准仍偏受控**（ALFWorld/LoCoMo/LongMemEval），真实生产长程任务的可迁移性待验证。

### 适用性与场景分析
- **适用**：长对话记忆、长程具身/工具使用任务、对 token 成本与可溯源性有要求的系统。
- **不太适用**：短程任务（记忆开销不划算）、无法获得证据标注且无法迁移检索策略的全新开放域。

## 与相关论文对比

### [[Mem0]] - 扁平外部记忆 + 相似度检索
| 维度 | Mem0 | HORMA |
|------|------|-------|
| 记忆结构 | 扁平条目 | 分层文件系统 + 溯源链接 |
| 检索 | 语义相似度 | Bash 导航（结构/时间/因果先验）+ RL |
| 构建/检索 | 较耦合 | 显式解耦、分别优化 |
- **关系**：HORMA 对该类方法是 `improves`——在 LoCoMo/LongMemEval 上整体更优，且 token 更省。

### [[A-MEM]] / [[MemGPT]] / [[MemoryOS]] - 记忆即（类）操作系统
- **关系**：`extends`——同属"外部记忆 / 分页-文件系统"思路，HORMA 增加了**可学习的组织技能**与 **RL 导航检索**两层优化。

### [[Memory-R1]] / [[MemAgent]] - RL 记忆系统
- **关系**：`compares`——都用 RL，但 HORMA 主张**不要对构建做稀疏奖励 RL**，只对检索做 RL 并给证据对齐奖励，规避信用分配鸿沟。

## 技术路线定位
- **所属路线**：LLM Agent 的**工作记忆 / 外部结构化记忆**。
- **发展脉络**：ReAct（history hoarder）→ 摘要/压缩 → MemGPT/Mem0/A-MEM（扁平外部记忆）→ **HORMA（分层 + 解耦 + RL 检索）** → 未来：无证据标注的检索自监督、记忆技能的跨域迁移。
- **承上启下**：承接"记忆即文件系统"，向前推进"组织可学、检索可训练、访问可溯源"。

## 未来工作建议
1. **免证据标注的检索奖励**：用自监督/一致性信号替代 ground-truth $E$，扩展到开放域。
2. **管理端也可控地引入学习**：在稳定性可控前提下，让 exo/endo 技能库自动泛化到新域。
3. **记忆的遗忘/修订机制**：当前偏"组织 + 检索"，可补充冲突消解与过期修订（与 GateMem / 记忆治理类工作结合）。
4. **系统安全**：Bash 可执行记忆接口的沙箱与权限控制。

## 我的综合评价

### 价值评分
**总体 8.4/10** — 动机清晰、架构有洞见（解耦 + 分层 + 证据对齐奖励），实验覆盖三个基准且效率提升实打实；扣分在于对强管理模型的依赖、检索奖励需证据标注、以及部分子任务未全面领先。

| 评分维度 | 分数 | 理由 |
|----------|------|------|
| 创新性 | 8/10 | 解耦 + 技能进化 + 导航式 RL 检索的组合新颖，credit-assignment 动机扎实 |
| 技术质量 | 8/10 | M-MDP 形式化清晰，GRPO + IoU 奖励设计合理 |
| 实验充分性 | 9/10 | 三基准、多基线、含消融与 OOD、token 效率曲线 |
| 写作质量 | 8/10 | 故事线（备考学生类比）好懂；表格信息密度高 |
| 实用性 | 9/10 | token 省到个位数百分比 + 可溯源，生产友好 |

### 重点关注
- **值得关注**：证据对齐检索奖励 $J(\mathbf{C}_t,E)$ 的设计；exo/endo 对比式技能进化；"管理是结构天花板"的经验结论。
- **需深入理解**：GRPO 在文件系统动作空间上的具体 rollout 与奖励塑形；技能库如何跨域迁移。

## 我的笔记

%% 在此添加个人阅读笔记 %%
- 和我们方向高度相关：这是 "agent memory" 里少见地把**构建/检索解耦 + 分别用对优化范式**讲清楚的一篇，可作为 baseline / 设计参考。
- 和 [[2026-07-08论文推荐]] 里的 MemRefine（压缩）、Nous（预测式记忆）形成对照：HORMA 走"结构化不丢细节 + 导航检索"路线。

## 相关论文

### 直接相关
- [[Mem0]] - 扁平外部记忆，HORMA 相对其 improves
- [[A-MEM]] - 记忆网络 / OS 思路，extends
- [[MemGPT]] - 记忆分页 / 虚拟上下文，extends

### 背景相关
- [[Lost-in-the-Middle]] - 长上下文中部信息丢失现象，本文核心动机之一
- [[GRPO]] - 检索策略优化算法

### 后续 / 对照
- [[2026-07-08论文推荐|今日推荐（同批 MemRefine / Nous）]]

## 外部资源
- arXiv: https://arxiv.org/abs/2606.11680

> [!tip] 关键启示
> 长程记忆的瓶颈不在"容量"，而在"经验之上是否有可导航的结构"——把记忆构建（慢、靠强模型技能进化）与检索（快、靠轻量模型 RL 导航）解耦，能同时提升表现与 token 效率。

> [!warning] 注意事项
> - 主要增益依赖强管理模型（Claude 4.5 级）；弱模型做管理时天花板明显。
> - 检索 RL 奖励依赖 ground-truth 证据标注，开放域落地需替代信号。
> - 可执行（Bash）记忆接口带来 sandbox / 安全 / 工程开销。

> [!success] 推荐指数
> ⭐⭐⭐⭐ 强推给做 agent memory 的人——解耦思路 + 证据对齐检索奖励是可直接借鉴的设计点。
