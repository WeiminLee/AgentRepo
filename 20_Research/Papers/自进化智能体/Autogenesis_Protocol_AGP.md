---
date: "2026-07-29"
paper_id: "arXiv:2604.15034"
title: "Autogenesis: A Self-Evolving Agent Protocol"
authors: "Wentao Zhang, Zhe Zhao, Haibin Wen, Yingcheng Wu, Cankun Guo, Ming Yin, Bo An"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - L4-Harness
  - Protocol
  - RSPL
  - SEPL
  - Closed-Loop-Evolution
  - Self-Evolution
quality_score: "8.0/10"
related_papers:
  - MCP
  - A2A
  - TextGrad
  - GRPO
  - Reinforce++
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Autogenesis Protocol (AGP)

## 核心信息
- **论文ID**：arXiv:2604.15034
- **标题**：Autogenesis: A Self-Evolving Agent Protocol
- **作者**：Wentao Zhang, Zhe Zhao, Haibin Wen, Yingcheng Wu, Cankun Guo, Ming Yin, Bo An
- **机构**：南洋理工大学 / 斯坦福大学 / 香港城市大学 / 中国科学技术大学
- **发布时间**：2026-04-16（v1），2026-06-20（v5）
- **会议/期刊**：预印本（cs.AI）
- **链接**：[arXiv](https://arxiv.org/abs/2604.15034) | [PDF](https://arxiv.org/pdf/2604.15034) | [HTML](https://arxiv.org/html/2604.15034v5)
- **代码**：[DVampire/Autogenesis](https://github.com/DVampire/Autogenesis)

## 摘要翻译

### 英文摘要
Recent advances in LLM based agent systems have shown promise in tackling complex, long horizon tasks. However, existing agent protocols (e.g., A2A and MCP) under specify cross entity lifecycle and context management, version tracking, and evolution safe update interfaces, which encourages monolithic compositions and brittle glue code. We introduce Autogenesis Protocol (AGP), a self evolution protocol that decouples what evolves from how evolution occurs. Its Resource Substrate Protocol Layer (RSPL) models prompts, agents, tools, environments, and memory as protocol registered resources with explicit state, lifecycle, and versioned interfaces. Its Self Evolution Protocol Layer (SEPL) specifies a closed loop operator interface for proposing, assessing, and committing improvements with auditable lineage and rollback...

### 中文翻译
LLM agent 系统在长程任务上已有长足进展，但现有 agent 协议（如 A2A、MCP）对跨实体生命周期与上下文管理、版本追踪、以及"演化安全更新"接口**规约不足**，鼓励了单体组合与脆弱的胶水代码。本文提出 **Autogenesis Protocol（AGP）**，一个把"演化对象"与"演化机制"解耦的自演化协议。其 **资源协议层 RSPL** 把 prompt / agent / tool / environment / memory 建模为协议注册资源——具有显式状态、生命周期与版本化接口。其 **自演化协议层 SEPL** 规定一个闭环操作符接口，用于 propose → assess → commit 改进，并保证可审计血缘与回滚。在 AGP 之上，作者构建 **Autogenesis System（AGS）**——一个在执行时动态实例化、检索、精炼协议注册资源的自演化多智能体系统。在 GPQA、AIME、GAIA、HLE 与自建 LeetCode benchmark 上，AGS 相对强基线取得一致且显著的改进。

### 核心要点提炼
- **研究背景**：现有 agent 协议只在调用/消息层标准化，内部资源状态不透明，无生命周期/版本/安全更新接口
- **研究动机**：自演化需要 Decoupling + Safety & Auditability + Formalism 三性质，现有协议均缺失
- **核心方法**：两层协议——RSPL（演化基底）+ SEPL（演化逻辑），把"什么在演化"与"如何演化"解耦
- **主要结果**：GAIA Test 89.04% / Validation 93.33%（同级 backbone 中最优之一）；AIME 弱模型 +71.4%；LeetCode 5 语言一致提升
- **研究意义**：为 L4 自演化提供**协议层标准**，与 AHE 的工程层范式互为印证

## 研究背景与动机

### 领域现状
- LLM agent 在长程任务上展现潜力，但静态设计难以应对真实环境的多样性与随机性。
- 自演化能力成为通往稳健自主的关键方向，但现有实现碎片化、ad hoc：prompt/tool/memory 紧耦合到 agent 逻辑，无共享标准，缺乏显式生命周期管理与安全更新接口。

### 现有方法的局限性
- **MCP**（Anthropic）：标准化 model→tool 调用接口，但只停留在 invocation 层。
- **A2A**（Google）：标准化 agent 间通信，但只停留在 message passing 层。
- **两者都让内部资源状态不透明**——没有 lifecycle management、version lineage、controlled state mutation，而这些正是闭环演化系统需要的。

### 研究动机
闭环演化需要三个性质：
1. **Decoupling**：资源作为独立实体管理，而非紧耦合代码
2. **Safety & Auditability**：严格版本控制 + 回滚，每步可追溯可逆
3. **Formalism**：标准化操作符（reflect / propose / verify）把启发式修改转成严谨控制环

→ 需要一个**专用协议**同时满足三性质。AGP 的设计原则：标准化资源表示，使优化算法可统一施加于异构 agent 组件。

## 研究问题

**核心问题**：如何为 LLM agent 系统定义一个**协议层标准**，使自演化成为 composable、auditable、systematically reproducible 的工程对象？

AGP 用 RSPL + SEPL 两层协议回答：

> **AGP vs MCP vs A2A**：
> - MCP 标准化 **model → tool 调用**
> - A2A 标准化 **agent ↔ agent 通信**
> - AGP 标准化 **agent 组件如何随时间演化**

## 方法概述

### 核心思想
把"演化对象"（what evolves）与"演化机制"（how evolution occurs）解耦。RSPL 定义可演化基底，SEPL 定义演化逻辑，二者通过标准化接口耦合。

### 方法框架

#### 整体架构
![[architecture_page1.png|800]]

> 图1：Autogenesis 协议与系统架构。RSPL 作为演化基底，SEPL 作为演化逻辑，AGS 是其上的多智能体实例化。

#### 模块1：RSPL — 资源协议层（演化基底）

**五类资源实体**（minimal yet expressive common denominator）：
| 类型 | 含义 |
|---|---|
| Prompt (instructions) | 指令资源 |
| Agent (decision policies) | 决策策略资源 |
| Tool (actuation interfaces) | 致动接口，含本地 code 工具、MCP 工具、agent skills |
| Environment (task/world dynamics) | 任务/世界动力学 |
| Memory (persistent state) | 持久化状态 |

**关键约束**：RSPL 资源是**被动的**——不封装优化逻辑、不能自修改、只通过受控接口被上层调用改变状态。

**四大基础设施服务**：
1. **Model Manager**：跨 Anthropic/OpenAI/Google/xAI/OpenRouter 标准化 LLM 调用，支持 routing/fallback
2. **Version Manager**：不可变快照 + 版本血缘，支持 rollback/branching/auditability
3. **Dynamic Manager**：运行时序列化与热替换资源配置，无需重启
4. **Trace Manager**：细粒度执行 trace，用于可解释性/调试/回顾式优化

**形式化定义**（Definition 3.1–3.3）：

资源实体：
$$e_{\tau,i}=(n_{\tau,i},\,d_{\tau,i},\,\phi_{\tau,i},\,g_{\tau,i},\,m_{\tau,i})$$
其中 $\tau \in \mathcal{T}=\{\text{Prompt},\text{Agent},\text{Tool},\text{Env},\text{Mem}\}$，$g_{\tau,i}\in\{0,1\}$ 为可演化标记。

注册记录：
$$c_{\tau,i}=(e_{\tau,i},\,v_{\tau,i},\,\eta_{\tau,i},\,\theta_{\tau,i},\,\mathcal{F}_{\tau,i})$$
其中 $v$ 为版本、$\eta$ 为实现描述符、$\theta$ 为实例化参数、$\mathcal{F}$ 为导出表示（function-calling schema 等）。

协议注册资源：
$$r_{\tau}=(\mathcal{C}_{\tau},\,\mathcal{M}_{\tau},\,\mathcal{A}_{\tau})$$
$\mathcal{M}_{\tau}$ 为 context manager（管理记录集合 + 版本血缘 + 生命周期操作），$\mathcal{A}_{\tau}$ 为 server-exposed interface（统一外部接口）。

Context Manager API：`init / build / list / get / update / restore / run / save_to_json / load_from_json / save_contract / load_contract`。

#### 模块2：SEPL — 自演化协议层（演化逻辑）

**Evolvable Variable Set（Definition 3.4）**：
$$\mathcal{V}_{\text{evo}}=\Bigl(\bigcup_{\tau\in\mathcal{T}}\mathcal{E}_{\tau}\Bigr)\cup\{y\}$$
其中 $y$ 封装执行 artifact（最终输出 + 推理 trace），每个 $v \in \mathcal{V}_{\text{evo}}$ 带可学习约束 $g_v\in\{0,1\}$，定义可训练子空间：
$$\Theta=\{v\in\mathcal{V}_{\text{evo}}\mid g_v=1\}$$

**SEPL Operator（Definition 3.5）**：
$$f:\mathcal{V}_{\text{evo}}\times\mathcal{P}_{\text{in}}\rightarrow\mathcal{V}'_{\text{evo}}\times\mathcal{P}_{\text{out}}$$
操作符是可组合的：$f_n\circ\cdots\circ f_1$。$\mathcal{P}$ 为消息空间（trace/hypothesis/gradient/reward 信号）。

**演化环（Evolutionary Loop）**：
$$\bigl(\mathcal{V}_{\text{evo}}^{(t+1)},\,\mathcal{P}^{(t+1)}\bigr)=(f_n\circ\cdots\circ f_1)\bigl(\mathcal{V}_{\text{evo}}^{(t)},\,\mathcal{P}^{(t)}\bigr)$$

**Reflection Optimizer 实例化五操作符**：
1. **Reflect** $\rho$：trace + 当前 state → 因果失败假设
2. **Select** $\sigma$：从 state 与假设中选目标实体，生成修改提案
3. **Improve** $\iota$：通过 RSPL 接口应用提案 → 候选 state
4. **Evaluate** $\varepsilon$：对候选打分（目标 + 安全不变量）
5. **Commit** $\kappa$：条件接受或回滚

SEPL 同样容纳 TextGrad（textual gradient）与 GRPO/Reinforce++（policy-gradient）作为替代实例化。

#### 模块3：AGS — Autogenesis System（协议实例化）

**Bus 交互模型**：planning agent + 所有 sub-agent 注册为 Agent Bus 的一等参与者，所有通信经 bus message 中介——松耦合、透明可观测、可并发，任何参与者可被替换/演化而不破坏整体。

**三机制交织**：
1. **Plan Generation**：planning agent 只负责规划协调，产出 `plan.md`（任务描述 / todo / flowchart / 执行历史 / 结果摘要），独立子任务并发、依赖子任务串行
2. **Concurrent Sub-Agent + Iterative Re-planning**：sub-agent 独立从 RSPL registry 检索 prompt/tool，执行后写共享 memory；planning agent 收集输出 → 更新 plan → 决定是否再分解。也支持 **agent-as-tool** 组合
3. **Self-Evolution**：执行 trace 信号"可纠正失败/次优"时触发 SEPL loop，reflection optimizer 以 versioned RSPL transition 提交修改，成功 update 立即对所有 sub-agent 可用

### 关键创新

1. **What evolves vs How evolution occurs 解耦**——RSPL/SEPL 两层协议化，使自演化从 ad hoc 工程变成可标准化的协议对象
2. **五类资源统一为协议注册实体**——Prompt/Agent/Tool/Env/Memory 全部带显式状态/生命周期/版本化接口，超越 MCP/A2A 的单一层标准化
3. **闭环操作符代数**——typed/composable operator 把状态变更变成可审计、可逆、safe-by-construction 的代数操作

## 实验结果

### 数据集
- **科学与数学**：GPQA-Diamond（198 题）、AIME24/AIME25（各 30 题）
- **通用 agent**：GAIA（Validation 165 / Test 300，三级难度）、HLE（专家级超难问题）
- **自演化代码**：自建 LeetCode benchmark（100 题最近发布，5 语言：Python3/C++/Java/Go/Kotlin）

### 实验设置
- **演化策略**：Prompt-Evo / Solution-Evo / Agent-Evo / PS-Joint-Evo（联合）
- **模型**：gemini-3.1-pro-preview（sub-agent $m=20$）、planning agent $m=30$；跨模型对比 gpt-4.1 / claude-sonnet-4.5 / gemini-3-flash-preview / grok-4.1-fast
- **judge**：HLE 用 o3-mini 作为 judge
- **reflection 预算**：最多 3 轮

### 主要结果

#### 科学与数学 benchmark

![[comparison_evolving_matrics_page1.png|800]]

> Table 2：科学与数学 benchmark 上不同演化策略跨模型对比。

**四点观察**：
1. **自演化一致增益，弱模型增益更大**：gpt-4.1 在 AIME24 上 PS-Joint-Evo +71.4%、AIME25 +66.7%；claude-sonnet-4.5 +13.0%/+22.7%；强模型 gemini-3-flash 也获得 +2.3%/+12%/+12%
2. **PS-Joint-Evo 优于单策略**：gpt-4.1 AIME24 Prompt-Evo 33.3% / Solution-Evo 36.7% / PS-Joint-Evo 40.0%——prompt 与 solution refinement 互补
3. **数学 > 科学 QA**：AIME 增益 > GPQA，长程符号推理暴露更多可反思的中间失败点
4. **天花板效应**：grok-4.1-fast AIME24 vanilla 96.7% 已近饱和，演化无增益；但 GPQA/AIME25 仍有 +7.2%/+7.4%

#### 通用 agent benchmark（GAIA / HLE）

**GAIA**：AGS Test 89.04%、Validation **93.33%**（同级 backbone 系统中最佳之一）
- Agent-Evo 相对 vanilla 在 Test 上平均 +12.6%，且难度越高增益越大（Level 1 +8.2% → Level 3 +33.3%）

**HLE**：AGS 排名第二，仅次 Claude Mythos Preview（更强 backbone）

![[hle_benchmark_page1.png|600]]

> HLE benchmark 结果：AGS 在同 backbone 系统中竞争力强。

#### 自演化代码 benchmark（LeetCode，5 语言）

![[evocodebench_page1.png|800]]

> Table 3：LeetCode 自演化代码 agent benchmark，Solution-Evo 跨 5 语言对比 vanilla。

![[leetcode_tags_distribution_page1.png|600]]

> LeetCode 题目标签分布（自建 benchmark）。

**三点发现**：
1. **功能正确性一致提升**：Solution-Evo 跨 5 语言 pass rate +10.1–26.7%，编译/运行/答案错误降至近零
2. **执行引导演化提升效率**：runtime 在所有语言下降（Python3 −7.8%，编译语言 −19.8–46.4%）；内存在多数编译语言降 4.8–16.6%
3. **相对人类更具竞争力**：runtime beats 编译语言最多 +30.8%；memory beats 4/5 语言 +7.0–23.5%

## 深度分析

### 研究价值评估

#### 理论贡献
- **协议层标准化**：首次为 agent 自演化定义协议层标准（RSPL+SEPL），把"agent 组件如何随时间演化"提升到与 MCP/A2A 同级的协议地位
- **可演化变量统一抽象**：variable lifting 把异构资源投影到统一 evolvable variable 空间 + learnability mask，形式化可训练子空间
- **操作符代数**：typed/composable SEPL operator 把状态变更变成可审计、可逆、safe-by-construction 的代数操作

#### 实际应用价值
- **多 agent 自演化系统**：AGS 实例化展示协议可行性，GAIA/HLE 上竞争力强
- **跨优化策略兼容**：同一 SEPL 接口容纳 reflection / TextGrad / GRPO / Reinforce++，降低切换优化器成本
- **多语言代码自演化**：LeetCode 5 语言一致增益，证明协议对异构资源通用

#### 领域影响
- **短期**：为自演化 agent 系统提供可复用协议骨架
- **中期**：与 AHE 等工程层工作互为印证，推动 L4 协议化 + 可观测性路线成熟
- **长期**：可能成为自演化 agent 的"HTTP"——跨系统互操作的基础协议

### 方法优势详解

#### 优势1：Decoupling — 资源独立管理
- **描述**：prompt/tool/memory 等作为协议注册实体独立管理，而非紧耦合代码
- **技术基础**：RSPL 五类实体 + context manager + server interface
- **对比**：MCP/A2A 把资源视为调用端点，无统一生命周期管理

#### 优势2：Safety & Auditability — 版本血缘 + 回滚
- **描述**：每次状态转移产生不可变快照，支持 rollback/branching/auditability
- **技术基础**：Version Manager + SEPL 的 commit/rollback 操作符
- **对比**：MCP/A2A 无原生版本血缘

#### 优势3：Formalism — 闭环操作符接口
- **描述**：reflect/select/improve/evaluate/commit 五操作符把启发式修改转成严谨控制环
- **技术基础**：SEPL 操作符代数 + 演化环公式
- **对比**：现有自演化框架（EvoAgentX、Hermes）直接 apply update，无 lifecycle control / version tracking / rollback

### 局限性分析

#### 局限1：演化效率-有效性权衡未系统分析
- **描述**：自演化引入额外推理轮次，增加延迟与 token 消耗
- **影响**：严格预算约束下的效率-有效性权衡留作 future work
- **可能解决**：自适应触发（confidence/difficulty based）而非固定预算

#### 局限2：Environment/Memory 演化未独立消融
- **描述**：实验聚焦 Prompt-Evo / Solution-Evo / Agent-Evo，Env/Memory 演化已实现但未作为独立消融目标
- **影响**：五类资源中只验证了三类
- **可能解决**：补齐 Env-Evo / Memory-Evo 消融

#### 局限3：行为漂移风险
- **描述**：演化目标误设或 reward 噪声可能导致 unintended behavioral drift
- **影响**：version control + rollback 提供基本保障，但严格 alignment 验证仍是 open challenge
- **可能解决**：引入 alignment verifier 或 human-in-the-loop checkpoint

#### 局限4：实验规模相对有限
- **描述**：LeetCode 100 题、AIME 各 30 题，规模较小
- **影响**：方差较大，部分增益需更大规模验证

### 适用性与场景分析

#### 适用场景
- **需要协议层标准的自演化系统**：多团队/多系统互操作
- **多优化策略兼容**：reflection / TextGrad / GRPO 切换
- **多语言/多资源类型**：异构资源统一管理

#### 不适用场景
- **单一优化策略、小规模 agent**：协议开销不划算
- **强 alignment 要求场景**：当前 rollback 不够，需更强 guardrail
- **预算极紧场景**：多轮演化延迟显著

## 与相关论文对比

### [[Agentic_Harness_Engineering_AHE|AHE]] - 工程层互补
- **差异**：AHE 在 coding-agent harness 上工程实例化可观测性驱动闭环；AGP 提供协议层形式化
- **互补性**：AGP = 协议（what/how 解耦），AHE = 工程（observability 三支柱 + 可证伪契约）。AHE 的 manifest 可视为 SEPL commit/evaluate 的工程强化版（多了 self-declared prediction）
- **关系**：同属 L4 协议化/可观测性驱动路线，二者结合是完整形态

### MCP / A2A - 协议层对比（Appendix C Table 5）

| 维度 | AGP | A2A | MCP |
|---|---|---|---|
| 协议焦点 | 自演化 agent 系统 | 多 agent 协作 | 工具 |
| 实体范围 | Prompt/Agent/Tool/Env/Memory | Agent/Tool | Tool |
| Lifecycle Ops | ✓ | △ | × |
| Versioning & Rollback | ✓ | × | × |
| Closed-Loop Evolution | ✓ | × | × |
| Operatorized Updates | ✓ | × | × |
| Scalability | $O(\log n)$ | $O(n^2)$ | $O(n)$ |

### TextGrad / GRPO / Reinforce++ - 优化策略层
- **差异**：这些是具体优化算法，AGP 是容纳它们的协议层
- **关系**：SEPL operator 接口可实例化 TextGrad（textual gradient）/ GRPO（policy-gradient），AGP 提供统一骨架

## 技术路线定位

### 所属技术路线
本文属于 **L4 协议化自演化** 路线，核心特征：
- **协议层标准化**：把自演化从 ad hoc 工程提升到协议地位
- **What/How 解耦**：RSPL（基底）/ SEPL（逻辑）分层
- **形式化操作符**：typed/composable operator 代数
- **跨优化策略兼容**：reflection / TextGrad / RL 统一接口

### 技术路线发展历程
```
MCP（工具调用协议）→ A2A（agent 通信协议）→ 【AGP: 自演化协议】→ 协议化 + 可观测性工程融合（AHE × AGP）
```

### 本文在技术路线中的位置
- **承上**：继承 MCP/A2A 的协议化思想、TextGrad/GRPO 的优化算法
- **启下**：为 AHE 等工程层工作提供协议骨架；为多 agent 自演化系统提供可复用基础
- **关键节点**：首个把"agent 组件如何随时间演化"提升到协议层标准的工作

## 未来工作建议

### 作者建议的未来工作
1. **效率-有效性权衡**：严格预算约束下的系统分析
2. **Environment/Memory 演化消融**：已实现未评估，留作 future work
3. **Alignment 验证**：rigorous alignment verification for broader deployment

### 基于分析的延伸方向
1. **AGP × AHE 融合**：把 AHE 的 file-level workspace + manifest 升级为 RSPL/SEPL 协议资源，获得跨系统互操作 + 可证伪契约
2. **自适应演化触发**：基于 confidence / task difficulty 的自适应演化预算分配
3. **多系统协议互操作**：推动 AGP 成为自演化 agent 的"HTTP"，跨团队复用
4. **Alignment Verifier**：在 SEPL Commit 前加 alignment 验证操作符

### 改进建议
1. **补齐 Env/Memory 消融**：验证五类资源演化的完整效果
2. **更大规模实验**：扩大 LeetCode / AIME 规模，降低方差
3. **效率优化**：演化轮次自适应，避免固定 3 轮的浪费

## 我的综合评价

### 价值评分

#### 总体评分
**8.0/10** — L4 协议化路线的开创性工作。把"agent 组件如何随时间演化"提升到协议层标准，RSPL/SEPL 两层解耦 + 操作符代数形式化程度高；跨 5 benchmark 一致增益证明协议实用性。略逊于 AHE 的地方在于工程可观测性深度（无 self-declared prediction + 下轮验证）与实验规模。

#### 分项评分

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 8.5/10 | 协议层标准化首创 + What/How 解耦 + 操作符代数形式化 |
| 技术质量 | 8/10 | RSPL/SEPL 形式化完整，但 Env/Memory 消融缺失 |
| 实验充分性 | 7.5/10 | 5 benchmark 覆盖广，但部分规模小（AIME 30 题） |
| 写作质量 | 8/10 | 结构清晰，协议对比表与形式化定义完备 |
| 实用性 | 8/10 | AGS 实例化可用，跨优化策略兼容降低切换成本 |

### 突出亮点
- **协议层标准化**：AGP vs MCP/A2A 的定位清晰且互补
- **What/How 解耦**：RSPL/SEPL 两层协议化，形式化程度高
- **跨优化策略兼容**：reflection / TextGrad / GRPO 统一在 SEPL 接口下

### 重点关注
- RSPL 五类资源 + 四大基础设施服务的形式化定义
- SEPL 操作符代数与演化环公式
- AGP vs MCP/A2A 协议对比（Table 5）

### 可借鉴点
- **variable lifting + learnability mask**：把异构资源投影到统一可演化空间
- **context manager API**：`init/build/list/get/update/restore/run/save/load` 可直接复用
- **bus 交互模型**：planning agent + sub-agent 一等参与者，松耦合可演化

### 批判性思考
- **协议层 vs 工程层**：AGP 提供协议但缺少 AHE 式的可证伪契约（manifest + 下轮验证），commit/rollback 较"被动"
- **Env/Memory 演化未消融**：五类资源只验证了三类，协议完整性有待补齐
- **实验规模**：AIME 30 题、LeetCode 100 题方差较大，需更大规模验证
- **效率-有效性权衡未系统分析**：多轮演化延迟与 token 成本未深入

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[Agentic_Harness_Engineering_AHE|AHE]] — 工程层互补：AHE 实例化可观测性驱动闭环，AGP 提供协议骨架
- MCP — 协议对比：MCP 标准化 model→tool，AGP 标准化组件演化
- A2A — 协议对比：A2A 标准化 agent 间通信，AGP 标准化组件演化

### 背景相关
- TextGrad — SEPL 可实例化的优化策略之一
- GRPO / Reinforce++ — SEPL 可实例化的 RL 优化策略
- EvoAgentX / Hermes Agent — 自演化框架对比，AGP 提供协议层标准

### 后续工作
- AGP × AHE 融合（协议化 + 可观测性工程）
- Environment/Memory 演化独立消融
- Alignment Verifier 操作符

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2604.15034)
- [GitHub 代码](https://github.com/DVampire/Autogenesis)
- [HTML 全文](https://arxiv.org/html/2604.15034v5)

> [!tip] 关键启示
> 自演化需要协议层标准。把"什么在演化"（RSPL）与"如何演化"（SEPL）解耦，用 typed/composable operator 代数管控状态变更，自演化才能 composable、auditable、systematically reproducible。

> [!warning] 注意事项
> - AGP 的 commit/rollback 是被动的，缺少 AHE 式的 self-declared prediction + 下轮验证
> - Environment/Memory 演化已实现但未独立消融，协议完整性有待补齐
> - 多轮演化延迟与 token 成本未系统分析，严格预算场景需自适应触发

> [!success] 推荐指数
> ⭐⭐⭐⭐ 强烈推荐。L4 协议化路线的开创性工作，与 AHE 互为印证，共同定义了 L4 "协议化 + 可观测性驱动"路线的完整形态。
