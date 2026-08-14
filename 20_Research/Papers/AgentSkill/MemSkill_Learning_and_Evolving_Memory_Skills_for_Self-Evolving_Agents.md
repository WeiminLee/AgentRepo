---
date: "2026-08-06"
paper_id: "arXiv:2602.02474"
title: "MemSkill: Learning and Evolving Memory Skills for Self-Evolving Agents"
authors: "Haozhen Zhang, Quanyu Long, Jianzhu Bao, Tao Feng, Weizhi Zhang, Haodong Yue, Wenya Wang"
domain: "AgentSkill"
tags:
  - 论文笔记
  - AgentSkill
  - memory-skill
  - self-evolving-memory
  - skill-bank
  - skill-evolution
  - trace-to-skill
  - memory-management
quality_score: "8.6/10"
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# MemSkill: Learning and Evolving Memory Skills for Self-Evolving Agents

## 基础信息
- **论文ID**：arXiv:2602.02474
- **作者**：Haozhen Zhang, Quanyu Long, Jianzhu Bao, Tao Feng, Weizhi Zhang, Haodong Yue, Wenya Wang
- **机构**：南洋理工大学（NTU，源码 `main.tex` / 致谢 NTU Start-Up Grant 提取）
- **发布时间**：2026-02-02（v2 2026-05-24）
- **会议/期刊**：ICML 2026（源码 `icml2026` 模板）
- **代码**：https://github.com/ViktorAxelsen/MemSkill
- **链接**：[arXiv](https://arxiv.org/abs/2602.02474) | [HTML](https://arxiv.org/html/2602.02474v2)

## 摘要

### 英文摘要
Most Large Language Model (LLM) agent memory systems rely on a small set of static, hand-designed operations for extracting memory. These fixed procedures hard-code human priors about what to store and how to revise memory, making them rigid under diverse interaction patterns and inefficient on long histories. To this end, we present MemSkill, which reframes these operations as learnable and evolvable memory skills, structured and reusable routines for extracting, consolidating, and pruning information from interaction traces. Informed by the design philosophy of agent skills, MemSkill employs a controller that learns to select a small set of relevant skills, paired with an LLM-based executor that produces skill-guided memories. Beyond learning skill selection, MemSkill introduces a designer that periodically reviews hard cases where selected skills yield incorrect or incomplete memories, and evolves the skill set by proposing refinements and new skills. Together, MemSkill forms a closed-loop procedure that improves both the skill-selection policy and the skill set itself. Experiments on LoCoMo, LongMemEval, HotpotQA, and ALFWorld demonstrate that MemSkill improves task performance over strong baselines and generalizes well across settings.

### 中文翻译
大多数 LLM 智能体记忆系统依赖一小撮**静态、手工设计的记忆操作**。这些固定流程把"该存什么、怎么改记忆"的人类先验硬编码进去，在不同交互模式下僵硬、在长历史上低效。为此我们提出 **MemSkill**，把这些操作重铸为**可学习、可进化的记忆技能**——从交互轨迹中提取、整合、剪枝信息的结构化可复用例程。借鉴 agent skills 的设计哲学，MemSkill 用一个**controller** 学习选择一小撮相关技能，配一个 LLM **executor** 产出技能引导的记忆。不止学习技能选择，MemSkill 还引入一个 **designer**，周期性复查选中技能产出错误/不完整记忆的 hard cases，通过提出精炼与新技能来**进化技能集**。一起构成闭环流程，同时改进技能选择策略与技能集本身。在 LoCoMo、LongMemEval、HotpotQA、ALFWorld 上的实验表明 MemSkill 相对强基线提升任务表现并跨设置泛化良好。

## 1. 解决什么问题？

### 背景
LLM 智能体的外部记忆依赖固定原语（add/update/delete/skip）或启发式模块来决定"存什么、怎么改、何时删"。这些把**人类先验硬编码成固定流程**，把 LLM 提取与修正交错进逐轮处理。问题在于：不同交互模式会让它僵硬，长历史会放大逐轮处理的低效与重复 LLM 调用。作者想说的是——**记忆构造本身也应该是一个可学习的、像 agent skill 一样的可复用抽象**，而不是固定的手工流程。

### 问题是什么
本文针对记忆系统的三个缺陷，提出理想记忆系统应满足三性：
- **(i) 最小人工先验**：不该手工编码"什么值得记"，记忆行为应由交互数据塑造、随任务需求进化。
- **(ii) 更大的提取粒度**：很多方法被调成固定单位（逐轮），长跨度会弱化；实际系统需要时能在大粒度提取。
- **(iii) 技能条件化、可组合的记忆构造**：应"选择并组合"一小撮当前上下文相关的技能、一次生成搞定，而非拆成专门模块。

核心洞察：**把记忆构造从"固定手工流水线"变成"适应性技能条件化生成过程"**——这与 trace→skill 谱系共享同一思想（从交互历史提取可复用技能），只是应用域落在"记忆管理"而非"任务执行"。

## 2. 用了什么方法？

### 核心思想
把记忆操作重铸为**共享技能库**里的可复用记忆技能，用 **controller 学习选技能 + LLM executor 技能条件化生成记忆**，再用 **designer 周期性从 hard cases 进化技能库**。形成"学习用技能 ↔ 进化技能库"的闭环。

### 方法架构

![[skill_method.png|1480]]

> 图2：MemSkill 架构。给定交互轨迹，按 span 处理：controller 基于当前文本 span + 检索到的记忆，从共享技能库选 Top-K 技能；LLM executor 一次 pass 应用选中技能更新该轨迹的记忆库。构建的记忆在记忆相关训练查询上评估提供任务奖励（优化 controller），query 级失败写进滑动 hard-case 缓冲；designer 周期性挖掘代表性 hard case 精炼既有技能、提出新技能。记忆库是 trace 专属，技能库是跨 trace 共享。

**三个核心组件 + 双库**：
- **技能库（Skill Bank）**：跨 trace 共享的可复用记忆技能。每个技能含 (i) 简短 description（用于表示与选择）+ (ii) 详细 content（指导 executor 提取/修正）。初始化为四个通用原语 **Insert / Update / Delete / Skip**，designer 逐步精炼并扩展。
- **controller（技能选择策略）**：在 span 级更新记忆（把轨迹按 token 切成定长连续 span 顺序处理）。对每个 span，基于 (i) 当前 span + (ii) 检索到的既有记忆做技能选择。为兼容不断进化的技能库，用**语义距离打分**而非固定维度 action head：
  $$h_t = f_\theta^{\mathrm{ctx}}([e(x_t); \bar{m}_t]), \qquad z_{t,i} = f_\theta^{\mathrm{score}}([h_t; u_i]), \qquad p_\theta(i\,|\,h_t) = \mathrm{softmax}(z_t)_i$$
  其中 $u_i$ 是技能 i 的 description 嵌入。用 Gumbel-Top-K 选有序 Top-K 技能集。
- **executor（技能条件化提取）**：给定选中技能，LLM 一次 pass 生成结构化记忆更新（条件化 span + 检索记忆 + 选中技能），减少重复逐轮处理。
- **designer（技能进化）**：维护滑动 hard-case 缓冲（query + 检索记忆 + 预测 + 参考答案 + 任务奖励 + 失败计数），用难度分数 $d(q)=(1-r(q))\cdot c(q)$ 排序、KMeans 聚类保多样性，挑选代表性失败；LLM 两阶段分析"缺什么/错什么"→ 提出精炼与新增技能。快照回滚 + 提前停止 + 进化后偏置探索新技能。

**controller 优化**：用 PPO + 下游任务表现做奖励。controller 动作是**有序 Top-K 列表（无放回）**，联合对数概率：
$$\pi_\theta(A_t\,|\,h_t)=\prod_{j=1}^{K}\frac{p_\theta(a_{t,j}\,|\,h_t)}{1-\sum_{\ell<j}p_\theta(a_{t,\ell}\,|\,h_t)}$$

### 关键创新
1. **把记忆操作重铸为可进化的技能库** — 从"固定手工记忆流水线"到"技能条件化的生成过程"。记忆技能 = 提取/整合/剪枝交互信息的可复用例程，是 agent skill 思想在记忆域的落地。
2. **controller + executor + designer 闭环** — 不只是学怎么用固定技能集，而是交替"学用技能"与"进化技能库"。RL 优化技能选择，LLM 从 hard cases 进化技能库。
3. **兼容进化技能库的表示** — 用技能 description 的语义距离打分而非固定维度 action head，`softmax(z_t)` 随技能库动态变化；Gumbel-Top-K 有序无放回选择 + 联合概率的 PPO。
4. **进化稳定性机制** — 快照回滚、难度分数筛 hard cases、聚类保多样性、受控进化步长，防止技能库漂移。

## 3. 实验怎么设计的？

### 数据集
- **LoCoMo**：10 条长对话样本，各约 200 训练查询，6/2/2 划分（去掉 adversarial 查询）。
- **LongMemEval-S**：超长对话（~100K token），去掉 abstention 问题，迁移评估约 100 样本。
- **HotpotQA**：分布迁移研究（50/100/200 拼接文档三档难度），把 LoCoMo 技能库直接迁移。
- **ALFWorld**：具身交互，ALF-Seen / ALF-Unseen 两子集，成功率 + 环境交互步数。
- **AppWorld**（附录）：交互式工具使用基准，Test-Normal / Test-Challenge，Pass Rate + 步数。

### 基线方法
No-Memory、CoN、ReadAgent、MemoryBank、A-MEM、Mem0、LangMem、MemoryOS、LightMem、AWM、ExpeL（记忆/经验基线的完整谱系）。

### 评估指标
- 对话基准（LoCoMo/LongMemEval）：**F1 分数 + LLM judge 分数（L-J）**
- 具身（ALFWorld）：**成功率（SR）+ 环境交互步数（#Stps）**
- 工具使用（AppWorld）：Pass Rate + 步数
- 成本：输入/输出 token + LLM 调用数

### 主要结果
- **主对比（LLaMA3.3 70B）**：LoCoMo L-J 53.82（vs A-MEM 49.71、MemoryOS 48.64）；LongMemEval L-J 60.89 迁移最优；ALFWorld 平均 SR 80.36（vs LightMem 74.83）。**Qwen 迁移**（零训练）：LoCoMo 54.14、ALFWorld 81.29，竞争力保持。
- **跨模型泛化**：只在 LLaMA 训练，直接迁移技能到 Qwen 仍超越强基线 → 技能捕捉可复用行为、可被不同 LLM 实例化。
- **跨数据集迁移**：LongMemEval 纯迁移 LoCoMo 技能库仍最优，不过拟合单基准。
- **分布迁移（HotpotQA）**：迁移技能库到文档式长文本，三档上下文全超 MemoryOS/A-MEM；K=7 最优。
- **无 in-context demo 的更严设置**：ALFWorld 平均 SR 57.71（LLaMA，vs LightMem 45.99）、63.83（Qwen），隔离记忆贡献。
- **AppWorld**：无 demo 设置下两模型平均 PR 最优（26.71 / 34.23）。
- **小模型**：Llama-3.1-8B 上仍最优（LoCoMo 27.23 / LongMemEval 30.20）。
- **成本**：SS=512 时 L-J 53.82 但仅 215 LLM 调用、249K in / 18K out tokens（vs MemoryOS 1288 调用、A-MEM 1548），span 级构造大幅降本。

### 消融（LoCoMo L-J）
| Variant | LLaMA | Qwen |
|---------|-------|------|
| **MemSkill** | **53.82** | **54.14** |
| w/o Ctrl（随机选技能） | 48.43 | 42.84 |
| w/o Des（固定四原语） | 46.50 | 36.15 |
| Ref.-only（只精炼不新增） | 47.45 | 48.88 |

→ 去掉 controller 或 designer 都降；**去掉 designer 降幅最大（尤其 Qwen 54.14→36.15）**；只精炼不新增也有增益但低于默认 → 技能选择与技能进化双双必要，新增技能比只精炼更有价值。

## 4. 消融实验与结论

### 消融设计
LoCoMo 上置换三个组件：**w/o Ctrl**（随机技能选择，保留其余）、**w/o Des**（固定四个初始原语，禁 designer）、**Ref.-only**（designer 只精炼不新增技能）。另做训练稳定性研究（快照回滚、hard-case 难度筛选、受控进化）。

### 关键结论
- **技能选择与技能进化都必要**：随机选技能显著降（53.82→48.43），禁 designer 降最多 → 学习"选对技能"和"进化技能库"是互补的。
- **新增技能 > 只精炼**：Ref.-only 优于静态原语但低于默认 → 提出新技能补覆盖未应对失败模式，比精炼既有更有信息量。
- **进化稳定性**：快照回滚、难度分数筛选、受控步长让技能库渐进改善、防漂移。
- **技能产生领域专化**：LoCoMo 技能强调时间上下文/活动细节，ALFWorld 技能强调动作约束/物体位置 → 进化技能反映数据的重复信息需求，而非固定"该记什么"的人类先验。

## 5. 借鉴价值

### 对该领域的贡献
把 **agent 记忆操作从固定手工流水线提升为可学习、可进化的技能库**——记忆技能 = 从交互轨迹提取/整合/剪枝的可复用例程。这是 agent skill 设计哲学在记忆管理域的落地，也是 trace→skill 思想向"记忆"应用域的一次重要延伸：**从同一交互轨迹，既提炼任务执行技能，也提炼记忆构造技能**。

### 横向对比
- **vs SkillDisCo / Trace2Skill / Skill-α（任务技能提炼）**：那些提炼**任务执行技能**（怎么调工具、怎么做任务）；MemSkill 提炼**记忆构造技能**（怎么从交互历史提取/整合/剪枝记忆）。同源（从交互轨迹提炼可复用技能）、不同落点（执行 vs 记忆）。
- **vs 记忆系统（MemoryBank/A-MEM/Mem0/MemoryOS/LightMem）**：那些是固定手工记忆流程；MemSkill 把记忆操作本身变成可学习可进化技能。作者明说 A-MEM、MemoryOS 用固定手工流程，MemSkill 从交互学并进化技能。
- **vs 技能进化类（SkillWeaver、EvoSOP）**：EvoSOP 进化任务执行 SOP；MemSkill 进化**记忆**技能。SkillWeaver 进化 web 交互技能；MemSkill 是记忆域。共享"从 hard cases 进化技能库 + 闭环"的机制。
- **vs 记忆压缩/自进化（MemHarness 等）**：MemHarness 主张记忆是重建的非回放；MemSkill 主张记忆构造是技能条件化的提取/整合/剪枝。视角互补。

### 局限性
1. **依赖下游任务信号做 RL 奖励** — controller 需要记忆相关训练查询的 F1/成功率，监督信号要求较高。
2. **技能库初始四个手工原语** — "Insert/Update/Delete/Skip" 仍是人工初始化，进化从固定起点出发。
3. **designer 是固定 LLM + 两阶段启发** — 进化质量依赖 LLM 分析 hard cases 的能力与 prompt 设计。
4. **训练成本**（自曝默认设置）**** — 进化前需训练 controller + 周期性 designer，作者称部署成本可平摊但未量化训练开销。
5. **记忆技能与任务执行技能的关系未深挖** — 未探究"记忆技能是否可被任务技能复用/联合进化"。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]（结构抽象，FSM 子图）
- [[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]]（轨迹→可迁移技能）
- [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]]（原子动作→SOP 迭代工具优化）
- [[20_Research/Papers/AgentSkill/MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction|MIND-Skill]]（多智能体归纳+演绎）

### 对比分析

| 对比维度 | MemSkill（本文） | EvoSOP | Trace2Skill | SkillDisCo |
|----------|-----------------|--------|-------------|------------|
| 提炼对象 | **记忆构造技能**（从交互轨迹提取/整合/剪枝记忆） | 任务执行 SOP（原子动作→标准作业程序） | 任务执行技能（轨迹局部教训→可迁移技能） | 任务执行结构（FSM 控制流子图） |
| 技能来源信号 | 交互轨迹 + hard cases | 交互轨迹（原子动作序列） | 轨迹局部经验 | 成功轨迹 |
| 进化机制 | designer 从 hard cases 精炼+新增技能 | 迭代工具优化进化 SOP | 无（静态提炼） | 无（静态提炼） |
| 学习范式 | RL（controller）+ LLM 进化（designer） | 非参数/迭代优化 | 轨迹局部启发 | 子图启发式流水线 |
| 应用域 | **记忆管理** | 任务执行 | 任务执行 | 任务执行 |
| 关系 | trace→skill 思想向**记忆域**延伸 + 技能进化 | 同谱系（任务域）+ 进化 | 同谱系（任务域，静态） | 同谱系（任务域，静态） |

### 位置定位
- **本文在领域中的位置**：**记忆域的 trace→skill 落地者**——把"从交互历史提炼可复用技能"这套思想从任务执行带到记忆管理，且带上了"技能进化"闭环。与任务执行线的 SkillDisCo/Trace2Skill/EvoSOP 并列，构成"同一思想、不同落点（执行 vs 记忆）"的对照。
- **与已有论文的演进关系**：任务执行线（SkillDisCo→Trace2Skill→Skill-α）都在提炼"怎么做任务"的技能；MemSkill 是记忆这条支线的代表——提炼"怎么构造记忆"的技能。EvoSOP 与 MemSkill 都带进化闭环，但一个进化任务 SOP、一个进化记忆技能。
- **后续研究方向**：① 记忆技能与任务执行技能联合进化（一个技能库同时覆盖"记什么"与"怎么执行"）；② 把 MemSkill 的 designer hard-case 进化机制嫁接回任务技能提炼（如给 Skill-α 的 rollback reward 加 hard-case mining）；③ 与 MemHarness"记忆是重建的"主张对照——MemSkill 是"技能引导的提取/整合"，MemHarness 是"重建"。

## 我的评价

**8.6/10** — 把 agent 记忆操作从固定手工流水线提升为可学习、可进化的记忆技能库（controller 选技能 + executor 生成 + designer 进化），闭环且跨模型/跨数据集/跨粒度泛化稳健，成本优势显著、消融清晰。局限在依赖下游任务信号、技能库初始原语仍手工、进化质量依赖固定 LLM designer。

## 相关论文
- [[From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]] — 对比：同进化闭环，但进化任务 SOP vs 记忆技能
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 对比：任务执行技能 vs 记忆构造技能
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 对比：任务执行结构 vs 记忆技能
- [[MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction|MIND-Skill]] — 相关：多智能体提炼 vs 记忆技能提炼

## 外部资源
- [arXiv](https://arxiv.org/abs/2602.02474)
- [HTML](https://arxiv.org/html/2602.02474v2)
- [GitHub](https://github.com/ViktorAxelsen/MemSkill)