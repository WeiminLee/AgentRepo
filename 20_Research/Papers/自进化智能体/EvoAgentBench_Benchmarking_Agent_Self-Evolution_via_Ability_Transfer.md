---
date: "2026-08-12"
paper_id: "2607.05202"
title: "EvoAgentBench: Benchmarking Agent Self-Evolution via Ability Transfer"
authors: "Xingze Gao, Chuanrui Hu, Hongda Chen, Pengfei Yao, Zhao Wang, Yi Bai, Zhengwei Wu, Yunyun Han, Xiaofeng Cong, Jie Gui, Yafeng Deng, Teng Li"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Benchmark
  - Ability-Transfer
  - Skill-Transfer
  - Self-Evolution
  - Procedure-Reuse
  - Trace-Grounded
  - Ability-Graph
quality_score: "8.5/10"
related_papers:
  - "[[Memento_Skills_Let_agents_design_agents|Memento-Skills]]"
  - "[[Trace2Skill_Distill_trajectory-local_lessons_into_transferable_agent_skills|Trace2Skill]]"
  - "[[SkillLearnBench_Benchmarking_continual_learning_methods_for_agent_skill_generation|SkillLearnBench]]"
created: "2026-08-12"
updated: "2026-08-12"
status: analyzed
---

# EvoAgentBench: Benchmarking Agent Self-Evolution via Ability Transfer

## 基础信息
- **论文ID**：arXiv:2607.05202
- **作者**：Xingze Gao（安徽大学 & EverMind）, Chuanrui Hu（EverMind, 项目负责人）, Hongda Chen（EverMind & 东南大学）, Pengfei Yao, Zhao Wang, Yi Bai, Zhengwei Wu, Yunyun Han, Xiaofeng Cong（东南大学）, Jie Gui（东南大学）, Yafeng Deng（EverMind, 共同通讯）, Teng Li（安徽大学, 共同通讯）
- **机构**：安徽大学、EverMind（山达集团）、东南大学
- **发布时间**：2026-07-06
- **会议/期刊**：--
- **链接**：[arXiv](https://arxiv.org/abs/2607.05202) | [PDF](https://arxiv.org/pdf/2607.05202) | [HuggingFace](https://huggingface.co/datasets/EverMind-AI/EvoAgentBench)

## 摘要

### 英文摘要
Agent self-evolution in long-horizon LLM systems is largely procedural: useful experience is not merely stored information, but reusable procedures for searching, debugging, and verification. Yet current evaluations do not isolate this form of transfer. Agent benchmarks test single-episode task solving; memory benchmarks target information retention rather than procedural reuse. We introduce EvoAgentBench, a benchmark for agent self-evolution via Ability-guided transfer across four agentic domains: web research, algorithmic reasoning, software engineering, and knowledge work. EvoAgentBench extracts trace-grounded Abilities from agent executions, canonicalizes them into operational units, and builds domain-specific Ability Graphs linking tasks that share procedural overlap. By design, every test task is backed by verified training-side Ability support. Across a 528/267 train/test split, two scaffolds, and three backbones, curated Ability content transfers reliably across model families, but no current automatic method sustains positive gain in all settings. EvoAgentBench shifts self-evolution evaluation from aggregate accuracy comparison to fine-grained diagnosis of experience encoding, routing, and uptake. The benchmark is publicly available at https://huggingface.co/datasets/EverMind-AI/EvoAgentBench.

### 中文翻译
Agent 自进化的核心是**程序性知识**的复用——有用的经验不只是"记住的信息"，而是搜索、调试、验证等**可复用的操作流程**。但现有评测无法隔离这种"轨迹到流程"的迁移能力：任务基准测的是单次任务求解，记忆基准测的是信息保留而非流程复用。我们引入 EvoAgentBench，一个面向 agent 自进化的基准，覆盖四个领域（网页研究、算法推理、软件工程、知识工作），从 agent 执行轨迹中提取**有轨迹依据的 Ability**，规范化为可操作单元，构建领域专用的 Ability Graph 来连接共享程序结构的任务。每一个测试任务都经过验证训练侧 Ability 支撑。528/267 训练/测试分割，两个 scaffold、三个 backbone 上的实验表明：人工策划的 Ability 内容能可靠跨模型迁移，但**目前没有任何一种自动方法能在所有设置下持续获得正收益**。EvoAgentBench 将自进化评测从"总正确率对比"升级为对经验编码、路由和吸收的细粒度诊断。

## 1. 解决什么问题？

### 背景
想象一个 agent 昨天成功解决了一个"搜索→验证→汇总"的网页研究任务，今天又遇到了一个类似但不同的研究任务。理想情况下，它应该能复用昨天学到的"先搜索再交叉验证"这套流程，而不是从头开始推理。这就是**自进化（self-evolution）**的核心想法：让 agent 从过去的执行经验中提炼出可复用的操作流程，变得越来越好。

但问题是：**我们怎么知道 agent 真的在进化？** 现有的评测方式存在严重盲区。

### 问题是什么
现有评测有三个层次的结构性盲区：

1. **任务基准（SWE-bench、WebArena、BrowseComp-Plus 等）**：只测 agent 能不能解决单次任务，完全不测"经验是否转化为了可复用的能力"。你今天刷了 100 道题，明天遇到一道类似的题，如果还是从零开始推理，那"自进化"就是空谈。

2. **记忆基准（LongMemEval、LoCoMo 等）**：只测信息能不能被记住和检索（"上次看的那篇论文作者是谁？"），不测这些信息能不能被转化为**操作流程**（"上次那个搜索策略这次能用吗？"）。

3. **自进化基准（StreamBench、LifelongAgentBench、SEA-Eval 等）**：测的是 skill library 随任务序列的增长，但把 artifact 质量、任务顺序、检索策略、scaffold 动态全部混在一起，无法区分"是经验好还是检索好"。技能基准（SkillsBench、SkillLearnBench）测的是技能质量，但局限在单个任务内，不测跨任务迁移。

**一句话总结**：没有人测过"agent 能不能把过去的执行轨迹（trajectory）转化为未来可复用的操作流程（procedure）"。这就是 EvoAgentBench 要解决的核心问题。

### 核心矛盾
评测"轨迹→流程"迁移面临一个内在矛盾：测试任务必须和训练任务**足够相关**才能有可迁移的流程，但又必须**足够不同**才能排除"背答案"——这是一个典型的"既要相关又要不同"的张力。EvoAgentBench 用一条结构原则统一解决：**ability-supported yet instance-disjoint**（有 Ability 支撑但实例不重复）。

## 2. 用了什么方法？

### 核心思想
**30 秒版本**：测的不是"这道题你做没做过"，而是"上次你学到的搜索/调试/验证方法，这次能不能用上"。通过构建 Ability Graph 来保证训练任务和测试任务共享程序能力（Ability）但实例不重复，实现可控的"轨迹→流程"迁移评测。

### 方法架构

EvoAgentBench 的构建分为三个阶段：

![[fig1_pipeline.png|1055]]

> 图1：EvoAgentBench 构建流水线。**阶段1**：多个 backbone 在四个领域的无技能执行产生轨迹池，识别可复用片段。**阶段2**：原始 Ability 卡片通过 embedding 分块、LLM 裁决和专家审核合并为规范族（Method、Guard 或 Workflow 三种角色）。**阶段3**：任务-Ability 图被划分为社区，约束采样保证每个测试任务都有训练侧 Ability 支撑。

#### 阶段1：多 Backbone 轨迹收集（Multi-Backbone Trace Collection）

这不是简单的"跑一遍 agent 收集结果"。EvoAgentBench 使用了三个构造 backbone（Kimi-K2.5、GLM-5.1、DeepSeek-V3.2）和两个 scaffold（OpenClaw、Nanobot），每个任务每个 backbone 跑 4 次（2 scaffold × 2 次），总共 2,516 个任务产生 7,326 条原始 Ability 卡片。

关键设计：**跨 backbone 对比提取**。Extractor 不是单看一条轨迹，而是**联合比较**同一任务在多个 backbone 上的成功和失败执行，识别出"哪些操作区分了可靠完成和脆弱尝试"，抽取可复用的程序模式。这种跨 backbone 聚合减少了对单一模型捷径或工具使用习惯的依赖。

#### 阶段2：Ability 提取与规范化（Ability Extraction & Canonicalization）

Extractor $E_\phi$ 使用 Claude Sonnet 4.6，对每个任务联合读取任务描述、参考答案和所有构造 backbone 的轨迹，产生任务局部的原始 Ability 卡片。

每条原始 Ability 卡片 $a = (\gamma_a, \pi_a, E_a, \partial_a, \rho_a)$ 包含五个字段：

| 字段 | 含义 | 示例 |
|------|------|------|
| $\gamma_a$ Trigger | 触发条件 | "当任务涉及大规模字符串循环移位计数时" |
| $\pi_a$ Procedure | 可复用流程 | "用 KMP/Z-algorithm 替代 O(n²) 切片" |
| $E_a$ Evidence | 轨迹证据 | 链接到具体轨迹片段和验证结果 |
| $\partial_a$ Boundary | 适用边界 | "禁止在移位循环内做 O(n) 子串提取" |
| $\rho_a$ Role | 角色 | Method（主要求解）/ Guard（纠正）/ Workflow（执行控制） |

然后通过**三阶段规范化**将原始卡片合并为规范 Ability：
1. **Embedding 分块**：用 Gemini Embedding 001 做余弦相似度召回（阈值 0.82-0.85），仅作为候选对筛选，不作为合并标准
2. **三法官裁决**：每对候选由三个构造 backbone（Kimi-K2.5、GLM-5.1、DeepSeek-V3.2）独立判断是否"操作等价"——要求**同角色、兼容触发、等价流程、相同成功机制、兼容边界**。全票通过自动接受，否则由人类专家审核
3. **组级一致性检查**：合并链接的传递闭包必须内部一致，否则拆分为更细粒度单位

这种保守的规范化策略确保了 Ability 的**操作语义精确性**——不是"都涉及搜索"就合并，而是要求"搜索策略、验证方式、适用边界都等价"。

#### 阶段3：Ability Graph 构建与分割（Ability Graph Construction & Split）

为每个领域构建无向图 $G_d = (V_d, E_d)$：
- 节点是任务
- 边表示两个任务共享至少一个 edge-eligible Ability（至少两个任务支持、操作上仍具体）
- 用 Louvain 社区检测划分局部程序重叠区域

**Ability-Aware 转移分割**的关键约束：
$$\forall t \in D_{\text{test}}, \exists f \in F(t) \text{ 使得 } |\{t' \in D_{\text{train}} : f \in F(t')\}| > 0$$
即每个测试任务都至少有一个 Ability 族在训练集中有代表。

最终分割：528 训练任务 / 267 测试任务，零不支撑测试任务。

### 关键创新

1. **"Ability-supported yet instance-disjoint"原则** — 解决了自进化评测的核心矛盾。不是简单的随机分割或按任务类型分割，而是通过 Ability Graph 保证"有可迁移的程序能力，但实例不重复"。这是对整个自进化评测范式的重新定义。

2. **Trace-Grounded Ability 提取** — 不从 benchmark 标签或领域元数据出发，而是从 agent 实际执行轨迹中提取操作单元。多 backbone 联合对比进一步减少了单一模型偏差。这比人工标注"这个任务需要什么能力"更贴近 agent 真实行为。

3. **保守三法官规范化（Conservative 3-Judge Canonicalization）** — 用三个独立 LLM 裁决操作等价性，非全票通过必须人类专家审核。embedding 相似度仅用于候选筛选，不作为合并标准。这种设计优先保证 Ability 的**操作语义纯度**而非覆盖面。

4. **三级诊断框架（Encoding → Routing → Uptake）** — 不是简单地报"方法 A 比方法 B 好 X%"，而是将自进化拆解为三个可诊断环节：经验编码（trajectory → artifact）、路由（matching artifact to task）、吸收（agent actually using the artifact）。这为方法论改进提供了明确的诊断路径。

### 数学公式

**基准形式化**：

设 $D_{\text{train}}$ 和 $D_{\text{test}}$ 为训练和测试分割。自进化方法 $m$ 仅接收训练侧证据——任务提示、验证器结果、元数据和训练轨迹——产生进化状态 $z_m$（如 skill library、case bank、workflow set 或 evolved prompt）。

设 $r_0(x)$ 为无进化基线分数，$r_m(x)$ 为应用方法 $m$ 后的分数。主要观测指标是平均转移增益：

$$\Delta_m = \frac{1}{|D_{\text{test}}|} \sum_{x \in D_{\text{test}}} (r_m(x) - r_0(x))$$

在每个 agent-backbone 设置内，任务描述、工具集、评分合约、超时和基础 agent 配置固定不变，方法仅在"构建什么进化状态"和"如何在测试时应用该状态"上有所不同。

## 3. 实验怎么设计的？

### 数据集

EvoAgentBench 覆盖四个长时域 agent 领域：

| 领域 | 来源数据集 | 训练任务 | 测试任务 | 典型可复用流程 |
|------|-----------|---------|---------|--------------|
| 网页研究（Web Research） | BrowseComp-Plus | 154 | 65 | 搜索策略、交叉验证 |
| 算法推理（Algo. Reasoning） | LiveCodeBench V6 | 182 | 86 | 算法设计模式、调试策略 |
| 软件工程（Software Eng.） | SWE-Bench Verified | 87 | 56 | 仓库级修复流程 |
| 知识工作（Knowledge Work） | GDPVal | 105 | 60 | 工件构建、验证工作流 |

总计 528 训练 / 267 测试，完整 Ability Graph 包含 1,108 个任务、170 个规范 Ability 族。

### 基线方法

| 方法 | 类型 | 进化状态 | 路由方式 |
|------|------|---------|---------|
| **Vanilla** | 基线 | 无进化状态 | -- |
| **Memento** | 自动 | 保留训练案例（query, plan, outcome） | embedding 相似度检索 |
| **ReasoningBank** | 自动 | 蒸馏推理记忆池 | 策略相似度检索 |
| **GEPA** | 自动 | 进化的单一 prompt | 无检索（广播） |
| **Anchor Skill**† | 诊断参考 | 规范 Ability 族技能 | curator-side Ability 标签路由 |

† Anchor Skill 使用 curator 侧 Ability 标签（对自动方法不可见），但技能内容**仅来自训练侧证据**。其构造 backbone 与评估 backbone 不重叠，因此测的是"Ability 内容是否原则上能跨模型迁移"。

### 评估设置

- **2 个 scaffold**：OpenClaw（26 工具）、Nanobot（7 工具）
- **3 个 backbone**：Qwen3.5-27B、Qwen3.5-397B、Gemma-4-31B
- **6 个 scaffold-backbone 组合**，每个设置 3 次独立运行取平均
- 各领域使用原生指标：BrowseComp-Plus 用 LLM-as-judge，SWE-Bench Verified 用隐藏测试套件 resolve rate，LiveCodeBench 用隐藏测试用例 pass@1，GDPVal 用参考基准 LLM 评判

### 评估指标

- **领域准确率**：各领域原生指标
- **平均转移增益 $\Delta$**：四领域等权平均（$\Delta_m = \frac{1}{|D_{\text{test}}|} \sum (r_m(x) - r_0(x))$）
- **交互成本**：相对于 Vanilla 的 agent turn 数变化百分比（$\Delta T\%$），分全任务/已解决/未解决三类报告

### 主要结果

实验的核心发现是**能力门槛的分层揭示**，而非"谁赢了"：

| 方法 | Qwen3.5-27B $\Delta$ | Qwen3.5-397B $\Delta$ | Gemma-4-31B $\Delta$ | 负迁移单元数 |
|------|---------------------|----------------------|---------------------|------------|
| Memento | -2.4 | +1.5 | -0.7 | 9 |
| ReasoningBank | +3.6 | +2.4 | +0.4 | 6 |
| GEPA | +1.2 | +3.5 | +5.7 | 4 |
| **Anchor Skill**† | **+7.5** | **+10.5** | **+5.8** | **0** |

**关键发现**：

1. **Ability 内容能跨模型迁移**：Anchor Skill 在所有 24 个方法-领域-设置单元中都是正的（因为构造 backbone 与评估 backbone 不重叠）。这证实了 Ability Graph 的 train-side support 确实足以驱动跨模型族的迁移。

2. **自动方法仍然脆弱**：每个自动方法在至少一个设置中出现负迁移。最惊人的案例是 Memento 在 Nanobot / Qwen3.5-27B / SWE 上下降 **-36.3 分**——检索到的案例不仅没帮上忙，反而严重误导了 agent。

3. **范式级失败模式**：失败不是随机的，而是系统性的：
   - **Memento** 依赖表面相似度检索，容易灾难性误匹配
   - **ReasoningBank** 蒸馏了一层抽象，减少了对表面相似度的依赖，但增益仍然温和（+0.4 到 +3.6）
   - **GEPA** 消除了检索，但单个 prompt 无法适应多领域需求，出现领域级回归（如 OpenClaw / Qwen3.5-27B / KW 上 -12.3）

4. **规模不保证迁移**：GEPA 在 Gemma-4-31B 上几乎追平 Anchor（+5.7 vs +5.8），但在两个 Qwen backbone 上明显更弱；Memento 在 Qwen3.5-27B 上为负（-2.4），在 Qwen3.5-397B 上为正（+1.5）。单一设置评测不可靠。

## 4. 消融实验与结论

### 消融设计

EvoAgentBench 的"消融"不是传统意义上的"拿掉某个模块"，而是通过**范式级诊断**来揭示不同自进化方法的失败模式。三个自动方法代表了三种不同的经验编码和路由范式：

- **Memento**：原始案例 + 表面相似度检索 → 测"粗糙检索"的脆弱性
- **ReasoningBank**：抽象策略 + 策略相似度检索 → 测"抽象层"能否缓解表面依赖
- **GEPA**：单一进化 prompt + 无检索广播 → 测"无适配"的局限性

对照 Anchor Skill（curator-side 提取 + 精确路由），可以诊断瓶颈在编码、路由还是吸收。

### 关键结论

1. **瓶颈在 method-side 编码和路由，而非训练侧信息不足**：$D_{\text{train}}$ 包含 Anchor 技能编码的程序信息，但自动方法无法可靠地提取和路由同等质量的内容。实验协议反而**有利于**自动方法——它们的训练经验来自与测试时相同的 scaffold-backbone 对，而 Anchor 的内容来自不相交的构造 backbone。

2. **成本-准确率解耦**：交互成本不是准确率的可靠代理。Anchor 在 Qwen backbone 上节省 turns（已解决任务上节省高达 -13.6%），而 Memento 在已解决任务上经常增加 turns（如 +39.4%），说明通用或误匹配的 artifact 增加了开销而不缩短探索。**成本-准确率必须联合报告**。

3. **负迁移是真实存在的**：注入的 artifact 不仅没帮助，反而损害了性能。这揭示了自进化方法的一个关键安全要求：**必须有"不注入比注入错误的更安全"的机制**。

4. **范式级失败模式可诊断**：三种自动方法的失败模式与其范式设计一致——Memento 的检索灾难、ReasoningBank 的温和但不惊人的增益、GEPA 的领域级回归——说明 EvoAgentBench 确实能诊断"瓶颈在哪里"，而不仅是"谁更好"。

## 5. 借鉴价值

### 对该领域的贡献

1. **定义了自进化评测的新范式**：从"总正确率对比"升级为"experience encoding → routing → uptake"三级诊断。这是自进化评测从"能不能进化"到"哪里进化不了"的质变。

2. **Ability Graph 作为通用评测基础设施**：不与特定方法绑定，可以独立于具体自进化方法使用。提供了一个"受控的迁移评测基底"——固定任务、工具、评分、配置，方法仅在编码和重用方式上不同。

3. **诚实揭示了当前自动自进化方法的真实水平**：最乐观的自动方法在平均意义上能带来正增益，但没有一个方法在所有设置下都可靠。这对领域内的"过度乐观"倾向是一剂清醒剂。

4. **提供了"天花板"参考**：Anchor Skill 不是可部署方法，而是一个诊断参考——它表明"如果编码和路由都做对了，能获得多少增益"。这个差距量化了自动方法的改进空间。

### 横向对比

| 对比维度 | EvoAgentBench | SkillsBench | SkillLearnBench | SEA-Eval |
|----------|--------------|-------------|-----------------|----------|
| 评测目标 | 程序性知识跨任务迁移 | 技能质量 | 技能学习质量 | 在线自适应 |
| 跨任务迁移 | ✅ 显式控制 | ✗ | ✗ | ✓ 但混在一起 |
| Ability 感知分割 | ✅ | ✗ | ✗ | ✗ |
| 诊断粒度 | Encoding→Routing→Uptake | 技能级别 | 三级评估 | 无 |
| 领域数 | 4 | 11 | 6 | 2 |
| 任务数 | 795（528/267） | 84 | 100 | 90 |

EvoAgentBench 的独特之处在于**显式建模和保证训练侧的 Ability 支撑**——这是其他所有自进化/技能基准都没有做到的。其他基准要么不测跨任务迁移，要么测了但不控制"训练侧到底有什么可迁移的"。

### 局限性

1. **基准构建依赖人工专家**：Ability Graph 的构建需要人类专家审核非全票裁决对，扩展到新领域有成本。虽然提取器是自动的，但规范化阶段的质量保证依赖人工。

2. **当前仅覆盖 4 个文本领域**：尚未扩展到多模态或具身 agent 场景。论文明确指出这超出了当前工作范围。

3. **单 LLM 提取器**：Ability 提取使用 Claude Sonnet 4.6 单一模型，虽然三法官规范化减轻了提取器特异性，但不同提取器对 Ability 词汇的影响尚未表征。

4. **负迁移的根本原因未深入分析**：虽然观察到了负迁移现象，但论文停留在"诊断范式级失败模式"层面，没有深入分析"为什么特定的 artifact 会导致负迁移"的机制。

5. **测试集规模有限**：每个领域 56-86 个测试任务，虽然足以暴露范式级模式，但更细粒度的分析需要更大规模评估。

6. **评估 backbone 可能接触过源数据**：论文承认评估 backbone 可能在预训练中见过源 benchmark 数据，但指出这只会移动绝对分数而非条件间比较。

## 6. 与已有笔记的对比分析

### 同领域已有笔记

检索 `20_Research/Papers/自进化智能体/` 目录下的相关笔记：

- **[[SkillLearnBench_Benchmarking_continual_learning_methods_for_agent_skill_generation|SkillLearnBench]]**：同为技能评测基准，但聚焦单任务内技能质量，不测跨任务程序迁移
- **[[D2Skill]]**、**[[SkillHone]]**、**[[AutoSkill]]**：自进化方法论文，正是 EvoAgentBench 要评测的那类方法
- **[[Living-Harness_Is_an_Interactive-Agent_Evolver|Living-Harness]]**：自进化方法，与 EvoAgentBench 互补（方法 vs 评测基准）

### 对比分析

| 对比维度 | EvoAgentBench | SkillLearnBench | AutoSkill |
|----------|--------------|-----------------|-----------|
| 核心问题 | 如何评测"轨迹→流程"迁移？ | 技能学习质量如何？ | 如何从经验中自进化技能？ |
| 方法范式 | 评测基准（Ability Graph） | 评测基准（三级评估） | 自进化方法（skill.md） |
| 跨任务迁移 | ✅ 显式控制 | ✗ 单任务评估 | ✅ 但不评测 |
| 负迁移诊断 | ✅ 三级诊断框架 | ✗ | ✗ |
| 结论一致性 | 自动方法不可靠（与 SkillLearnBench 一致） | 自动方法不如人工策划 | 自进化需要人工监督 |

### 位置定位

- **本文在领域中的位置**：**评测范式的开创者**。EvoAgentBench 不是对已有路线的改进，而是定义了一个新的评测维度——"trajectory-to-procedure transfer"。在此之前，没有人显式建模和控制"训练侧有什么可迁移的程序能力"。

- **与已有论文的演进关系**：如果将自进化领域视为一条演进线：方法论文（Voyager → ExpeL → AWM → Memento-Skills → Trace2Skill → AutoSkill）→ 第一代评测（StreamBench → SEA-Eval → SkillLearnBench）→ **EvoAgentBench（第二代评测：Ability-aware 迁移诊断）**。EvoAgentBench 填补了评测侧的关键空白。

- **后续研究方向**：从 EvoAgentBench 的发现出发，下一步可以：（1）改进自动方法的经验编码质量（缩小与 Anchor 的差距）；（2）设计更鲁棒的路由机制（避免 Memento 式的灾难性误匹配）；（3）研究负迁移的检测和预防机制（"不注入比注入错误的更安全"）。

## 我的评价

**8.5/10** — 自进化评测方向的关键基础设施。EvoAgentBench 的 "ability-supported yet instance-disjoint" 原则精准抓住了自进化评测的核心矛盾，解决了此前所有评测的结构性盲区。实验设计严谨（两个 scaffold、三个 backbone、三个构造 backbone 与评估 backbone 不重叠），发现诚实而有价值——"没有任何自动方法能在所有设置下持续正收益"。对做自进化 agent 研究的人来说，这个基准是必读。扣分项在于：基准构建依赖人工专家（扩展性受限），且对负迁移的根本机制未深入分析。

## 相关论文
- [[Memento_Skills_Let_agents_design_agents|Memento-Skills]] — Memento 的进化版，同为自动自进化方法，是 EvoAgentBench 评测的典型方法
- [[Trace2Skill_Distill_trajectory-local_lessons_into_transferable_agent_skills|Trace2Skill]] — 轨迹到技能的提取，与 EvoAgentBench 的 Ability 提取思路高度相关
- [[SkillLearnBench_Benchmarking_continual_learning_methods_for_agent_skill_generation|SkillLearnBench]] — 同为技能评测基准，但聚焦单任务质量而非跨任务迁移
- [[Living-Harness_Is_an_Interactive-Agent_Evolver|Living-Harness]] — 自进化方法，与 EvoAgentBench 互补（方法 vs 评测基准）
- [[AutoSkill_Experience-driven_lifelong_learning_via_skill_self-evolution|AutoSkill]] — 自进化方法，EvoAgentBench 的评测对象之一

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.05202)
- [PDF](https://arxiv.org/pdf/2607.05202)
- [HuggingFace 数据集](https://huggingface.co/datasets/EverMind-AI/EvoAgentBench)