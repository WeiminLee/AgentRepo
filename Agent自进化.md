
## 一、什么是 Agent 自进化

> **一句话定义**：Agent 自进化 = Agent 系统在运行过程中，通过自动化方式改进自身组件（Prompt → Skill → 工作流 → Harness 代码 → 改进机制本身），以提升任务性能。

**核心叙事**：自进化的本质是**演进对象**（mutation surface）从浅到深不断推进。每一层跃迁都伴随三个同步变化：

| 变化维度 | 浅层 → 深层 |
|----------|------------|
| 收益 | 低 → 高 |
| 风险 | 低 → 高 |
| 评估器难度 | 易 → 难 |

**关键洞察**：自进化的真正挑战**不是变异，是评估**——而评估的难点在于优化目标是**开放问题**还是**闭合问题**。这条洞察贯穿全场，是后面所有方法论差异的根。

---

## 二、为什么做自进化

> **一句话动机**：人工设计的 Agent 组件很快触顶——自进化是突破天花板、适配变化任务分布、实现规模化维护的唯一路径。

1. **人工设计天花板**：手工设计的 Agent 组件（Prompt、工具、编排）难以覆盖所有边界情况，性能很快触顶
2. **任务泛化需求**：Agent 面对的任务分布不断变化，静态设计无法持续适配
3. **成本效率**：自动化优化替代人工反复调参，降低长期维护成本
4. **规模化瓶颈**：当 Agent 数量/场景增多，人工逐个优化不可持续
5. **技能库管理**：只增不减的技能库导致 **library drift**——无治理的自进化比不进化更危险（[[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]]）
6. **评估器瓶颈**：静态评估器（LLM-as-judge）的误差不对称（**false-pass bias**）会从源头静默切断失败驱动的自进化循环

---

## 三、参考 Survey

### 3.1 Survey 地图总览

当前（2025–2026）最值得引用的 Survey 按"总论 → 专项 → 视角补强"三层梳理：

| 类型 | Survey | 时间 | 核心定位 |
|------|--------|------|----------|
| 总论 | A Comprehensive Survey of Self-Evolving AI Agents (Liu et al.) | 2025-08 | 四部件反馈环，组件划分最贴合 L1-L5 |
| 总论 | A Survey of Self-Evolving Agents (Gao et al.) | 2025-07, TMLR 2026 | What/When/How 三维分类，最系统（77页） |
| 总论 | Self-Improvements in Modern Agentic Systems (arXiv:2607.13104) | 2026-07 | θ/Σ 双路径形式化，直接对应 L1-L5 |
| 总论 | [[Self-Improving_Agents_in_the_Era_of_Experience_A_Survey_of_Self-_to_Meta-Evolution\|Self-Improving Agents in the Era of Experience]] (清华/Horizon) | 2026-06 | 88页，$A_t=\langle M_{\theta_t},H_t,U_t,E_t\rangle$ 形式化，五更新面+元层，SIP-Bench 纵向评估协议，"移动攻击面"安全模型 |
| 视角补强 | Towards Persistent Growth (HKUST GZ) | 2026-06 | self-evolution ≠ self-improvement，四大功能路径 |
| 专项 | Agent Harness Engineering: A Survey (CMU/Yale/JHU等) | 2026 | ETCLOVG 七层框架，L4 最权威底座 |
| 专项 | Code as Agent Harness (UIUC/Meta/Stanford) | 2026 | 代码作为 Agent 运行时承载形式 |
| 专项 | [[Dynamic Agent Skills Lifecycle Survey Evolving Skill Libraries]] | 2026 | 六感分类+八阶段生命周期+十算子词表，124篇审计 |

---

### 3.2 总论型 Survey（必引，定义与分类的锚点）

#### （1）A Comprehensive Survey of Self-Evolving AI Agents

**Liu et al., 2025-08, arXiv:2508.07407**

- **统一框架**：把自进化抽象为"系统输入 – Agent 系统 – 环境 – 优化器"四部件的反馈环
- **覆盖维度**：系统回顾了针对智能体系统不同组件（基础模型、智能体提示词、记忆、工具、工作流以及智能体间的通信机制）的广泛自我进化技术
- **延伸讨论**：领域专用进化（生物医学、编程、金融）+ 评估/安全/伦理
- **三定律**（可直接用于宣讲的"护栏"slide）：
  1. **Endure**：任何修改必须维持安全与稳定
  2. **Excel**：在 Endure 前提下，保持或提升现有任务性能
  3. **Evolve**：在前两者前提下，自主优化内部组件

> 💡 对应 L1–L5：组件划分（模型/提示/记忆/工具/工作流/通信）与 L1–L4 的演进对象几乎一一对应，是最贴合本宣讲主线的一篇。

#### （2）A Survey of Self-Evolving Agents: On Path to Artificial Super Intelligence

**Gao et al., 2025-07, arXiv:2507.21046（TMLR 2026）**

- **核心框架**：What / When / How 三维分类法
  - **What to Evolve**：模型、上下文（记忆/提示）、工具、架构（单 Agent / 多 Agent）
  - **When to Evolve**：Intra-test-time（任务内）/ Inter-test-time（任务间）
  - **How to Evolve**：标量奖励、文本反馈、单 Agent / 多 Agent 进化、种群/进化算法
- **覆盖广度**：77 页，9 图，是目前最系统的自进化 survey
- **特色章节**：评估指标与 benchmark、编程/教育/医疗领域应用、安全与可扩展性挑战

> 💡 对应 L1–L5：What 维度直接映射 L1–L5 的演进对象层级；When 维度可补充到"演进触发策略"的讨论中——L1–L2 多为 intra-test-time，L3–L4 多为 inter-test-time。

#### （3）Self-Improvements in Modern Agentic Systems: A Survey

**arXiv:2607.13104, 2026-07**

- **形式化定义**：$A_t = (\theta_t, \Sigma_t)$，其中 $\Sigma_t = (p_t, m_t, T_t, g_t)$
  - $\theta$：基座模型参数（认知核心）
  - $\Sigma$：操作脚手架（即 harness），包括：
    - $p$：prompt / system instruction
    - $m$：记忆机制及其检索/更新策略
    - $T$：工具集与调用接口
    - $g$：控制逻辑（路由、调度、安全约束）
- **双路径分类**：
  - **Path 1 基座模型改进 ($\theta$)**：基于内在数据生成、内在评估反馈等信号循环
  - **Path 2 脚手架改进 ($\Sigma$)**：在不改模型权重的情况下更新 prompt/memory/tool/控制逻辑

> 💡 对应 L1–L5：$\theta$/$\Sigma$ 二分法与本宣讲 L1–L5 完全对齐——L1–L4 全是 $\Sigma$ 层面的演进，L5 开始触及 $\theta$ 与 $\Sigma$ 的共同演进。形式化定义 $A_t = (\theta_t, \Sigma_t)$ 可直接作为宣讲的数学锚点。

---

### 3.3 视角补强型 Survey（补充定义边界与评估视角）

#### （4）Towards Persistent Growth: A Survey on Self-Evolving Agents from a Lifelong Learning Perspective

**HKUST(GZ), 2026-06**

- **关键贡献**：澄清 self-evolution ≠ self-improvement
  - **明确定义**：自进化是"交互产生的经验带来跨 episode 的、持久的、可复用的、行为层面可观的能力变化"
  - 单任务内的反思/搜索/重试只是 self-improvement，不算 self-evolution
- **四大功能路径**（可作为 L1–L5 之上的抽象层）：
  1. **Consolidative Self-Evolution**：巩固式——从经验中提炼稳定知识
  2. **Feedback-Adaptive Self-Evolution**：反馈自适应式——根据反馈动态调整行为
  3. **Expansive Self-Evolution**：扩展式——主动探索新能力
  4. **Reconfigurative Self-Evolution**：重构式——重组已有组件形成新能力
- **评估视角**：提出 longitudinal evaluation（纵向评估），度量持续适应、保留、迁移、鲁棒性、安全性

> 💡 对应 L1–L5：最适合用来开场纠偏——提醒听众"今天对齐的 L1–L5 都是真正的自进化（跨 episode 持久变化），不是单任务内的 retry/reflect"。四大功能路径可作为 L1–L5 的"机制分类"补充。

---

### 3.4 Harness 专项 Survey（支撑 L4 的核心）

#### （5）Agent Harness Engineering: A Survey

**CMU, Yale, JHU, UAB, Amazon 等, 2026**

- **七层框架 ETCLOVG**：
  | 层级 | 缩写 | 含义 |
  |------|------|------|
  | 1 | E | Execution（执行） |
  | 2 | T | Tools（工具） |
  | 3 | C | Context（上下文） |
  | 4 | L | Lifecycle（生命周期） |
  | 5 | O | Observability（可观测性） |
  | 6 | V | Verification（验证） |
  | 7 | G | Governance（治理） |
- **规模**：映射 170+ 开源项目，纳入 OpenAI / Anthropic / LangChain 等工程实践
- **价值**：把 prompt、工具调用、记忆、安全、评测中分散的问题放进同一个工程框架

> 💡 对应 L1–L5：这是 L4 Harness 代码自进化最权威的概念底座。宣讲 L4 时，可用 ETCLOVG 七层来说明"harness 的可进化面有多大"。

#### （6）Code as Agent Harness

**UIUC, Meta, Stanford, arXiv:2605.18747**

- **核心主张**：代码同时承担推理、行动、环境建模和执行验证，不再只是最终生成物
- **组织方式**：从接口、机制、多 Agent 扩展三个层面讨论代码如何成为 Agent 运行时的重要承载形式

> 💡 对应 L1–L5：支撑 L4 路线一（递归自修改）与路线三（协议化资源化演进）的理论基础。

#### （7）Dynamic Agent Skills: A Lifecycle Survey

**[[Dynamic Agent Skills Lifecycle Survey Evolving Skill Libraries]]（arXiv:2607.10113）**

- **核心定位**：把"技能库"本身当作学习对象——它会增长、收缩、自我修复、改变存储结构，有时还会把内容蒸馏回模型权重
- **三件工具**：
  1. **六感（six-sense）分类**：区分被叫作"skill"的结构性不同工件（可执行代码 / NL 启发式 / SKILL.md 包 / 参数化适配器 / 记忆轨迹 / 能力标签）
  2. **八阶段（eight-stage）生命周期**：证据获取 → 提议 → 验证/准入 → 组织/存储 → 检索/组合 → 维护/修复 → 蒸馏/可移植 → 治理
  3. **十算子（ten-operator）词表**：{Add, Refine, Merge, Split, Prune, Distill, Abstract, Compose, Rewrite, Rerank}
- **关键发现**：准入与修复是生命周期中最重要的环节；验证器质量实质性影响 skill-aware RL；扁平检索随库增长退化；benchmark 严重欠报告库轨迹与安全面

> 💡 对应 L1–L5：为 L2–L4 的技能演化提供统一坐标系，六感分类直接解决"skill 一词被严重过载"的问题。

---

### 3.5 Survey 与 L1–L5 对应关系（一图流）

| 层级 | 演进对象 | 主支撑 Survey | 补充 Survey |
|------|----------|--------------|------------|
| L1 | 提示词 | Gao et al. (What→Prompt) | Liu et al. |
| L2 | 上下文/Skill | Liu et al. (Context→Memory); Skills Lifecycle Survey | HKUST(GZ) (Consolidative) |
| L3 | 工作流/Agent 设计 | Gao et al. (Architecture) | Liu et al. (Workflow/Communication) |
| L4 | Harness 代码 | Agent Harness Engineering Survey (ETCLOVG) | Code as Agent Harness; Self-Improvements Survey ($\Sigma$) |
| L5 | 改进机制本身 | Gao et al. (How→Evolutionary) | Self-Improvements Survey ($\theta$+$\Sigma$) |

**跨层统一框架**：
- **What/When/How**（Gao et al.） → 提供分类维度
- **$A_t = (\theta_t, \Sigma_t)$**（Self-Improvements Survey） → 提供形式化
- **四部件反馈环**（Liu et al.） → 提供系统视图
- **ETCLOVG 七层**（Agent Harness Engineering） → 提供 L4 工程框架
- **Persistent Growth 四路径**（HKUST GZ） → 提供机制分类与评估视角
- **六感+八阶段+十算子**（Skills Lifecycle Survey） → 提供 L2-L4 技能演化坐标系

---

## 四、五级演进对象（L1–L5）

### L1：提示词进化（Prompt Evolution）

**演进对象**：输入给模型的 Prompt 文本。通过维护 prompt 种群、变异操作迭代优化。

| 代表工作 | 年份 | 核心思路 | 关键结果 |
|----------|------|----------|----------|
| [[Promptbreeder_Self-Referential_Self-Improvement_Through_Prompt_Evolution\|Promptbreeder]] | 2023 | 维护 prompt 种群，变异指令本身也可被进化（自指种群进化） | GSM8K 83.9% |
| [[Large_Language_Models_as_Optimizers_(OPRO)\|OPRO]] | 2023 | LLM 作优化器，在 meta-prompt 中读历史解+分数迭代生成新 prompt（单点迭代） | GSM8K +8%, BBH +50% |

**层级特征**：
- 优化空间：有限（Prompt 能表达的信息密度有上限）
- 可控性：高（Prompt 是显式文本，可审计）
- 泛化性：弱（为 A 任务优化的 Prompt 通常不能迁移到 B 任务）
- 入手成本最低，但天花板低

**L1 方法论归纳**：L1 有两条进化策略路线——
- **种群自指进化**（[[Promptbreeder_Self-Referential_Self-Improvement_Through_Prompt_Evolution|Promptbreeder]]）：维护多个 prompt 个体 + 变异算子本身（mutation prompts / task hints）也被纳入进化种群，实现"改进 prompt 的 prompt"一起进化。本质是进化策略 + 自指。
- **单点迭代优化**（[[Large_Language_Models_as_Optimizers_(OPRO)|OPRO]]）：LLM 作优化器，在 meta-prompt 中读历史解+分数，每轮从历史选最优迭代生成新 prompt。本质是 (1+λ)-ES 风格进化策略但无种群多样性维护。

两者的核心差异：Promptbreeder 维护种群 + 变异算子自指（多样性强但成本高），OPRO 单点迭代 + 元提示聚合历史（简单高效但易过拟合）。但 L1 的天花板在于 prompt 文本的信息密度有限，无法承载复杂控制流——这正是 L2/L3 把演进对象下沉到 skill/工作流代码的动机。

---

### L2：Skill / 上下文进化（Context & Skill Evolution）

**演进对象**：注入上下文的结构——System Prompt 内容、RAG 动态注入策略、信息排列顺序、技能库。

#### 2.1 上下文进化

| 代表工作 | 年份 | 核心思路 | 关键结果 |
|----------|------|----------|----------|
| MCE (Meta Context Engineering) | 2026 | 外层进化"如何管理上下文"的元技能，内层优化具体任务上下文 | +16.9% |
| ACE (Agentic Context Engineering) | — | Generator → Reflector → Curator 的 playbook 演化 | — |

#### 2.2 知识库中心化自进化（范式翻转）

**KSI — Knowledge-Centric Self-Improvement（arXiv:2607.19592，Caltech）**

把"什么应持久并改进"从 agent 翻转为**外部 curated 知识库**——agent 通用、无状态、可弃，唯一变化的是知识库。三阶段 curation 协议：task-level forum（证据 grounding 局部 claim）→ cross-task forum（跨任务开放讨论，分歧当证据）→ distillation（只留可操作且被支持的 claim）。

- **范式价值**：改进可检查、可压缩、跨 LLM 族（Haiku/GPT）可迁移；Haiku 4.5 仍以 fraction of cost 超所有 agent-centric 基线；冻结知识资产跨族双向迁移正向。
- **对齐 L2**：把"持久改进对象"从 agent 内部上下文外化为共享知识库，是 L2 上下文进化的极致形态——上下文不再注入 agent，而是 agent 写入知识库。
- **详见**：[[Knowledge-Centric_Self-Improvement|KSI]]

#### 2.3 技能提炼（Trace → Skill）

这是当前 L2 最活跃的子方向：从 Agent 执行轨迹中提炼可复用的技能。

**（0）Voyager（arXiv:2305.16291，NVIDIA/Caltech，2023）—— 技能库自进化的奠基之作**

- **核心思想**：Minecraft 开放世界中三大组件闭环——自动课程（基于探索进度自主提出新任务）→ 技能库（可执行 Python 代码技能，embedding 检索复用，成功后自动入库）→ 迭代提示机制（环境反馈→GPT-4 生成代码→执行验证→成功则存入技能库）
- **技能库**：每个 skill = 可执行代码 + 自然语言描述，按 embedding 检索，成功执行后自动入库，后续任务复用。这是"trace→skill"的**最早期范式**
- **关键创新**：开放式（open-ended）——不预设任务集，agent 自主探索；技能复用使能力累积而非每轮从零开始
- **L2 定位**：技能库自进化的**先驱**，后续 EvoSOP/SkillDisCo/Skill-Pro/KnowAct 都在此基础上改进治理与结构化。Voyager 的弱点正是后续工作的改进起点——**无准入闸门**（成功即入库，不验证是否真正有用）、**无退役机制**（只增不减，library drift）、**单条代码 skill**（无结构化子图）
- 详见：[[Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models|Voyager]]

**（1）EvoSOP（arXiv:2607.07321）—— 原子动作 → SOP 高阶工具**

- **核心思想**：把轨迹中反复出现的原子动作序列合成为"标准作业流程（SOP）"高阶工具，通过"构建→合并→评估→剪枝"的迭代生命周期持续优化
- **四模块**：Constructor（从轨迹构建 SOP）→ Merger（合并冗余，非破坏式）→ Evaluator（基于执行验证）→ Reviewer（五类状态标注，竞争性淘汰）
- **关键创新**：把工具集优化对齐到 ML 流水线（数据采集/前向/反向/正则化/学习率衰减），提出"符号式反向传播"
- **关键结果**：ACEBench 最高 +13.4%，推理轮数大幅下降；ASI 一次性诱导反而低于基座（80.8%→60.0%），证明"只创建不管理"会反噬
- **消融结论**：移除 Reviewer（剪枝）影响最大——证据进一步支持"技能管理 ≥ 技能创建"
- 详见：[[From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]]

**（2）SkillDisCo（arXiv:2606.26669）—— 跨轨迹蒸馏编译为可执行技能**

- **核心思想**：把成功轨迹视为未知状态转移图上的路径，将"程序性技能"形式化为可参数化的控制流子图（PFSM），先跨轨迹蒸馏高覆盖共享结构，再编译成可调用、可执行、可验证的 Python 技能
- **五阶段流水线**：轨迹规范化 → 子目标级操作抽取 → 跨轨迹聚类合并 → 技能规格化 → 代码合成与验证
- **关键创新**：给出"共享结构"的可操作形式定义（$K_j \preceq \widetilde{G}_i$），用覆盖率打分 $r_k$ 替代 LLM 主观判断
- **关键结果**：ALFWorld SR 96.3%→99.3%，技能库从 ASI 的 110 条压到 **5 条**，执行错误率 75.3%→**0.0%**
- **消融**：去掉跨轨迹合并（A1），技能数 43、SR 从 99.3% 崩到 53.0%——**跨轨迹合并是主要收益来源，非抽取算法**
- **跨模型迁移**：Qwen3.5-9B 用 GPT-4o 归纳的技能库达 98.5%，超过教师 GPT-4o 的 96.3%
- 详见：[[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]

**（3）推理原语归纳（arXiv:2606.02994）—— 只挖 Thought，极简单遍**

- **核心思想**：只挖成功 ReAct 轨迹里的 `Thought` 字符串，聚类成复现的"推理动作"，合成为带 docstring 的类型化伪工具
- **四阶段单遍**：Filter（只留正确 rollout）→ Extract（只保留 Thought，丢弃 Action/Observation）→ Categorize & Merge → Top-$K$ Synthesize
- **关键创新**：2 个超参、3 个 prompt、全基准同一配置；签名固定 + docstring 承载语义 + LLM 调用时解释（伪工具抽象）
- **关键结果**：归纳库超过源智能体——RuleArena NBA +44pp（30→74），MuSR team +30pp（38→68），超过专家手写分解（team +17pp）
- **核心机制**：跨多条成功轨迹的隐式聚合产出"语料级规格"，替代逐实例临场重建——源智能体方差越大，差距越大
- **局限**：只按频次筛选，无验证闸门；系统性偏差会被原样合成
- 详见：[[Inducing_Reasoning_Primitives_from_Agent_Traces|推理原语归纳]]

**（4）Skill-Pro（arXiv:2602.01869）—— 把 PPO 信任域搬进语言空间**

- **核心思想**：把 PPO 的信任域机制整体搬到自然语言空间——语义梯度当梯度上升，clipped surrogate 当准入闸门
- **Skill-MDP 三元组**：$\omega = \langle \mathcal{I}_\omega$（激活条件）, $\pi_\omega$（执行流程）, $\beta_\omega$（终止条件）$\rangle$
- **Non-Parametric PPO**：① 语义梯度（按三部件归因 + 批级聚合过滤矛盾信号）→ ② PPO Gate（$\rho_t = \pi_{\text{LLM}}(a_t|s_t,\omega')/\pi_{\text{LLM}}(a_t|s_t,\omega)$，离线反事实评估，$J\leq 0$ 全部拒绝）→ ③ 打分维护（在线得分替代 FIFO）
- **关键结果**：总存储 **816 token** vs 基线 40K-392K；复用率 0.925 vs 基线最高 0.467；ALFWorld SR 0.90
- **消融**：去掉 PPO Gate 复用率 −76.0%；去掉打分维护（FIFO 替换）复用率 −85.8%——**保留机制比生成机制更关键**
- **局限**：PPO Gate 需要 token 级 logprob，闭源 API 上不可用
- 详见：[[Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO|Skill-Pro]]

**（5）MSCE（arXiv:2607.16621）—— 记忆-技能协同进化治理**

- **核心思想**：技能应从"受治理的记忆"中被提拔，而非从噪声轨迹中直接蒸馏
- **三层记忆**：L1 轨迹记忆（证据层）→ L2 策略记忆（跨 episode 归纳的可复用策略）→ L3 环境认知记忆（声明性知识，描述"环境是怎样的"）
- **两道提拔门**：① 正收益 $G > \theta_G$；② 近期稳定（证据契合当前触发/流程/边界）
- **确定性验证器**：插入前检查 schema 完整性、证据锚定（引用的证据 ID 必须来自支撑集）、工具白名单、两项覆盖测试
- **反思加权价值回填**：$V(f_{i,t}) = \alpha_{i,t}R_i + (1-\alpha_{i,t})\gamma V(f_{i,t+1})$，用反思质量权重 $\alpha$ 把稀疏终端反馈沿轨迹传播
- **关键结果**：EvoAgentBench 五域全部最佳或并列最佳；SE 域 +15.39pp；跨域迁移 6 对全部正向（平均 +3.93pp）；终身进化 Pass@1 单调提升，cost 向 p100 持续下降
- **核心主张**：记忆与技能分离但以证据锚点+价值信号相连，把融合变成"受治理的提拔问题"
- 详见：[[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]

**（6）Skill Self-Play（arXiv:2607.22529，阿里 Qwen 应用团队）—— skill 作训练时任务合成接口**

- **核心思想**：把 skill 从"推理时执行接口"提升为"训练时任务合成接口"——结构先验 + 可执行验证器 + 共演化。proposer/solver/skill-controller 三方经 RL 共演化：proposer 基于动态采样的 skill 生成有挑战任务，solver 探索候选解推进能力边界，skill controller 收集执行反馈更新并扩展技能库。
- **双流 + 门控课程奖励**：skill 流注入结构先验（fidelity），开放探索流防模式崩塌（diversity）；门控课程奖励用二元有效性过滤防 reward hacking（病态/不可解契约）。
- **skill 三操作共演化**：精炼/剪枝/归纳把开放探索的成功模式蒸馏为新 skill，实现"探索→固化→再探索"持续课程扩张。
- **关键结果**：工具调用最高 +42.9 分（Ministral-3-8B 逆转），逻辑推理最高 +12.0 分；Unguided SP 在推理域完全停滞（base 无法合成有效谜题）。
- **详见**：[[Skill_Self-Play_Pushing_the_Frontier_of_LLM_Capability_with_Co-Evolving_Skills|Skill Self-Play]]

**L2 层级共识**：
- 不用动代码，强依赖模型推理能力，ROI 次高
- 技能提炼的瓶颈在"跨轨迹结构定义"（SkillDisCo 的 A1 消融）和"写入治理"（Skill-Pro 的 PPO Gate、MSCE 的提拔门）
- 从失败轨迹学正向策略极难（[[From_Agent_Failures_to_Text_Policies_RulePI|RulePI]] 的核心负面结果：trace −1.88 vs fixed），但从成功中提炼共性相对容易

**L2 方法论归纳矩阵（按 skill 生命周期横向对比）**：

> 讲解脉络：一条 skill 从"无"到"有"再到"退化/退役"，经过四个环节——**① 抽取（trace→候选 skill）→ ② 写入治理（候选→准入）→ ③ 检索调用（任务时取用）→ ④ 维护演化（更新/合并/剪枝/退役）**。各论文的差异就分布在这四环节的算法选择上。

| 论文 | ① trace→skill 构造法 | ② 写入/准入闸门 | ③ 检索与调用 | ④ 维护与演化 |
|------|----------------------|-----------------|--------------|---------------|
| Voyager | 成功轨迹→GPT-4 生成可执行 Python 代码 skill | **无闸门**（成功即入库） | embedding 检索 Top-K | **无退役**（只增不减，library drift 风险） |
| EvoSOP | 轨迹原子动作序列→Constructor 合成 SOP 高阶工具 | Merger 合并冗余（非破坏式）+ Evaluator 执行验证 | SOP 作高阶可调用工具 | Reviewer 五类状态标注 + 竞争性淘汰（剪枝影响最大） |
| SkillDisCo | 成功轨迹→PFSM 可参数化控制流子图，**跨轨迹聚类合并**（覆盖率打分 $r_k$ 替代 LLM 主观判断） | 代码合成与验证（可执行性） | 按子图匹配 | 去掉跨轨迹合并则崩（A1 消融 99.3%→53.0%）——**跨轨迹合并是主收益** |
| 推理原语归纳 | 只挖成功 ReAct 轨迹的 `Thought` 字符串→聚类→Top-K 合成类型化伪工具 | **无验证闸门**（只按频次筛选） | 签名固定 + docstring 承载语义 | 无（单遍归纳） |
| Skill-Pro | 轨迹→语义梯度（三部件归因+批级聚合）合成 skill | **PPO Gate**：$\rho_t=\pi(a_t|s_t,\omega')/\pi(a_t|s_t,\omega)$ 离线反事实评估，$J\le0$ 全拒 | 打分维护替代 FIFO（在线得分排序） | 打分维护（去 FIFO 复用率 −85.8%） |
| MSCE | 轨迹→三层记忆（轨迹/策略/环境认知），从受治理记忆提拔为 skill | **两道提拔门**：正收益 $G>\theta_G$ + 近期稳定 + 确定性验证器（schema/证据锚定/工具白名单/覆盖测试） | 证据锚点检索 | 反思加权价值回填 $V=\alpha R+(1-\alpha)\gamma V$ 沿轨迹传播 |
| Skill Self-Play | **不直接从 trace 抽**——proposer 基于 skill 生成任务，solver 解，controller 从执行反馈归纳 | 门控课程奖励（二元有效性过滤防 reward hacking） | skill 流 + 开放探索流混合课程 | **三操作共演化**：精炼/剪枝（饱和 skill）/归纳（探索流成功模式→新 skill） |
| KnowAct-GUIClaw | 轨迹→结构化证据（任务/平台/动作序列/截图/state contract）→视觉 LLM 受限 prompt 生成声明式动作序列 | 支持动作/参数/固定字段/valid-state 覆盖检查 | app 内 Top-5 词法+embedding 检索 + applicability prompt | **修复优先于新抽取**；失败则 evolution prompt 原地更新（收窄/加 guarded 处理/刷新） |

**四环节的方法论收敛点**：
- **① 构造**：纯逐实例临场重建（推理原语归纳的隐式语料级聚合）←→ 显式结构定义（SkillDisCo 的 PFSM 子图、KnowAct 的 state contract）。**显式结构定义是 fidelity 的关键**，但跨轨迹合并比抽取算法本身更决定收益。
- **② 准入**：从"无闸门/频次筛选"（推理原语）到"确定性验证器"（MSCE/KnowAct）到"反事实/统计门"（Skill-Pro PPO Gate）。**准入越严，下游越稳**，但过严会饿死合成（KnowAct 严格 judge 的二律背反）。
- **③ 调用**：扁平检索随库增长退化（Dynamic Skills Survey 发现）；umbrella tool + fallback chaining（Mako/KnowAct）驱动选择概率 $p\to1$ 是可发现性工程的主流。
- **④ 维护**：**修复优先于新建**（KnowAct）+ **剪枝/退役治理**（EvoSOP Reviewer / Skill Self-Play 剪枝 / Blind Curator 退休）。**只创建不管理会反噬**（Voyager 的 library drift / EvoSOP 的 ASI 80.8%→60.0% / Skill-Pro 去 FIFO −85.8%）——这是 L2 最强的跨论文共识。Voyager 作为先驱恰恰暴露了"无治理"的缺陷，后续所有工作都在补这道门。

---

### L3：工作流与 Agent 设计进化（Workflow / Agent Design Evolution）

**演进对象**：Agent 工作流本身——单/多 Agent 编排、执行图结构。

| 代表工作 | 年份 | 核心思路 | 关键结果 |
|----------|------|----------|----------|
| [[Automated_Design_of_Agentic_Systems_(ADAS)\|ADAS]] | 2024 | 元 Agent 自动搜索 Agent 设计空间，单 Agent 到多 Agent 编排都能搜 | — |
| [[AFlow_Automating_Agentic_Workflow_Generation\|AFlow]] | 2025 | 工作流代码化，用 MCTS 迭代精化 | — |
| [[Dynamic_LLM-Agent_Network_(DyLAN)\|DyLAN]] | 2023 | 动态选择 LLM-agent 网络拓扑，按任务构建 agent 交互图 | HumanEval 82.9%, MMLU +25% |

**层级特征**：
- 工作流必须以**代码形式**表示，才能被搜索和优化
- 核心瓶颈是**评估器**，不是搜索算法
- 静态工作流收益 < 自适应工作流收益
- 算力和评估门槛开始显著上升

**L3 方法论归纳矩阵**：

| 论文 | 设计空间表示 | 搜索算法 | 评估器 | 关键差异 |
|------|------------|----------|--------|----------|
| [[Automated_Design_of_Agentic_Systems_(ADAS)\|ADAS]] | LLM 元 Agent 生成**代码**定义完整 Agent 系统（单/多 Agent 编排皆可） | 元 Agent 直接生成+任务集评估保留最优（无显式搜索树） | 任务集 pass rate | 设计空间最宽（不预设工作流模板），但搜索无结构先验 |
| [[AFlow_Automating_Agentic_Workflow_Generation\|AFlow]] | 工作流**代码化**为操作符图 | **MCTS** 迭代精化（有结构搜索树） | 任务集 score | 用 MCTS 给搜索加结构，但受限于预定义操作符集 |
| [[Dynamic_LLM-Agent_Network_(DyLAN)\|DyLAN]] | 多 agent 协作抽象为 **T-FFN（时序前馈网络）**拓扑 | **Agent Importance Score**（peer rating 反向传播）选 top-k + LLM Ranker 动态重组 | 任务集 score + 共识 early stopping | 在线、无监督的**拓扑级动态选择**，不生成新工作流代码而是选哪些 agent 参与及如何连接 |

**L3 收敛点**：三篇都把工作流/拓扑固化为**可搜索结构**才能被优化（这是 L3 与 L2 的分界——L2 改上下文文本，L3 改可执行代码图或 agent 拓扑）；**搜索算法不是瓶颈，评估器才是**（MCTS vs 直接生成 vs importance score 差异不大，但任务集质量决定能否区分好坏工作流）；三种搜索策略互补——ADAS 搜完整系统代码（最宽空间）、AFlow 用 MCTS 搜操作符图（有结构先验）、DyLAN 动态选拓扑（在线无监督）。L3 收益天花板受限于"工作流模板能表达多复杂的多 Agent 协作"。

---

### L4：Harness 代码自进化 ⭐ 核心

**演进对象**：包裹在模型外面的确定性工程——System Prompt、工具定义与实现、中间件、技能文档、子 Agent 编排、长期记忆、日志。

#### 4.1 递归自修改路线

**（1）DGM - Darwin Gödel Machine（arXiv:2505.22954, ICLR 2026）**

- 核心思想：用经验验证替代形式化证明，维护 agent 档案，以非零概率从任意历史 agent 分支
- 机制：自修改阶段（选中的 agent 分析基准日志并生成修改版本）→ 评估阶段（在 SWE-bench/Polyglot 上测试，通过才入档）
- 关键结果：SWE-bench 20.0% → 50.0%；Polyglot 14.2% → 30.7%
- 安全前提：沙箱隔离 + 人类监督
- 详见：[[Darwin_Gödel_Machine_Open-Ended_Evolution_of_Self-Improving_Agents|DGM]]

**（2）AlphaEvolve（DeepMind, 2025）**

- 核心思想：用 `#EVOLVE-BLOCK-START/END` 标注可进化代码区，元提示词与解程序共同进化
- 关键结果：打破 56 年未被改进的 Strassen 矩阵乘法算法
- 变体：ThetaEvolve（融合 RL + 上下文学习）、ShinkaEvolve（代码新颖性拒绝采样）
- 详见：[[AlphaEvolve_A_Coding_Agent_for_Scientific_and_Algorithmic_Discovery|AlphaEvolve]]

> ⚠️ **边界**：算力与评估门槛极高；弱底座模型会出现"突变发散"——搜索越搜越差。这是所有 L4-L5 的前提约束。

#### 4.2 可观测性驱动联合演化

**（3）AHE - Agentic Harness Engineering（arXiv:2604.25850）**

- 核心洞察：联合演化的瓶颈是可观测性，不是 Agent 能力——一旦进化 Agent 接收到结构化上下文和清晰的 action space，就能可靠收敛
- 三大可观测性支柱：
  1. **组件可观测**：解耦的 harness 把 7 类可编辑组件暴露为文件，每个失败模式干净映射到单一组件类
  2. **经验可观测**：从百万级原始轨迹 token 蒸馏为分层 drill-down 证据语料
  3. **决策可观测**：每次 edit 附带 self-declared prediction，下一轮 task-level outcome 验证，无效改动在文件粒度回滚
- 关键结果：Terminal-Bench 2 pass@1 69.7% → 77.0%，超过人工设计的 Codex-CLI (71.9%)；跨 3 个模型家族 +5.1~+10.1pp
- 核心消融：收益来自工具、中间件、长期记忆，而 system prompt 单独使用反而回归——事实性的 harness 结构可迁移，散文级策略不可迁移
- 已知局限：组件间非 additive 交互，堆叠有效改动会封顶总收益；对"修复"预测可靠，对"回归"盲目
- 详见：[[Agentic_Harness_Engineering_AHE|AHE]]

#### 4.3 协议化/资源化演进

**（4）AGP - Autogenesis Protocol（arXiv:2604.15034）**

- 核心思想：将"演化对象"与"演化机制"解耦
- RSPL（Resource Substrate Protocol Layer）：将 prompt/agent/tool/environment/memory 建模为协议注册资源，具备显式状态、生命周期、版本化接口
- SEPL（Self Evolution Protocol Layer）：规定 propose → assess → commit 的闭环操作符接口，带可审计血缘和回滚
- AGP vs MCP/A2A：MCP 标准化模型到工具的调用，A2A 标准化 Agent 间通信，AGP 标准化 Agent 组件如何随时间的演化
- 详见：[[Autogenesis_Protocol_AGP|AGP]]

#### 4.4 评估器协同进化

**（5）RQGM - Red Queen Gödel Machine（arXiv:2606.26294）—— 让评估器与智能体一起进化**

- 核心思想：把评估器纳入自我改进的搜索循环，用"受控效用演化"把非平稳评估切成一个个平稳 epoch
- 机制：epoch 内评估器冻结，只在 epoch 边界处按 $\epsilon$-best-belief 真值锚更换 + 选择性擦除
- 三条保证：Epoch-Local Validity（epoch 内保证）+ Anchor-Guided Improvement（跨 epoch 改进）+ Amortized Transitions（成本线性 $\mathcal{O}(B)$）
- 关键结果：编码 held-out 通过率 71.7%，省 1.35×-1.72× token；论文写作者接受率提升 1.78×-1.86×；对抗目标去偏（纠正对 AI 论文过度接受达人类 1.91×）
- 详见：[[The_Red_Queen_Gödel_Machine_Co-Evolving_Agents_and_Their_Evaluators|RQGM]]

**（6）SEA - Self-Evolving Agents with Anytime-Valid Certificates（arXiv:2607.00871）—— 给自进化套统计纪律**

- 核心思想：把自我修改限制在冻结基座 + 小 steering 适配器 + 版本化 harness，每次改动过 anytime-valid 门并产出可审计证书
- 四层架构：L0 冻结基座（永不更新）→ L1 steering 适配器（唯一可训练参数，REINFORCE 闭式梯度）→ L2 版本化 harness → L3 循环控制器（五个控制器各包一个经典保证）
- 关键洞察：内生闭环失效——自进化体自己生成数据/评估器/组件/假设空间，破坏经典学习保证的前提
- 关键结果：基座能力是主导因素；套件净贡献 +4/+5（GLM 24→28，GPT 29→34）
- 诚实边界：门只能"选择"基座已能产生的行为，不创造新能力；各部件组合正确性是猜想而非定理
- 详见：[[Self-Evolving_Agents_with_Anytime-Valid_Certificates|SEA]]

#### 4.5 评测方法论反思（L4 自省转折点）

**（9）Rethinking the Evaluation of Harness Evolution for Agents（arXiv:2607.12227，AI2 + UW）**

- **核心性质**：不是提出新 harness 自进化方法，而是对 AHE / Meta-Harness / AEVO 等 L4 方向提出**系统性质疑**——L4 方向从"乐观扩张"转向"严格自省"的转折点
- **核心发现**：在匹配预算下，自动 harness 进化**不稳定胜过**简单的 test-time scaling 基线（Parallel Sampling / Sequential Refinement）；进化后的 harness 在留出任务上几乎无增益（平均 +0.6），显示**严重过拟合**
- **四模块形式化**：Parallel Sampling（多次采样取最优）/ Sequential Refinement（链式修复）/ Harness Evolution（改 harness 代码）/ Harness Scaling（改 harness 后多次采样）——后两者是 L4，前两者是 baseline
- **关键警示**：L4 harness 自进化的收益可能被高估——需要控制预算、用留出任务评估泛化，而非只在进化任务上报告分数
- 详见：[[Rethinking_the_Evaluation_of_Harness_Evolution_for_Agents|Rethinking Harness Evolution]]

#### 4.6 技能库治理与安全

**（7）The Blind Curator（arXiv:2607.07436）—— 虚假通过偏置静默关闭技能退休**

- 核心问题：当 LLM judge 代替 verifier 时，其误差不对称（false-pass bias），会从源头切断失败驱动循环的唯一输入
- 核心发现：false-pass 偏置越过 $(1-\tau)/2$ 阈值后永久关闭退休（悬崖，非斜坡），再多数据也救不回；而对称噪声只优雅衰减
- 倒 U 型危害：最危险的是半盲 judge（能喂合成同时解除策展人），而非全盲
- 严格 judge 安全但易饿死合成——二律背反
- 部署前审计：defect-injection 离线测 $\rho_{F\to P}$，判定 judge 在悬崖哪侧
- 详见：[[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]]

**（8）MetaSkill-Evolve（arXiv:2607.05297）—— 元技能与任务技能同构递归**

- 核心思想：把改进流程也写成 SKILL.md，元技能 $m = (\psi, \sigma, \alpha, \pi, \varepsilon)$ 与任务技能格式完全相同，改写 $s$ 的流水线可递归作用于 $m$
- 双时间尺度：快循环每轮改 $s$，慢循环每 $H$ 轮改 $m$
- 前沿选择：$\eta_1 U_v + \eta_2 \hat{P}_v + \eta_3 N_v$（效用/元生产力/新颖度），把搜索预算从平台化高点挪走
- 关键结果：OfficeQA +23.54pp，SealQA +16.09pp，慢循环单独贡献 +6.38/+8.05pp；消融自洽性罕见地好（无元更新行逐格复现基线）
- 失败编辑仍留在图里当 inspiration（$\Delta U \leq 0$ 的子代不选为父节点但仍可被检索）
- 详见：[[MetaSkill-Evolve_Recursive_Self-Improvement_via_Two-Timescale_Meta-Skill_Evolution|MetaSkill-Evolve]]

**L4 层级共识**：
- 真正挑战不是变异算法，是评估器——闭合问题有明确判据，开放问题难以自动验证
- 弱底座模型是收敛的停止器：突变会发散，搜索越搜越差
- 所有 L4 成功案例都依赖明确的自动化判据
- 评估器本身的进化（RQGM）和修改准入的统计纪律（SEA）是 L4 安全性的两面
- 技能库治理的"静默失效"（盲眼策展人）是 verifier-free 自进化部署的最大隐患

**L4 方法论归纳矩阵（按"变异/评估/治理"三环节横向对比）**：

> 讲解脉络：L4 所有工作都在解决"harness 代码怎么改、改了怎么判、判错怎么办"三件事。差异在于**变异的对象粒度**、**评估信号来源**、**安全门控形式**。

| 论文 | 变异对象与粒度 | 评估信号 | 安全/门控机制 | 核心创新点 |
|------|---------------|----------|--------------|-----------|
| [[Darwin_Gödel_Machine_Open-Ended_Evolution_of_Self-Improving_Agents\|DGM]] | 整个 agent 代码（自修改阶段重写） | 经验验证（SWE-bench/Polyglot 通过率） | 档案制 + 沙箱隔离 + 人类监督 | 用经验验证替代形式化证明，非零概率从任意历史 agent 分支 |
| [[AlphaEvolve_A_Coding_Agent_for_Scientific_and_Algorithmic_Discovery\|AlphaEvolve]] | `#EVOLVE-BLOCK` 标注的可进化代码区 + 元提示词共进化 | 代码执行/测试通过 | 进化块隔离 | 元提示词与解程序共同进化；打破 56 年 Strassen 算法 |
| [[Agentic_Harness_Engineering_AHE\|AHE]] | 7 类可编辑组件（工具/中间件/记忆/prompt…）文件粒度 | task-level outcome + self-declared prediction 验证 | 无效改动文件粒度回滚 | **可观测性三支柱**：组件/经验/决策可观测——瓶颈是可观测性不是能力 |
| [[Autogenesis_Protocol_AGP\|AGP]] | 协议注册资源（prompt/agent/tool/env/memory） | propose→assess→commit 闭环 | 可审计血缘 + 回滚 | **演化对象与演化机制解耦**（RSPL+SEPL）；标准化"组件如何随时间演化" |
| [[The_Red_Queen_Gödel_Machine_Co-Evolving_Agents_and_Their_Evaluators\|RQGM]] | agent + 评估器一起 | 受控效用演化（epoch 内冻结评估器） | epoch 边界 $\epsilon$-best-belief 真值锚更换 | **评估器协同进化**：把非平稳评估切成平稳 epoch |
| [[Self-Evolving_Agents_with_Anytime-Valid_Certificates\|SEA]] | 冻结基座 + steering 适配器 + 版本化 harness | anytime-valid 统计门 | 五控制器各包一个经典保证 + 可审计证书 | **统计纪律**：内生闭环失效，需 anytime-valid 门 |
| [[Mako_A_Self-Evolving_Agentic_Operating_System_for_Autonomous_Web_Exploitation\|Mako]] | 能力 kernel（mutable, versioned） | fresh-flag ground-truth 门（$2^{-128}$ 误报） | 能力"在被证明时准入非被提议时"；防伪造四层 | **能力选择定律**：难度在 $p$（可发现性）不在推理器；单调覆盖 |
| [[AREX_Towards_a_Recursively_Self-Improving_Agent_for_Deep_Research\|AREX]] | 研究状态（证据+未解约束）递归精化 | 逐约束分解验证 + 置信度门控 | Accept/Refine/Restart 决策 + 轨迹可恢复性评估 | **验证作轮间转移**（非终末过滤）；学习式自主上下文更新 |
| [[Self-Modifying_Lean_Proof_Agents_with_Verifier-Grounded_Benchmark_Coevolution\|Self-Modifying Lean]] | 可变工作区（工作流/prompt/工具）+ benchmark 共演化 | Lean-grounded 验证（固定可信） | 代码有效性≠证明成功；六层防伪造 | **agent-benchmark 共演化**（固定验证器+自硬化难度）；mastery-throttled 课程 |
| [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents\|Blind Curator]] | （治理层）技能退休机制 | corrupted-reward 分析（false-pass 偏置） | defect-injection 离线审计 $\rho_{F\to P}$ | **false-pass 悬崖**：越过 $(1-\tau)/2$ 永久关闭退休；倒 U 危害 |
| [[Rethinking_the_Evaluation_of_Harness_Evolution_for_Agents\|Rethinking Harness Eval]] | （评测层）harness 进化评估方法论 | 控制预算对比 + 留出任务泛化 | 预算匹配 + disjoint 任务集 | **L4 自省转折点**：进化收益可能被高估，留出任务平均仅 +0.6 |
| [[MetaSkill-Evolve_Recursive_Self-Improvement_via_Two-Timescale_Meta-Skill_Evolution\|MetaSkill-Evolve]] | 任务 skill + 元 skill（同构 SKILL.md） | 效用 + 元生产力 + 新颖度加权 | 双时间尺度（快改 s 慢改 m） | **元技能同构递归**：改进流程本身写成 SKILL.md，递归免费 |

**L4 三环节收敛点**：
- **变异粒度**：从"整个 agent 代码"（DGM）→"可进化块"（AlphaEvolve）→"组件文件"（AHE）→"协议资源"（AGP）→"能力 kernel"（Mako）。**粒度越细，可观测性越强，收敛越稳**（AHE 的核心论点）。
- **评估信号**：闭合问题用确定性 verifier（Mako fresh-flag / Lean 证明 / 代码测试）；开放问题被迫用 LLM judge 或置信度（AREX/Blind Curator）。**有 verifier 的域安全，verifier-free 域才危险**——这是安全三件套（SEAL/Blind Curator/RQGM）的共同前提。
- **安全门控**：从"沙箱+人工"（DGM）→"文件回滚"（AHE）→"协议血缘"（AGP）→"统计门"（SEA）→"外生审计"（SEAL/Blind Curator）。**门控越外生、越封闭，越能防 self-authored 失效**。
- **评测自省**：Rethinking Harness Eval 警示——L4 收益可能被预算不匹配和任务过拟合高估；**必须控制预算 + 留出任务评估泛化**，否则进化收益是假阳性。这条收敛点与安全三件套呼应：安全侧防"判错"，评测自省防"判对但其实没泛化"。

---

### L5：改进机制本身的进化（Meta-Evolution）

**演进对象**：进化机制本身。如果元 Agent 改进任务 Agent，谁来改进元 Agent？

| 代表工作 | 年份 | 核心思路 | 关键发现 |
|----------|------|----------|----------|
| [[Self-Taught_Optimizer_(STOP)\|STOP (Self-Taught Optimizer)]] | 2023 | improver 改进自身，从种子 improver 开始递归 | GPT-4 上有提升，弱模型上退化 |
| [[Hyperagents_Meta-Harness_Self-Evolution\|Hyperagents]] | 2026 | DGM 扩展，进化"如何进化"的机制，meta-harness 形态 | 核心问题从"写更好的 harness"变成"写更好的 harness-writing 机制" |

**层级特征**：
- 需要强底座模型，弱模型上递归自改进会发散
- 目前仅限封闭沙箱内的技术预研
- **基础模型决定上限，弱模型上递归自改进会发散**——这是整个 L4-L5 的前提约束

**L5 方法论归纳**：STOP 与 Hyperagents 都把"改进器"本身作为改进对象，区别在**递归的载体**——STOP 是 prompt/代码字符串的自指重写（improver 改进 improver），Hyperagents 是 meta-agent 与 task-agent 合并进单个可编辑程序（meta 级修改过程本身可编辑）。L5 与 L4 的分界：L4 改 harness 代码，L5 改"改 harness 代码的机制"。MetaSkill-Evolve 的双时间尺度（快改 task skill / 慢改 meta skill）是 L4→L5 的过渡形态——元技能同构递归让"改改进流程"天然免费。L5 当前证据最薄、风险最高，是纯前沿探索层。

---

## 五、核心洞察与贯穿规律

> **本节是宣讲的"骨架"——五条规律贯穿 L1→L5 全层，每条都有多篇论文消融交叉验证。**

### 5.1 一条规律：越深越难

越深层，mutation surface 越大，潜在收益越高，风险越大，评估器越难设计。

### 5.2 评估器是真正的瓶颈

> **宣讲要点**：这是全场最核心的规律——区分"闭合问题"与"开放问题"是判断自进化可行性的第一步。

- **闭合问题**（代码通过率、benchmark 分数）：有明确的对错标准，可自动验证——L4 在这类问题上已取得实质性突破
- **开放问题**（开放式 agent 任务）：难以自动验证，评估器本身就是开放问题
- **LLM-as-judge 的风险**：**false-pass bias** 会静默关闭自进化的治理循环（[[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]]），且聚合指标看不见
- **评估器协同进化**（[[The_Red_Queen_Gödel_Machine_Co-Evolving_Agents_and_Their_Evaluators|RQGM]]）和**修改准入统计纪律**（[[Self-Evolving_Agents_with_Anytime-Valid_Certificates|SEA]]）是 L4 安全性的两面

### 5.3 写入治理 > 生成

> **宣讲要点**：这是 L2 最强的跨论文共识——四条独立证据线全部指向同一结论。

| 证据来源 | 消融结果 | 说明 |
|----------|----------|------|
| Skill-Pro | w/o Score (FIFO) 退化最严重（**−85.8%**） | 保留机制比生成机制更关键 |
| [[From_Agent_Failures_to_Text_Policies_RulePI\|RulePI]] | 闸门接受 −20 点的规则、拒绝 +5 点的规则 | 选择环节独立失败 |
| GovMem | **0/133** safe automatic promotions | 自动提升几乎不安全 |
| Blind Curator | false-pass 越过阈值后**永久**关闭退休 | 再多数据也无法挽回 |

### 5.4 技能库管理 ≥ 技能创建

> **宣讲要点**：与 5.3 呼应——"只建不管"是 L2 最常见的陷阱。

| 证据来源 | 消融结果 |
|----------|----------|
| EvoSOP | 移除 Reviewer（剪枝）影响最大 |
| SkillDisCo A1 消融 | 去掉跨轨迹合并，技能数 43、SR 99.3%→53.0% |
| Dynamic Skills Survey | 准入与修复是生命周期中最重要的环节 |
| Voyager / ASI | 只创建不管理常低于基座 |

### 5.5 从失败中学 vs 从成功中学

> **宣讲要点**：一个根本性不对称——从成功提炼共性 ≪ 从失败定位原因。

- [[From_Agent_Failures_to_Text_Policies_RulePI|RulePI]] 的核心结论：从成功轨迹提炼共性 ≪ 从失败轨迹定位原因——**难度完全不对等**
- SkillDisCo、推理原语归纳都**只用成功轨迹**——不是偶然，是失败归因的根本困难
- 但失败轨迹可用来生成**禁用条件**（contraindications），比正向规则更容易
- MSCE 的**反证据约束边界**（anti-patterns）正是这个方向

---

## 六、当前主流工作重点

> **宣讲要点**：学界和工业界的工作重心集中在 **L2-L4**——这是投入产出比最高的区间。

| 层级 | 定位 | 当前活跃度 | 团队落地建议 |
|------|------|-----------|-------------|
| **L1** | 业务默认武器，成本最低 | 中 | 直接可用 |
| **L2** | 技能提炼/治理，ROI 次高 | **极高** | **优先投入**，重点建设技能库治理机制 |
| **L3** | 工作流搜索，稳定业务长期优化 | 高 | 需要评估器基础设施 |
| **L4** | **本次对齐核心**——递归自修改、可观测性驱动、协议化、评估器协同进化 | **极高** | **重点建设**组件版本化 + 轨迹蒸馏 + 回归评估三大基础设施 |
| **L5** | 前沿探索，仅技术跟踪 | 低 | 不做投入 |

**L4 三条路线各自的工程价值**：

| 路线 | 代表 | 工程价值 | 适合场景 |
|------|------|----------|----------|
| 递归自修改 | DGM | 展示上限（SWE-bench 20%→50%） | 有强底座 + 充足算力 |
| 可观测性驱动 | AHE | 最贴近工程（69.7%→77.0%） | 团队可落地首选 |
| 协议化 | AGP | 提供参考架构 | 标准化建设 |

---

---

## 七、我的核心问题

- 如何定义 L1 层面的 "Skill"？它和 L3 层面的 "Trace/Patch" 有什么区别？
- 业务 Agent 团队的 harness 组件化改造，从哪一类组件开始 ROI 最高？（参考 AHE 消融结论：工具 > 中间件 > 长期记忆）
- 弱底座模型下，L4 的自修改是否可能通过更保守的变异策略（如仅修改工具实现、不改 System Prompt）绕过发散问题？
- 在缺乏干净自动评分的真实任务上，如何为 L4 自进化提供可靠的评估信号？（参考 Future-Feedback Prediction 的"移动靶"转化思路）

---

## 八、宣讲叙事线（内嵌演讲稿）

> 已拆分为独立文档：[[Agent自进化-演讲稿]]（含四段演讲稿 + Slide 提示 + 配图）。
