---
date: "2026-08-08"
paper_id: "arXiv:2607.25853"
title: "HiSkill: Empowering LLM Agents with Hierarchical Skill Graphs"
authors: "Yu Hao, Jinxuan Cai, Qi Zhang, Yawen Li, Zhiqiang Zhang, Chuan Shi, Cheng Yang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Skill-Graph
  - Hierarchical-Skill
  - AtomicOp
  - Subgraph-Retrieval
  - Skill-Composition
  - Interactive-Agent
  - Trajectory-Extraction
quality_score: "8.1/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# HiSkill: Empowering LLM Agents with Hierarchical Skill Graphs

## 基础信息
- **论文ID**：arXiv:2607.25853
- **作者**：Yu Hao, Jinxuan Cai, Qi Zhang, Yawen Li, Zhiqiang Zhang, Chuan Shi, Cheng Yang
- **机构**：北京邮电大学 Beijing University of Posts and Telecommunications、中国移动陕西、蚂蚁 Ant Group
- **发布时间**：2026-07（arXiv 投稿）
- **会议/期刊**：arXiv 投稿（IEEE 双栏模板）
- **链接**：[arXiv](https://arxiv.org/abs/2607.25853) | [PDF](https://arxiv.org/pdf/2607.25853)

## 摘要

### 英文摘要
LLM agents are increasingly deployed in interactive environments. Prior work distills historical trajectories into reusable skills, yet skills are typically stored as coarse-grained textual rules in a flat organization, which fails to capture the decomposition, temporal transition, compatibility, support, and recovery relations among them. In this paper, we propose HiSkill, a hierarchical skill graph framework that organizes interaction trajectories into a directed graph with skill nodes, AtomicOp nodes, and typed edges. Specifically, the graph connects reusable high-level skills with executable action templates, while also capturing decomposition, temporal transition, compatibility, support, and recovery relations among them. At inference time, HiSkill retrieves a compact task-relevant subgraph and performs subgraph-guided task execution, where a symbolic task state, an active skill, and the retrieved subgraph guide the LLM agent to switch skills, select AtomicOps, and ground executable actions iteratively. Experiments on three interactive environments show that HiSkill outperforms state-of-the-art baselines while reducing inference token consumption, demonstrating the effectiveness of bridging high-level skills and executable action grounding through a hierarchical skill graph.

### 中文翻译
LLM 智能体越来越多地部署在交互式环境中。以往工作把历史轨迹蒸馏成可复用技能，但技能通常以**粗粒度文本规则**存储在**扁平组织**里，无法捕捉技能之间的**分解、时序转移、兼容、支撑、恢复**等关系。本文提出 **HiSkill**，一个层次技能图框架：把交互轨迹组织成有向图，包含技能节点（skill nodes）、可执行动作模板节点（AtomicOp nodes）和带类型的边。具体地，图把可复用的高层技能与可执行动作模板连接起来，同时刻画它们之间的分解、时序转移、兼容、支撑与恢复关系。推理时 HiSkill 检索一个紧凑的任务相关子图，进行**子图引导的任务执行**：符号任务状态、活跃技能与检索到的子图共同引导 LLM 智能体迭代地切换技能、选择 AtomicOps、接地可执行动作。在三个交互环境上的实验表明，HiSkill 优于 SOTA 基线并显著降低推理 token 消耗，展示了通过层次技能图桥接高层技能与动作接地（action grounding）的有效性。

## 1. 解决什么问题？

### 背景
交互式智能体（如具身 ALFWorld、电商 WebShop、科学 ScienceWorld）要复用历史交互经验来提升成功率。现有方法把轨迹蒸馏成"技能"（skill）。但大多数技能系统的做法是：把技能存成**一段文本规则**，推理时检索出 top-$K$ 段塞进 prompt 当参考。这种"扁平文本技能"有天然的局限。

### 问题是什么
1. **只存"怎么做"，不存"关系"**：文本技能是孤立的规则，丢掉了技能之间的**分解（高层技能拆成哪些原子步）、时序（谁能在谁之后执行）、兼容（哪些技能能搭配）、支撑/恢复（失败时靠谁补救）**这些结构信息。
2. **高层策略与可执行动作脱节**：文本技能讲"策略"，但真正执行时要落到具体动作。扁平技能不建模"技能→AtomicOp→动作"的层次，智能体检索到技能后仍需从零接地动作，容易出错。
3. **检索即全量文本**：往 prompt 里灌大量技能文本，token 消耗高，且上下文噪声大。

**核心洞见**：技能之间的**结构化关系**（分解/时序/兼容/支撑/恢复）和**"技能→原子操作"的层次**，才是交互经验里最有价值、也最该被显式建模的部分。用图来组织，比用扁平文本更能支撑推理时的任务执行。

## 2. 用了什么方法？

### 核心思想
把交互轨迹组织成**层次技能图**：高层**技能节点**（可复用策略）+ 可执行 **AtomicOp 节点**（动作模板）+ 5 种带类型的边（分解/时序/兼容/支撑/恢复）。推理时用"语义+词法"混合检索取一个紧凑子图，再让 LLM 在**符号任务状态**引导下沿子图迭代决策。

### 方法架构

![HiSkill method|1103](images/method.png)

![HiSkill intro|1063](images/intro.png)

**图构建（Graph Construction）**：
- 从轨迹中提取**技能节点**（高层可复用策略）与 **AtomicOp 节点**（可执行动作模板），用 LLM 生成节点描述。
- 建立 **5 种带类型的边**：
  - `decomposes_to`：技能 → 需拆解出的原子操作。
  - `can_follow`：时序转移（一个技能/操作可接在另一个之后）。
  - `compatible_with`：兼容搭配（可同时采用的技能）。
  - `supports`：支撑关系（某技能/操作支撑另一技能达成）。
  - `recovers_with`：恢复关系（失败时可用哪条路径补救）。

**子图检索（Subgraph Retrieval）**：
- **混合检索**（classic ToolScope/GoS 思路）：dense 语义相似度 + sparse 词法匹配加权 $\lambda$，得到种子节点；再用图扩展取一个紧凑任务相关子图，种子预算 $K=6$。

**子图引导执行（Subgraph-guided Execution）**：
- 维护**符号任务状态**（$\mathtt{steps}$ 交互历史 + $\mathtt{success}$ 完成标志）。
- LLM 在活跃技能 + 检索子图 + 任务状态引导下迭代：**切换技能 → 选择 AtomicOp → 接地可执行动作**，直到任务完成或资源耗尽。

### 关键创新
1. **层次技能图（技能节点 + AtomicOp 节点 + 5 类边）** — 首次把"技能之间关系"和"技能→原子操作→动作"的层次显式建模为图，而非扁平文本。这是与现有文本技能（Vector Skills/SkillNet/GoS）的本质区别。
2. **子图引导 + 符号任务状态** — 推理时不是灌全量技能文本，而是取紧凑子图，用任务状态驱动技能切换与动作接地，兼顾性能与 token 效率（比最强基线省 78.75% token）。
3. **5 类边覆盖策略生命周期** — decomposes（拆解）、can_follow（时序）、compatible（搭配）、supports（支撑）、recovers（恢复）覆盖了技能从"怎么用"到"失败怎么补救"的完整策略面。

## 3. 实验怎么设计的？

### 数据集
三个交互式环境（Gemini-2.5-Pro 骨干）：
- **ALFWorld**（具身家居任务，6 类子任务 Seen/Unseen）
- **WebShop**（电商购物，Score + Succ.）
- **ScienceWorld**（科学实验，Seen/Unseen 的 Score + Succ.）

### 基线方法
三类对比：
- **Prompt-based**：ReAct、Reflexion。
- **Memory-based**：ExpeL、Mem0、MemP、SimpleMem。
- **Skill-based**：Vector Skills（扁平语义检索）、SkillNet（多任务技能库）、GoS（图技能依赖检索，离线技能图 + Personalized PageRank）。

### 评估指标
- **Success rate (Succ.)**：任务完成率。
- **Score**：WebShop/ScienceWorld 的部分收益得分。
- **Inference token consumption**：推理 token 量（评估效率维度）。

### 主要结果

**ALFWorld（Seen All / Unseen All）**：

| 方法 | Seen | Unseen |
|------|------|--------|
| ReAct | 75.71 | 79.85 |
| Vector Skills | 67.14 | -- |
| SkillNet | 76.43 | -- |
| **HiSkill** | **94.29** | **91.79** |

**WebShop / ScienceWorld（Gemini-2.5-Pro）**：

| 方法 | WebShop Score | WebShop Succ | SW Seen (Score/Succ) | SW Unseen (Score/Succ) |
|------|--------------|--------------|----------------------|------------------------|
| **HiSkill** | **77.50** | **67.60** | **88.72 / 84.02** | **84.20 / 81.04** |

- 平均相对成功率提升 **17.33%**，推理 token 比最强基线降 **78.75%**。
- 分环境：ScienceWorld Seen 上比最强基线 Reflexion 提升 32.93%（score）/31.45%（succ）；WebShop 上比 ExpeL 提升 11.14%/22.02%；ALFWorld Seen/Unseen 比 MemP 提升 7.32%/4.24%。
- Token 上 HiSkill 全部最低，比各环境最低 token 基线再省 61.10%/94.12%/66.76%——说明增益不来自"喂更长上下文"。

### RQ4 超参数敏感性
- 检索权重 $\lambda$：中间值优于纯 dense 或纯 sparse（语义 + 词法互补）；WebShop 最优 $\lambda{=}0.5$、ScienceWorld $\lambda{=}0.75$，按数据集各自选最优。
- 种子预算 $K$：**$K{=}6$ 是最优折中**——更大的 $K$ 引入更多上下文噪声，退化 WebShop/ScienceWorld。

## 4. 消融实验与结论

### 消融设计（去掉各组件，看 Full vs 各变体）
- **w/o Atom.**：AtomicOp 节点不作为独立节点参与检索与调度。
- **w/o Edge**：去掉所有带类型边。
- **w/o Sup./Rec.**：去掉支撑与恢复边及其推理时操作。
- **w/o State**：去掉符号任务状态。

### 关键结论
**Full**：ALFWorld Seen 94.29 / Unseen 91.79 / WebShop Succ 67.60 / SW Seen 84.02 / Unseen 81.04，全部最优。相对最强消融变体提升 7.32%/2.50%/5.96%/5.85%/3.01%。
1. **AtomicOp 层很重要**（w/o Atom 掉到 87.14/86.57/…）：把"策略"和"可执行动作模板"分开建模，是成功的关键之一。
2. **带类型边不可省**（w/o Edge 掉到 84.29/84.33/…）：关系本身是价值，去掉后图和扁平技能库无异。
3. **支撑/恢复边最伤**（w/o Sup./Rec. 掉到 78.35/74.88/…，是最大退化）：失败补救路径是交互环境里最核心的收益来源。
4. **任务状态不可少**（w/o State 也有可见退化）：运行时感知完成度是子图引导落地的刚需。

## 5. 借鉴价值

### 对该领域的贡献
把"轨迹→技能"的产物从**扁平文本规则**升级为**层次技能图**：显式建模技能之间的分解/时序/兼容/支撑/恢复关系，桥接高层策略与可执行动作，并在三个交互环境上同时提升成功率（+17.33%）与大幅降 token（-78.75%）。是"轨迹→图"抽取层的强代表。

### 横向对比
- 与 **ToolLIFT（函数级工作流图）** 同为"轨迹→图"的抽取层代表，但层次不同：ToolLIFT 建的是**扁平函数级工作流图**（跨工具泛化规划），HiSkill 建的是**层次技能图**（技能→原子操作→动作，交互执行）。一个是"跨工具集规划"，一个是"交互接地执行"——抽取层结构化的两种形态。
- 与 **SkillTrace（SOG 操作图）**：SkillTrace 用 SOG 做**审计溯源**（治理层），HiSkill 用技能图做**执行生成**（抽取+凝聚层）——同为"轨迹→图"，一管生成一管审计。
- 与 **SkillDisCo（文本程序技能）**：SkillDisCo 造可读文本技能，HiSkill 造可执行层次图——前者语义可读、后者结构化可执行，互补。

### 局限性
- **依赖 LLM 抽取节点/边**：图构建质量取决于 LLM 对轨迹的分解与关系标注能力。
- 图构建是一次性离线成本，但需要较高质量轨迹；未与完整记忆/凝聚层做联合优化。
- 三个环境都是回合制交互，未覆盖更开放的长程开放任务。

## 6. 与已有笔记的对比分析

> 深读时自动对比：抽取层 / 治理层已有笔记。

### 同领域已有笔记
- [[20_Research/Papers/智能体记忆/ToolLIFT_Lifting_Tool-Specific_Trajectories_into_Function-Level_Graphs_for_Generalizable_Tool_Planning|ToolLIFT]]（抽取层·函数级工作流图）
- [[20_Research/Papers/智能体记忆/SkillTrace_Multi-Trace_Provenance_Auditing_for_LLM-Agent_Skill_Reuse|SkillTrace]]（治理层·SOG 溯源审计）
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]（抽取层·文本技能）

### 对比分析

| 对比维度 | 本文 HiSkill | 已有论文 SkillTrace | 差异分析 |
|----------|-------------|--------------------|----------|
| 核心问题 | 轨迹→**层次技能图**用于交互执行 | 轨迹→**SOG 操作图**用于溯源审计 | 同为"轨迹→图"，**目的相反**：一个生成执行、一个反查溯源 |
| 图结构 | 技能节点 + AtomicOp 节点 + 5 类边（分解/时序/兼容/支撑/恢复） | SOG 操作块 + 激活/流程/资源流三视图 | 一个为执行设计关系，一个为取证设计指纹 |
| 三层位置 | 抽取+凝聚层（造可执行技能图） | 治理层（审计已造技能） | 完整 trace→skill 流水线两端 |

| 对比维度 | 本文 HiSkill | 已有论文 ToolLIFT | 差异分析 |
|----------|-------------|--------------------|----------|
| 核心问题 | 交互接地执行（技能→原子操作→动作） | 跨工具集工具规划（函数级工作流） | 同为"轨迹→图"，**层次 vs 扁平**：HiSkill 分层、ToolLIFT 扁平函数图 |
| 泛化取向 | 任务内/任务间复用 + 执行效率（token） | 跨工具集 OOD 泛化 | 目标不同：一个重执行、一个重规划泛化 |

### 位置定位
- **本文在领域中的位置**：抽取层的**结构化递进**代表——把 SkillDisCo 的"文本技能"升级为"层次技能图"，与 ToolLIFT 一起构成"轨迹→图"的子线（HiSkill 偏交互执行、ToolLIFT 偏工具规划）。
- **与已有论文的演进关系**：SkillDisCo（文本技能）→ ToolLIFT（函数级图规划）/ HiSkill（层次技能图执行）是一条抽取层结构化递进线。
- **后续研究方向**：把 HiSkill 的层次技能图与 ToolLIFT 的函数级工作流图、SkillDisCo 的可读文本技能结合（图组织 + 文本解释 + 跨工具泛化）；把 HiSkill 的执行生成思路与 SkillTrace 的 SOG 审计接起来（造图 + 审计一体）。

## 我的评价

**8.1/10** — 干净的"轨迹→层次技能图"升级：5 类带类型边 + AtomicOp 分层 + 子图引导执行，把文本技能系统最缺的"关系与层次"补上了，三个交互环境 +17.33% 成功率同时 -78.75% token 很有说服力。与 ToolLIFT 构成抽取层"层次执行 vs 函数规划"的互补，与 SkillTrace 构成"造图 vs 审计"的镜像。局限在依赖 LLM 图构建质量与回合制环境。

## 相关论文
- [[20_Research/Papers/智能体记忆/ToolLIFT_Lifting_Tool-Specific_Trajectories_into_Function-Level_Graphs_for_Generalizable_Tool_Planning|ToolLIFT]] — 抽取层互补：层次技能图（执行）vs 函数级工作流图（规划）
- [[20_Research/Papers/智能体记忆/SkillTrace_Multi-Trace_Provenance_Auditing_for_LLM-Agent_Skill_Reuse|SkillTrace]] — 治理层镜像：一条图管执行、一条图管审计
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 抽取层起点：文本技能 → 结构化图

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.25853)
- [PDF](https://arxiv.org/pdf/2607.25853)