---
tags:
  - 论文
  - 综述
  - 自进化智能体
  - 长时程Agent
  - Harness
  - 验证
date: 2026-07-30
---

# Towards Long-Horizon Agents: A Survey

**Foundation, Evolution, Harness, Optimization, Application, and Frontier**

**作者**：Guanting Dong¹\*, Xiaoshuai Song¹\*, Yuyang Hu¹\*, Jiajie Jin¹\*, Chenghao Zhang¹\* 等（\*核心贡献者），Zhicheng Dou¹†, Ji-Rong Wen¹
**机构**：¹中国人民大学、²北京大学、³清华大学、⁴中山大学、⁵香港科技大学、⁶新加坡国立大学
**规模**：149 页
**资源**：
- GitHub：https://github.com/RUC-NLPIR/Awesome-Long-Horizon-Agents
- 主页：https://Long-Horizon-Agents.github.io

> 📄 **本笔记来源**：本地 PDF（`52017_Towards_Long_Horizon_Age.pdf`）经 PDFKit 抽取全文（706K 字符）后逐节精读。引用的定义、分类、表格内容均可回溯原文页码。

---

## 核心贡献

**一句话**：把 long-horizon agency 形式化为 $\pi_\theta \oplus \mathcal{H}$（**模型 ⊕ harness 的耦合系统**），并论证它是 **externalized harness engineering** 与 **internalized model optimization** 两股力协同演化的产物。

六个视角组织全文：**Foundation / Evolution / Harness / Optimization / Application / Frontier**。

作者的立场很明确：能力的度量单位不该是基座模型，而是**耦合系统**——

> Competence therefore shifts from the model alone to the coupled system $\pi_\theta \oplus \mathcal{H}$ and its training, and evaluation must track task completion, robustness over interaction, cross-context recovery, cross-task transfer, cost, and safety rather than static per-call accuracy.

---

## 概念框架

### 三级任务难度 H1–H3 与三级能力 C1–C3

| | 能力 |
|---|---|
| **C1** | intra-context interactive reasoning（上下文内交互推理） |
| **C2** | cross-context state and memory（跨上下文状态与记忆） |
| **C3** | **cross-task experience accumulation（跨任务经验累积）** |

三者是**累积**关系，对应 H1–H3 三级任务难度。**C3 正是自进化所在的位置。**

### 与邻近概念的界定（§2.4）

这是本综述最有方法论价值的部分之一——它把四个常被混用的概念分开：

| 概念 | 关心的问题 |
|---|---|
| **long-running agent** | 能不能持续跑很久 |
| **autonomous agent** | 人介入的程度有多低 |
| **self-evolving agent** | agent 会不会随时间改进自己 |
| **long-horizon agent** | **耦合系统能不能把任务贯穿到所需的时间跨度** |

#### §2.4.3 与自进化的关系（对本课题最关键）

综述给自进化的定义：

> A self-evolving agent is defined by **experience-driven, persistent change to its own parameters, memory, tools, or topology**, with the goal of improving future performance.

**重叠**：在 H3（跨任务）尺度上两者强重叠。综述明确说——

> In this paper, **self-evolution is one internalized mechanism for realizing C3**, namely persistent cross-task experience accumulation.

**区分**（这句最适合用来纠偏）：

> Consequently, many long-horizon agents operating at H1 or H2 complete difficult tasks with a fixed policy and temporary state, finishing a trajectory without updating their weights, tools, or lasting memory. **Such agents lack any self-evolution capability, yet they remain long-horizon agents.**

> 💡 **对 L1–L5 的意义**：自进化是实现 C3 的**一个侧面**，不是 long-horizon agency 的全部——后者还依赖交互推理、工具使用、长上下文推理等核心能力。反过来说：**我们讲的 L1–L5 定位很准确，就是 C3 这一格**。

---

## Evolution：三阶段协同演化（§3，Table 1）

这张表几乎逐格对应 L1→L5 的前四层。

| 阶段（时代） | 控制单元与控制面 | 关键技术路线 | C1 | C2 | C3 |
|---|---|---|:-:|:-:|:-:|
| **I. Prompt engineering**（2020–2023） | 单次 query / **prompt 的语言** | CoT 推理；分解、规划与搜索；prompt 优化与内化 | ◗ | ○ | ○ |
| **II. Context engineering**（2023–2025） | 单次条件化调用 / **上下文里的信息** | RAG；工具使用与 function calling；长上下文、记忆与上下文工程 | ◗ | ◗ | ○ |
| **III. Runtime harnesses**（2025–至今） | **整条轨迹** / 模型外的运行时 | agent 循环（reason–act–observe）；harness engineering；把循环内化 | ● | ● | ◗ |

（● 完全 / ◗ 部分 / ○ 缺失）

**两条关键论断**：

1. **三阶段不是相继替代，而是嵌套层**：
   > The three are not successive replacements but **nested layers, in which each new control surface absorbs the previous one rather than discarding it**.

2. **即便最新的 Stage III，在 C3 上也只是「部分达成」（◗）**——这是对「跨任务经验累积仍是前沿」的直接背书。

> 💡 **对照 L1–L5**：Stage I ≈ L1，Stage II ≈ L2，Stage III ≈ L3–L4。综述的阶段划分是**按控制单元**（query → 调用 → 轨迹），我们的 L1–L5 是**按演进对象**（prompt → 技能 → 工作流 → harness 代码 → 改进机制）。**两者同向但粒度不同**，L4/L5 在综述里被压进 Stage III 一格。

---

## Harness：六个组件（§4）

| 节 | 组件 |
|---|---|
| 4.1 | Loops and Workflows（线性 / plan-execute / 分支） |
| 4.2 | Context and Memory（工作上下文 / 持久记忆） |
| 4.3 | **Tools, MCP, and Skills**（工具接口与协议 / **主动工具发现** / **技能库**） |
| 4.4 | Orchestration（分解与角色 / 协作拓扑 / 编排优化 / agent 协议） |
| 4.5 | Hooks and Middleware（预定义规则 / 用户自定义 / 运行时自适应） |
| 4.6 | **Verification**（评估目标 / 验证层级 / 验证器策略） |

### §4.6 Verification——三维分类法（本综述对准入闸门专题最大的贡献）

综述先给了一句很干净的区分：

> Where a **hook** asks "is this action permitted?", a **step-level verifier** asks "is this reasoning step productive toward the goal?", producing scalar quality signals that **guide search and correction rather than gating execution**.

#### 维度 1：Assessment Targets（验什么）

| 类别 | 认证的性质 | 代表工作 |
|---|---|---|
| **Correctness** | 输出的事实准确性 | SelfCheckGPT——**纯采样一致性，零外部资源** |
| **Safety** | 动作在生效前不造成伤害 | VeriGuard（为每个动作生成功能代码 + 形式化验证物，近零攻击成功率）；ToolSafe / TS-Guard（多任务 RL 训练的步级护栏，执行前标记不安全调用）；AgentDoG（source / failure mode / consequence 三维风险分类） |
| **Faithfulness** | 遵循指令、不跑偏 | 神经符号检查器（把自然语言指令翻成形式约束）；NSVIF |
| **Multi-agent Cross-verification** | 多验证器一致性 | Multiagent Debate（迭代跨模型审议显著降低事实错误）；Multi-Agent Verification（**扩展独立面向验证器数量带来 weak-to-strong 泛化**） |

> ⚠️ **goal drift 的证据值得单独记**：综述指出 agent 会在**累积上下文或情境压力下逐渐放弃原始目标**，所以忠实性验证必须**沿整条轨迹追踪**而非只查单步。它把这一点对应到 §4.1.3 的 **maker–checker 分离**：需要独立 checker 防住「满足了可见目标、却违背用户真实意图」的完成。

安全基准：AgentHarm（**主流 LLM 对显式恶意多步任务的顺从度出人意料地高**）、R-Judge、RedCode、ST-WebAgentBench、OS-Sentinel。

#### 维度 2：Verification Levels（什么时候验）

**Step-level**：评估每一步的中间推理质量，产出**标量质量信号**引导搜索与纠正。
- PRM（per-step 监督在复杂推理上**显著优于只看结果**）、AgentPRM（按目标接近度与增量进展给每个决策打分）、CRITIC（工具交互式 verify-then-correct，确立**外部反馈对可靠自纠正是必需的**）
- 三条推进方向：**生成式验证**（GenPRM / ThinkPRM——先逐步推理再打分，少量标签即可匹敌判别式 PRM）、**领域专用 PRM**（Web-Shepherd 构建结构化子目标清单，成本远低于 GPT-4o 验证；SWE-PRM / SWE-TRACE）、**高效监督**（CSO 只在能翻转任务结果的关键步上做偏好学习）
- 最新趋势：**全 agentic 验证器**——验证器自己也推理、调工具，而非一次前向输出标量（AgentV-RL）

**End-of-run**：任务完成后评估输出。
- LLM-as-a-Judge → Agent-as-a-Judge（给评判者配工具与多步推理，人类一致性显著更高）
- CollabEval（三阶段：初评 → 讨论 → 共识，优于竞争式辩论）
- Reflexion（带情节记忆的跨试语言反思）；**但 CorrectBench 发现自我纠正在推理模型上收益有限且成本可观**
- 环境接地：WebArena / SWE-bench 用最终状态的功能正确性验证

#### 维度 3：Verifier Strategies（验证器怎么造）

1. **自动标签与隐式奖励**——Math-Shepherd（蒙特卡洛自动生成过程标签，消除人工标注）；**Implicit PRM（从只用结果训练的模型里抽出过程奖励，零额外成本）**；Self-Consistency（多路径多数投票，训练无关）
2. **树搜索 + 验证器引导**——LATS、rStar-Math（MCTS + 模型生成价值估计）、AB-MCTS（**自适应分支：决定「加宽还是加深」**）、ReST-MCTS\*
3. **compute-optimal 验证扩展**——验证器引导的搜索让小模型追上大得多的模型；DeepSeek-R1 证明**纯规则奖励的 RL 就能涌现自验证**；MCTS-Judge 把 test-time scaling 带进 LLM-as-a-Judge

> 💡 **Table 4 里最实用的是 `Train-free ✔/✘` 一列**——直接告诉你哪些门今天就能接（SelfCheckGPT、Self-Consistency、CRITIC、LLM-as-Judge、LATS、Agent-as-a-Judge），哪些要先投训练（PRM 系、ToolSafe、Math-Shepherd、ReST-MCTS\*）。

---

## Optimization：内化的那一半（§5）

这是我们 L1–L5 **完全没覆盖**的一半——把经验写回**权重**。

§5 结构：架构基底 → 数据与环境合成 → 预训练/中训练 → 微调 → **agentic RL** → on-policy 蒸馏 → **自进化**。

### §5.7 自进化的三种模式

综述把训练式自进化与前面两种蒸馏区分开：

> Whereas fine-tuning distillation and on-policy distillation both consume a supervision source that is **held fixed within a training round**, self-evolution treats **the data, tasks, and even the environment as objects that the loop itself updates**.

| 模式 | 机制 | 优势 / 风险 |
|---|---|---|
| **Offline** | generate–filter–train：模型生成候选 → verifier/测试/奖励模型筛选 → 转成 SFT/蒸馏/偏好优化/离线 RL。STaR、SOAR、SAMULE、rStar-Math | 数据可审计、可去噪、可重标，适合冷启动与能力固化；**但候选主要来自现有分布，会强化已知行为、难以发现 OOD 策略** |
| **Online** | 交错采集与更新，在**自身行为诱导的状态分布**上训练；self-play / challenger–solver / proposer–solver（Agent0 零外部数据协同演化课程 agent 与工具执行器） | 更可能突破现有数据天花板；**但对环境与验证器质量极敏感——延迟奖励、credit assignment 错误、策略崩塌、verifier 漏洞、探索成本在长 rollout 中都被放大** |
| **Agent–Environment 协同演化** | 把训练环境也当作更新对象。Environment Tuning、RLVE、GenEnv 对齐难度与当前能力；Agent-World 发现环境–任务对；CoMAS 用交互奖励联合更新多策略；Socratic-Zero 让 Teacher/Solver/Generator 协同演化 | 环境不只是样本来源，而是**动态课程 + 反馈生成器 + 能力边界探针**；**但动态课程可能强化有缺陷的能力** |

### 两句可直接引用的结论

**① 技能库什么时候才算「训练式自进化」**：

> External memories, skill libraries, and workflow traces can serve as intermediate forms of accumulated experience, but they **constitute training self-evolution only when their stable patterns are absorbed through distillation, fine-tuning, reinforcement learning, or trainable modules**.

**② 对「评估器是瓶颈」的独立背书**：

> The risks of this loop arise from its bootstrapping structure: self-generated data may shrink the distribution, weak verifiers may induce reward hacking, and dynamic curricula may reinforce flawed capabilities. Long-horizon agent self-evolution therefore **requires strong verifiers, process-level feedback, and a combination of offline audit with online exploration**.

---

## 时间跨度增长数据（§2.3）

以「软件工程类任务上 50% 成功率对应的人类等效任务时长中位数」为代理指标：

| 模型 | 年份 | 时长 |
|---|---|---|
| GPT-4o | 2024 | 7.0 min |
| o1 | 2024 | 38.8 min |
| o3 | 2025 | 2.0 h |
| GPT-5.4 | 2026 | 5.4 h |
| Gemini 3.1 Pro | 2026 | 6.4 h |
| Claude Opus 4.6 | 2026 | 12.0 h |
| Claude Mythos | 2026 | ≥16.0 h |

> 💡 极好的「为什么是现在」开场素材：**两年内从 7 分钟到 16 小时以上，约两个数量级**。

---

## Frontier（§7）

四类挑战、九个方向：
- **7.1 Evolution**：自进化 harness 与 agent / harness 泛化与可迁移性 / 持续与终身学习
- **7.2 Effectiveness**：真实环境交互 / 从数字到具身
- **7.3 Efficiency**：成本与预算感知 / 多模态与 omni harness
- **7.4 Trustworthiness**：反思与错误鲁棒性 / 安全与治理

---

## 局限与使用建议

1. **综述而非方法论文**——提供的是结构与规模证据，不含新机制或实验。
2. **自进化只占 §5.7 一节**——它的重心在 long-horizon agency 全景，自进化是其中一格（C3 的一个侧面）。想深挖自进化机制细节，仍需读专门综述与原始论文。
3. **L4/L5 被压缩**——我们区分的「改 harness 代码」与「改改进机制本身」在这篇里都归进 Stage III / §7.1.1，粒度不如 L1–L5 细。
4. **两半不对称**——externalized（§4）与 internalized（§5）都很详尽，但**两者如何具体协同**（能力何时该从 harness 迁移进权重）仍是开放问题，综述自己也把它列进 Frontier。

---

## 推荐度

⭐⭐⭐⭐⭐ 强烈推荐。**当前 agent 领域最完整的全景综述之一**，三处不可替代的价值：

1. **§4.6 Verification 三维分类法** + `Train-free` 列——做准入/验证设计时的现成骨架
2. **§2.4 概念界定**——把 long-running / autonomous / self-evolving / long-horizon 四者分清，是纠偏的最佳引用
3. **Table 1 三阶段协同演化**——给 L1–L5 提供独立的历史坐标系，且其 C3 仅「部分达成」的评分是对自进化仍处前沿的直接背书

---

## 相关笔记

- [[Self-Improving_Agents_in_the_Era_of_Experience_A_Survey_of_Self-_to_Meta-Evolution|清华/Horizon 自进化综述]] — 三代演进（Gen1/2/3），与本篇 Table 1 三阶段互为印证
- [[Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries|动态技能库生命周期综述]] — 对应本篇 §4.3.3 Skill Libraries，粒度更细
- [[Agentic_Harness_Engineering_AHE|AHE]] — 对应 §4 Harness 与 §7.1.1
- [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] — 内生验证的信息论极限，补本篇 §4.6 未涉及的理论下界
- [[Self-Evolving_Agent_Harnesses_via_Gated_Semantic_Quality-Diversity|GSME]] — §4.6 验证策略在 harness 演化上的具体实例
- [[Agent自进化-演讲稿]] — 宣讲材料，本篇用于第一、二章与准入闸门专题
