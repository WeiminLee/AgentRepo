---
date: "2026-07-27"
paper_id: "arXiv:2607.20668"
title: "From Agent Failures to Text Policies: What Works and What Breaks"
authors: "Jaideep Ray, Ankit Goyal"
domain: "自进化智能体"
tags: ["论文笔记", "自进化智能体", "文本策略", "TextGrad", "GEPA", "负面结果", "信用分配", "策略选择", "RulePI", "TextWorldExpress"]
quality_score: "8.3/10"
created: "2026-07-27"
updated: "2026-07-27"
status: analyzed
---

# From Agent Failures to Text Policies: What Works and What Breaks

## 核心信息

- **论文标题**：From Agent Failures to Text Policies: What Works and What Breaks
- **原型名称**：RulePI（Agent-Level TextGrad）
- **作者**：Jaideep Ray、Ankit Goyal
- **机构**：--（`.tex` 未含 affiliation；ACL 模板）
- **arXiv 编号**：arXiv:2607.20668
- **发布时间**：2026-07-22
- **链接**：[arXiv](https://arxiv.org/abs/2607.20668) | [PDF](https://arxiv.org/pdf/2607.20668)
- **研究领域**：从 agent 失败轨迹归纳文本策略（负面结果 / 诊断论文）
- **一句话概括**：把"能不能**执行**一条好策略"和"能不能从经验**学出**这条策略"拆开测——前者成立（人写的策略让两个冻结 7B agent 涨 5.0 个成功点），**后者不成立**（从轨迹生成的策略即便配上逐步 trace、反事实证据或官方 GEPA 搜索，都无法稳定超过固定 prompt）。

## 摘要翻译

**英文原文：**
> TextGrad improves language-model systems by revising text from feedback. Its core thesis is that natural-language feedback can act as a gradient for optimizing text components without changing model weights. Applying it to agents is harder because feedback arrives only after a sequence of actions, making it difficult to identify which decision caused failure. We study this problem by separating the ability to follow a useful policy from the ability to learn that policy from experience. Our main finding is a clear gap between these two abilities. Human-written policies improve two frozen 7B agents on TextWorldExpress by 5.0 success points, showing that useful policy text exists. However, policies generated from agent trajectories do not reliably outperform fixed prompting, even with richer traces, counterfactual evidence, or iterative GEPA search. The main challenge for agent-level TextGrad is therefore not executing textual policy updates, but reliably generating and selecting them from experience.

**中文翻译：**
TextGrad 通过依据反馈改写文本来改进语言模型系统，其核心论点是：自然语言反馈可以充当梯度，在不改变模型权重的情况下优化文本组件。把它应用到智能体上更难，因为反馈只在**一串动作之后**才到来，很难辨认是哪个决策导致了失败。我们把"**遵循**一条有用策略的能力"与"从经验中**学到**这条策略的能力"分开来研究这个问题。主要发现是二者之间存在明显差距：人工撰写的策略让两个冻结的 7B 智能体在 TextWorldExpress 上提升 5.0 个成功点，说明**有用的策略文本确实存在**；然而从智能体轨迹生成的策略**无法稳定超过固定 prompt**，即便提供更丰富的 trace、反事实证据或迭代式 GEPA 搜索也是如此。因此，agent 级 TextGrad 的主要挑战不在于**执行**文本策略更新，而在于从经验中**可靠地生成与选择**它们。

**核心要点提炼：**
- **研究背景**：很多已部署的语言智能体无法微调（权重冻结、只有 API、或更新太贵），但它们的**指令是可编辑的**。
- **研究动机**：TextGrad 对输入-输出系统很直接，因为输出可以被直接判定。**对智能体则难得多**：智能体产生一串动作，早期一个错误会改变之后所有状态，最终失败无法揭示"该改哪个动作"或"什么教训能迁移"。
- **核心方法**：不是提出新的 prompt 优化器，而是**定位这类优化在哪成功、在哪失败**——把过程拆成执行 / 证据 / 更新 / 选择四个问题，任一环节为"否"，端到端学习器就会失败。
- **主要结果**：Capacity +5.00；Evidence（trace − summary）+3.75；**End-to-end（trace − fixed）−1.88**；Credit（branch − retry）+0.31；**End-to-end（branch − fixed）−1.25**；Search（GEPA − fixed）+1.25 [−3.13, 5.63]（区间跨零）。
- **研究意义**：把瓶颈精确定位在**生成与选择**两个界面，而非执行或证据质量。

## 研究背景与动机

### 领域现状

许多已部署的语言智能体无法微调，但指令可编辑，因此文本优化成为不改模型就能改进智能体的一条有吸引力的路径。TextGrad 正是沿这条路：把文本当作可优化组件，依据自然语言反馈改写它。

### 核心困难

> The idea is straightforward for an input-output system because the output can be judged directly. **It is harder for an agent.** An agent takes a sequence of actions, and an early mistake changes every state that follows. A final failure therefore does not reveal which action should change or what lesson will transfer to another task.

这就是**序贯信用分配（temporal credit assignment）在文本空间的版本**。

### 与既有工作的定位

| 类别 | 代表 | 与 RulePI 的差异 |
|------|------|-----------------|
| 存语言而非改权重 | Reflexion（为同一任务的下一次尝试写反馈）、ExpeL（从训练经验抽教训并检索） | RulePI 问的更窄：**过去失败的教训能否变成一条小策略，在新任务上不需要再试一次就有帮助？** |
| prompt 改写 | TextGrad、ProTeGi、PACE | 同源；本文直接测**官方 GEPA**（重复变异 + Pareto 选择）作为强冻结权重优化器 |
| 更强的批评/反馈 | RAPOA、Feedback Descent、Kintsugi（编辑控制逻辑） | 未做匹配对比（作者自述局限） |
| 改权重的方法 | StarPO、multi-module GRPO、JERP、experiential RL、HiPER、HCAPO、LangMARL | 它们提供更强的"定位关键决策"手段，但**回答的是不同问题**（改权重或多智能体） |

> **关键区分**：Reflexion 是"重试控制器"——测试任务上失败后再来一次。RulePI 的策略在行动前**没有看到当前测试任务的任何失败**，策略在测试前就被冻结。这个设定更严格也更现实。

## 研究问题

**核心研究问题**：从智能体的失败轨迹中，能否可靠地学出可迁移的文本策略？如果不能，瓶颈具体在哪一环？

**四问拆解**（任一为否，端到端就失败）：

| 问题 | 内容 |
|------|------|
| **Execution（执行）** | 冻结的智能体能否遵循一条有用的规则？ |
| **Evidence（证据）** | 轨迹是否显示了哪个决策才是关键？ |
| **Update（更新）** | 学习器能否把该证据转成一条可复用规则？ |
| **Selection（选择）** | 验证能否留住有益规则、拒绝有害规则？ |

## 方法概述

### 形式化：Agent-Level TextGrad

设 $x$ 为当前文本策略，$\theta$ 为冻结的模型权重。一次更新三步：

$$\tau \sim \pi_\theta(\cdot\mid x)$$
$$g_{\mathrm{text}} = D(\tau, R(\tau))$$
$$x' = U(x, g_{\mathrm{text}})$$

智能体先在策略 $x$ 下产生轨迹 $\tau$；**诊断函数** $D$ 把轨迹与其奖励转成文本反馈 $g_{\mathrm{text}}$；**更新函数** $U$ 依据该反馈提出新策略 $x'$。$x'$ 在测试前被冻结，并跨留出任务复用。

![[2607.20668_fig1_lifecycle.png|900]]

> 图1：Agent 级 TextGrad 生命周期。**Actor 权重保持冻结**，训练证据提出文本策略更新；开发任务负责选择并冻结策略；该策略在**未见的留出任务上只评测一次，且无测试时更新**。训练 / 开发 / 留出部署三者严格分离。

### 四个定位失败的测试

1. **Capacity test（容量测试）**：提供**人工撰写**的规则 + **正确的基准族标签**。这是**特权信息**。它问的是"actor 能否用好规则"，而非"learner 能否发现规则"。
2. **Evidence test（证据测试）**：对比"简短失败摘要"与"上下文受限的 trace（对齐每个 observation、action、reward）"。
3. **Counterfactual test（反事实测试）**：对比**同一失败状态下**采取的两个动作。这消除了两次完整重试之间的许多混杂因素。
4. **Search test（搜索测试）**：运行官方 GEPA，跨多轮提出并选择策略。

**规模约束**：单规则学习器对每个模型和任务族最多产出一条 ≤80 词的类型化规则。八条人工 TextWorldExpress 规则各 15–38 词（均值 26.4，总计 211 词）。**因此每条目标策略都在学习器的限额内**——这排除了"是不是字数不够"这个替代解释。

## 实验结果

### 实验设置

- **模型**：Qwen2.5-7B-Instruct、Mistral-7B-Instruct-v0.3，确定性解码。
- **环境**：TextWorld、TextWorldExpress、TextArena。第一项研究含 **6,160 条测试记录**（2 模型 × 3 基准 × 7 条件）。正文聚焦 TextWorldExpress。
- **策略与基线**：fixed（原始指令）、human-policy（每个 family 的人工规则 + 人工路由，**属容量测试而非自主学习方法**）、diagnostic-retry 控制（失败任务用匹配的人工规则再试一次）、learned 条件（从摘要 / 逐步 trace / 匹配反事实分支 / GEPA 搜索生成规则）。
- **评测**：同环境、同种子、同 target side 配对；**10,000 次 cluster-bootstrap 的 95% 区间**。反事实研究每策略 320 对 episode、两个学习器各给 102 次额外 rollout；GEPA 研究每方法 160 对 episode（每模型名义 320 次搜索调用）。
- **作者自述**：区间是**探索性**的，因为模型族簇数很少。

### 结果1：冻结智能体能用好策略文本（Capacity）

| Actor | Fixed | Human policy | Δ [95% CI] |
|-------|-------|--------------|------------|
| Qwen-7B | 17.50 | 21.25 | +3.75 [1.25, 7.50] |
| Mistral-7B | 13.75 | 20.00 | +6.25 [1.25, 13.75] |
| **Pooled** | 15.63 | 20.63 | **+5.00 [1.88, 9.38]** |

同时平均减少 **2.64 轮**交互（CI: −5.15 到 −0.41）。

> 作者的克制：**"This result is intentionally limited."** 规则和 family 路由都是人给的，实验不证明系统学到了这些规则；它只证明了一件更基本但必要的事——**有用的文本策略存在，且冻结智能体能遵循它们**。

### 结果2：基于轨迹的学习无法复现这个增益（核心负面结果）

| 测试 | 对比 | Success Δ [95% CI] |
|------|------|-------------------|
| Capacity | Human − fixed | **+5.00 [1.88, 9.38]** |
| Evidence | Trace − summary | +3.75 [0.00, 8.12] |
| **End to end** | **Trace − fixed** | **−1.88 [−5.62, 1.88]** |
| Credit | Branch − retry | +0.31 [0.00, 0.94] |
| **End to end** | **Branch − fixed** | **−1.25 [−3.75, 0.00]** |
| Search | GEPA − fixed | +1.25 [−3.13, 5.63] |

**三层递进的失败**：

1. **逐步 trace 比压缩摘要好 3.75 点，但仍比固定 prompt 低 1.88 点。** 学习器从更丰富的证据中获益，**但没有把这些证据转成更好的策略**。
2. **同前缀分支比完整重试更干净**（同样花 102 次额外 rollout），结果策略比 retry 学习高 0.31 点，**但比固定 prompt 低 1.25 点**。这是"信用分配更好"的弱方向性证据，**不是端到端改进**。
3. **多轮搜索在测试预算下无法可靠弥合差距。** 官方 GEPA 在 642 次构造 rollout + 62 次反思调用后达到 20.00%，固定 prompt 是 18.75%，**增益 1.25 点但区间跨零**。且**模型级效应互相矛盾**：Qwen 掉 1.25 点，Mistral 涨 3.75 点。

### 结果3：32 条生成规则的人工分类（本文最有诊断价值的表）

| 主标签 | Summary | Trace | 合计 |
|--------|---------|-------|------|
| **Grounded strategy**（有可检测触发 + 可执行响应 + 族内持续的关系） | 3 | 4 | **7** |
| Generic heuristic（合理但冗余或太模糊，不足以选下一个动作） | 5 | 4 | 9 |
| Instance shortcut（硬编码某个房间/物体/方向/操作/序列，不该持续） | 3 | 2 | 5 |
| **Semantic error**（编码了错误的目标或因果关系） | 5 | 4 | **9** |
| Malformed（条件与动作冲突，或返回无条件脚本） | 0 | 2 | 2 |

**读法**：
- **只有 2 条格式错误 —— 所以格式不是主要失败模式。**
- **14 条语义错误或实例特异，另有 9 条不够具体。**
- **trace 条件把 grounded strategy 只从 3/16 提到 4/16。** 这是全文最有说服力的一个数字：**给更丰富的证据几乎没有提高规则质量**。

**具体例子**：
- Qwen 的 Simon Says 摘要规则**臆造了**水果动作之间的转移；其 trace 规则则正确地对观察到的 "Simon says" 命令做出反应（trace 修好了一些因果遗漏）。
- 但 Mistral 的 coin trace 规则**以"南门已开"为条件，然后说去拿硬币——即使根本看不到硬币**；其 map 规则是一个无条件动作清单。
- GEPA 的 Qwen 策略主要在累积对种子 prompt 的**泛泛重述**；其 Mistral 策略**引入了不存在的能力**，比如"向另一个 agent 求助"或"使用钥匙或撬棍"。

### 结果4：选择环节独立失败（同样重要）

> The counterfactual audit also separates proposal quality from selection quality: **the gate accepts a shortcut-like coin rule that lowers completion by 20 points, yet rejects a grounded arithmetic rule that raises completion by 5 points.**

**闸门接受了让完成率下降 20 点的捷径式规则，却拒绝了让完成率上升 5 点的有根据的算术规则。** 这说明**生成与选择是两个独立失败的环节**。

### 两个限制端到端学习的"转换"（作者的核心诊断）

**转换1：从局部比较到可部署策略**
匹配分支能证明某个动作在某个特定状态下更优，但可部署策略还必须说明**这个偏好何时应该再次适用**。这要求学习器从局部对比中恢复出：**trigger（触发）、action（动作）、scope（范围）、exception（例外）** 四要素。提议器常常丢掉这个结构：复制实例细节、把局部对比过度推广成无支撑的建议、或产出模糊到无法改变行为的规则。

> **更干净的信用分配并不自动产生可复用的策略更新。**

**转换2：选择是一个独立的界面**
一个候选可能改进了促成它的情形，同时**恶化其他任务**；而一个池化的开发集分数对这种权衡提供的信息很有限。可靠的闸门必须跨相关任务族评估**支持度、一致性和回归**，而不是简单地选择观测均值最高的候选。

> **"Selecting the best available candidate is not the same as establishing that it improves on the current policy."** —— 这句话应该被所有做技能/策略筛选的人贴在墙上。

## 深度分析

### 研究价值评估

#### 理论贡献

- **贡献1：把 agent 级文本优化拆成四个可独立测试的环节**
  - 创新点：Execution / Evidence / Update / Selection 四问，任一为否即端到端失败。这个分解本身就是诊断工具。
  - 学术价值：此前的 prompt 优化工作报告的都是端到端数字，失败时无法定位原因。
  - 影响范围：任何"从经验优化文本"的系统都能用这套四问自检。

- **贡献2：用容量测试排除"文本策略无效"这一替代解释**
  - 创新点：先证明人写策略有效（+5.00），再证明学出来的无效——**把"策略文本没用"和"学不出来"彻底分开**。
  - 严谨性细节：人工规则 15–38 词、学习器限额 80 词，因此**字数限制不能解释这个 gap**。这个对照做得很到位。

- **贡献3：把瓶颈定位到"生成 + 选择"两个界面**
  - 32 条规则的人工分类给出机制证据：格式不是问题（仅 2 条 malformed），**语义错误与实例过拟合才是**（14 条）。

#### 实际应用价值

- **场景1：给"自动 prompt/策略优化"泼冷水的现实校准**
  - 在 7B 冻结智能体 + 文本游戏这个设定下，包括官方 GEPA 在内的方法都不能可靠超过固定 prompt。**任何声称"我们从失败中学出了更好的 prompt"的工作，都应该报告与固定 prompt 的配对区间。**
- **场景2：规则质量的分类 schema 可直接复用**
  - grounded strategy / generic heuristic / instance shortcut / semantic error / malformed —— 这五类可以做成生成规则的自动质检维度。
- **场景3：trigger-action-scope-exception 四要素**
  - 这是"可部署策略"的最小结构定义，可以直接作为规则生成的输出 schema 约束。

#### 领域影响

- **短期**：为 TextGrad/GEPA 系工作在 agent 场景下的适用性划出边界。
- **中期**：推动"更新算子"与"选择器"的分别改进（作者明确提出两条优先级）。
- **长期**：如果 trigger/scope 的恢复问题被解决，agent 级文本优化才真正可用。

### 方法优势详解

#### 优势1：实验设计的对照结构极其干净
Capacity → Evidence → Credit → Search 四层递进，每层都配 end-to-end 对照（vs fixed）。**"Evidence +3.75 但 End-to-end −1.88"这一对数字**是全文的核心——它证明中间步骤改善不等于最终改善。

#### 优势2：定量 + 定性双证据
数字给出"失败了"，32 条规则的人工分类给出"为什么失败"。GEPA Mistral 策略"引入不存在的钥匙和撬棍"这种例子比任何统计量都直观。

#### 优势3：诚实的自我限定
- 反复强调 human policy 是**特权信息**、是**容量上界**而非自主方法。
- 明确说区间是探索性的、不做多重比较校正。
- Ethical Considerations 里提到"一条学到的规则可能把一个错误扩散到许多后续任务"，并建议记录规则来源、部署前测试受保护行为、限制更新范围、支持回滚。

### 局限性分析

#### 局限1：只有两个 7B 模型、三个文本基准（作者自述）
- 可能不迁移到 web、软件、机器人或安全关键智能体。
- **这是最重要的局限**：7B 模型本身的指令遵循与抽象能力有限，"学不出好规则"可能部分是模型能力问题而非方法问题。更强的模型（如 GPT-5 级）可能结果不同。

#### 局限2：反事实研究只产出 7 条有效规则（作者自述）
- 这限制了关于更新算子的结论。验证集每族只有 8 个实例。

#### 局限3：GEPA 测试的设定偏窄（作者自述）
- 只用一个基准、用同一个 7B 模型做 acting 和 reflection、且比单规则研究用了更多构造 rollout。
- **用 7B 模型做反思**是明显的弱点——GEPA 原论文的效果依赖强反思模型。

#### 局限4：未做匹配对比 RAPOA / Reflexion / ExpeL / 权重训练方法（作者自述）

#### 局限5（本人补充）：规则分类是单编码、非盲、未双编码
- 作者自述 "single-coder, not blind, and not independently double-coded"。7/32 grounded 这个关键数字缺少可靠性检验。
- **对比 GovMem 那篇做了双人独立标注并报告 $\kappa$**，这里的定性证据严谨度稍逊。

#### 局限6（本人补充）：绝对成功率过低
- fixed 基线只有 15.63%–18.75%。在这么低的基线上，±1–2 点的差异信噪比很差，而所有 end-to-end 结论都建立在 1–2 点的差异上。
- 若基线成功率能提到 50%+，结论的稳健性会强得多。

### 适用性与场景分析

**结论可信的场景**：小模型（7B 级）、冻结权重、文本游戏类序贯任务、单条短规则的策略形式。
**结论未必成立的场景**：强模型作为学习器/反思器、规则库而非单规则、有密集中间奖励的环境。

## 与相关论文对比

### 与今日同批四篇的关系（本文提供的是"反面校准"）

| 论文 | 声称从 trace 学到了什么 | 本文对它的启示 |
|------|----------------------|--------------|
| [[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces\|推理原语归纳]] | 推理原语库，超源 +44pp | **看似矛盾，实则互补**：那篇归纳的是**成功**轨迹里的高频推理动作（有正样本聚合）；本文归纳的是**失败**轨迹里的因果教训（需要信用分配）。**从成功中提炼共性 ≪ 从失败中定位原因** —— 难度完全不同 |
| [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills\|SkillDisCo]] | PFSM 可执行技能，SR 99.3% | 同样只用成功轨迹（作者自述局限"Requires successful traces"）。本文解释了**为什么它们都避开失败轨迹**——因为失败归因根本做不好 |
| [[20_Research/Papers/AgentSkill/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO\|Skill-Pro]] | 语义梯度 + PPO Gate | **最直接的对话对象**。Skill-Pro 的语义梯度做的正是本文说做不好的事（从轨迹归因出改进方向），但它有两个本文没有的东西：**① 批级聚合过滤矛盾信号；② PPO Gate 用数值优势而非开发集均值做选择**。本文说"selector 应该用配对的、族感知的验证 + 不确定性估计 + 最小支持度 + 显式回归约束"——**PPO Gate 正是这样一个 selector** |
| [[20_Research/Papers/智能体记忆/GovMem_When_Not_to_Write_Memory\|GovMem]] | 依赖感知的写入治理 | 两篇都是诚实的负面结果论文，都指向**选择/拒绝环节**是真瓶颈 |

> **今日最重要的交叉结论**：本文的 "the gate accepts a rule that lowers completion by 20 points, yet rejects one that raises it by 5" 与 GovMem 的 "0/133 safe automatic promotions"，以及 Skill-Pro 消融中 "w/o Score (FIFO) 退化最严重（−85.8%）"——**三篇独立工作从三个角度得出同一个结论：筛选/保留机制比生成机制更关键，而当前的筛选机制普遍不可靠。**

### Reflexion / ExpeL

- **关系类型**：narrower question
- Reflexion 为**同一任务**的下一次尝试写反馈（重试控制器）；ExpeL 抽教训后检索。RulePI 要求策略在**没见过当前测试任务失败**的情况下就有帮助——这是更严格也更实用的设定。

### TextGrad / GEPA

- **关系类型**：evaluates / stress-tests
- 本文直接测官方 GEPA，因为它是"强的冻结权重优化器"。结论：在这个设定下 GEPA 增益 1.25 点、区间跨零、模型间方向矛盾。

## 技术路线定位

### 所属技术路线

**冻结权重的文本策略优化** 中的**诊断与边界界定**分支。特点：
- 不提出新优化器，而是拆解现有范式的失败点；
- 用容量测试建立上界，用端到端测试暴露差距；
- 定性 + 定量双证据。

### 技术路线发展历程

```
TextGrad / ProTeGi / PACE（输入-输出系统的文本梯度）
      ↓
Reflexion / ExpeL（agent 的语言经验存储，但是重试或检索）
      ↓
GEPA / RAPOA / Feedback Descent（更强的搜索与反馈）
      ↓
本文：拆解 agent 级 TextGrad，定位到 Update + Selection 两个界面失败  ← 本文
      ↓
未来：类型化多候选生成 + 族感知配对验证 + 显式回归约束
```

### 本文在技术路线中的位置

- **承上**：接受 TextGrad 的"文本即梯度"框架，把它推到 agent 场景做压力测试。
- **启下**：给出两条明确的改进优先级（见下），并要求未来研究在**匹配的 rollout 与 token 预算**下对比，报告候选产出率、接受校准、族级效应和部署成本。
- **关键节点**：**第一次把"能执行"与"能学出"严格分离并各自量化**。5.00 vs −1.88 这组对照会成为该方向的标准参照。

## 未来工作建议

### 作者建议的两条优先级
1. **更新算子（Update operators）**：应当**保留匹配分支提供的比较结构**，并生成**多个类型化候选**或**组合式策略集**，而不是单条规则。
2. **选择器（Selectors）**：应当使用**配对的、族感知的验证**、**不确定性估计**、**最小支持度**和**显式回归约束**。

未来研究还应在匹配的 rollout 与 token 预算下对比这些设计，并报告候选产出率、接受校准、族级效应与部署成本。

### 基于分析的未来方向

1. **把 Skill-Pro 的 PPO Gate 接进 RulePI 的 selection 环节**
   - 动机：本文说 selector 需要"配对验证 + 不确定性 + 最小支持度 + 回归约束"，而 PPO Gate 的 clipped surrogate 恰好提供了**离线反事实的配对评估**且天然带信任域（回归约束）。
   - 这是今日五篇里第二值得做的组合（第一是 GovMem 的依赖感知接进 SkillDisCo 的 $r_k$）。

2. **强制输出 trigger-action-scope-exception 四要素**
   - 本文诊断出提议器"丢掉了这个结构"。那就把它变成**强制的输出 schema**——这与 Anything2Skill 的 skill contract、Skill-Pro 的 $\langle\mathcal{I},\pi,\beta\rangle$ 三元组、SkillDisCo 的技能规格四元组完全同构。**四篇论文独立收敛到同一个 schema，说明这是对的方向。**

3. **换更强的学习器/反思模型重跑**
   - 当前 acting 与 reflection 用同一个 7B 模型。用强模型做反思、弱模型做执行（正如 SkillDisCo 的 GPT-4o 归纳 → Qwen3.5-9B 执行），可能改变结论。**这是验证"是方法问题还是模型能力问题"的关键实验。**

4. **提高基线成功率再测**
   - 15.63% 的基线上 ±1–2 点信噪比太差。换更简单的任务族或更强的 actor，让基线到 50%+ 再看差距是否依然存在。

5. **把失败轨迹用于生成禁用条件而非正向规则**
   - 本文证明从失败中学**正向策略**很难。但从失败中学 **contraindications（禁用条件）**可能容易得多——"在 X 情况下不要做 Y"比"在 X 情况下应该做 Z"的归纳负担小。这正好补上 skill contract 里的 contraindications 一栏。

## 我的综合评价

### 总体评分

**8.3/10** —— 实验设计的对照结构是今日五篇里最干净的（Capacity/Evidence/Credit/Search 四层，每层都配 end-to-end 对照），定量与定性证据互相印证，自我限定诚实。扣分在于：只有 7B 模型（"学不出"可能部分是模型能力）、基线成功率过低导致信噪比差、规则分类是单编码未双盲、GEPA 用 7B 做反思偏弱。

> **元评价**：与 GovMem 一样，这是一篇"分数不代表重要性"的论文。它作为负面结果论文极其有价值——**它告诉你从失败轨迹学策略这条路目前走不通，以及具体卡在哪两步**。

### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 7/10 | 不提出新方法（作者明说）；创新在实验设计与问题分解，四问框架是实质贡献 |
| 技术质量 | 9/10 | 容量测试排除替代解释、字数限额对照、配对 bootstrap、训练/开发/留出严格分离——对照设计非常扎实 |
| 实验充分性 | 8/10 | 6160 条记录、四层测试、32 条规则人工分类；但只有 2 个 7B 模型、基线成功率低、规则分类单编码 |
| 写作质量 | 9/10 | 句子短而清晰，四问框架贯穿全文，Limitations 一节列了 9 条且都是实质的 |
| 实用性 | 8/10 | 结论直接改变工程决策（别指望从失败轨迹自动学策略）；规则五分类与四要素 schema 可直接用 |

### 重点关注

**值得关注的技术点**
1. **Capacity +5.00 vs End-to-end −1.88** —— 全文最核心的一组对照，把"策略有效"与"能学出策略"彻底分开。
2. **trace 只把 grounded strategy 从 3/16 提到 4/16** —— 更丰富的证据几乎没提高规则质量，这是"证据不是瓶颈"最直接的证据。
3. **闸门接受 −20 点的规则、拒绝 +5 点的规则** —— 选择环节独立失败的铁证。
4. **trigger / action / scope / exception 四要素** —— 可部署策略的最小结构定义。
5. **32 条规则五分类：仅 2 条格式错误，14 条语义错误或实例特异** —— 失败不在表达形式，在归纳内容。
6. **人工规则 15–38 词 vs 学习器 80 词限额** —— 优雅地排除了"字数不够"这个替代解释。

**需要深入理解的部分**
- 附录中的 exact evidence limits、prompts 与 selection rules。
- per-family 的异质性表（作者明确说只作为异质性展示，不是八个额外声明）。

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关（今日同批精读）
- [[20_Research/Papers/AgentSkill/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO|Skill-Pro]] — 语义梯度做的正是本文说做不好的事，但有批级聚合 + PPO Gate 两道本文缺的保险
- [[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces|推理原语归纳]] — 从**成功**轨迹聚合共性成功；本文从**失败**轨迹归因失败。难度不对等
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 明确只用成功轨迹，本文解释了这个选择背后的原因
- [[20_Research/Papers/智能体记忆/GovMem_When_Not_to_Write_Memory|GovMem]] — 另一篇诚实的负面结果，同样指向筛选环节

### 背景相关
- TextGrad — 本文的直接前身与被压力测试的对象
- GEPA — 本文直接测的强冻结权重优化器
- Reflexion / ExpeL — 语言经验存储，但设定更宽松（重试 / 检索）
- ProTeGi / PACE / RAPOA / Feedback Descent / Kintsugi — prompt 与控制逻辑优化的邻近工作
- StarPO / GRPO / JERP / HiPER / HCAPO / LangMARL — 改权重的信用分配方法

### 同期
- [[2026-07-27阅读报告]] — 今日课题「从 agent trace 提炼 policy/skill」完整精筛

## 外部资源

- arXiv 摘要页：https://arxiv.org/abs/2607.20668
- PDF：https://arxiv.org/pdf/2607.20668

> [!tip] 关键启示
> **有用的策略文本存在（人写的 +5.0 点），但从轨迹自动学不出来（trace −1.88、branch −1.25、GEPA +1.25 区间跨零）。** 瓶颈不在执行、也不在证据质量——逐步 trace 只把 grounded strategy 从 3/16 提到 4/16。真正卡住的是两个转换：**① 从局部比较恢复出 trigger/action/scope/exception 四要素；② 用开发集判断该不该保留这条规则**。第二点的失败尤其刺眼：闸门接受了让完成率跌 20 点的规则，却拒绝了让它涨 5 点的规则。

> [!warning] 注意事项
> - 只有两个 7B 模型、三个文本基准；"学不出"可能部分是模型能力而非方法问题
> - fixed 基线成功率仅 15.63%–18.75%，所有端到端结论建立在 ±1–2 点的差异上，信噪比差
> - GEPA 用同一个 7B 模型做 acting 与 reflection，弱于其原设定
> - 32 条规则的人工分类是单编码、非盲、未双编码
> - human policy 是**特权信息**（人写规则 + 人做 family 路由），只是容量上界，不是自主方法

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐。做「从失败中学习」的人必读——它把这条路走不通的原因拆到了具体的两个界面，并给出了明确的改进优先级（多候选类型化生成 + 族感知配对验证）。
