---
date: "2026-08-08"
paper_id: "arXiv:2608.03468"
title: "ToolLIFT: Lifting Tool-Specific Trajectories into Function-Level Graphs for Generalizable Tool Planning"
authors: "Xiuhui You, Jiayi Luo, Zichao Shen, Qingyun Sun, Ziwei Zhang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Tool-Planning
  - Function-Level-Workflow-Graph
  - Trajectory-Lifting
  - Tool-Selection
  - Dataflow-Learning
  - GRPO
  - Skill-Extraction
quality_score: "8.1/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# ToolLIFT: Lifting Tool-Specific Trajectories into Function-Level Graphs for Generalizable Tool Planning

## 基础信息
- **论文ID**：arXiv:2608.03468
- **作者**：Xiuhui You, Jiayi Luo, Zichao Shen, Qingyun Sun, Ziwei Zhang
- **机构**：北京航空航天大学 Beihang University（School of Computer Science and Engineering）
- **发布时间**：2026-08（arXiv 投稿）
- **会议/期刊**：AAAI 2027 投稿（aaai2027.sty）
- **链接**：[arXiv](https://arxiv.org/abs/2608.03468) | [PDF](https://arxiv.org/pdf/2608.03468)

## 摘要

### 英文摘要
Historical tool-use trajectories provide valuable experience for large language model (LLM) agents to plan and coordinate tool usage. Existing approaches directly construct tool-level graphs from these trajectories, but the resulting graphs remain tied to specific tools and are hard to generalize across tool sets. To tackle this challenge, we find that despite differences in the tools involved, analogous tasks often share a common function-level workflow structure, which serves as a potentially more transferable abstraction for tool planning. Based on this insight, we propose ToolLIFT, a framework that lifts tool-specific trajectories into a function-level workflow graph (FWG) for generalizable tool planning. Specifically, we first propose a trajectory-lifting mechanism that encodes workflow structures in the FWG and shares collaboration experience across tools. Then, building on the global structure of the FWG, we introduce decoupled workflow planning and tool selection to align individual tool choices with the overall workflow. Lastly, to ensure reliable tool dataflow, we adopt Reinforcement Learning (RL) and propose source-gated and skill-specific rewards to maintain source-traceable information flow across tool calls. Experiments on two in-distribution (ID) and three out-of-distribution (OOD) benchmarks show that ToolLIFT consistently outperforms state-of-the-art baselines, demonstrating strong generalization to unseen tool sets.

### 中文翻译
历史工具调用轨迹为 LLM 智能体规划和协调工具使用提供了宝贵经验。现有方法直接从这些轨迹构造**工具级图（tool-level graphs）**，但得到的图仍然**绑定于具体工具，难以跨工具集泛化**。为应对这一挑战，我们发现：尽管涉及的工具不同，**模拟任务往往共享共同的函数级工作流结构**——这是对工具规划更可迁移的抽象。基于此洞见，我们提出 **ToolLIFT**，一个把工具特定轨迹**提升（lift）为函数级工作流图（FWG）**以用于可泛化工具规划的框架。具体地：首先提出**轨迹提升机制**，在 FWG 中编码工作流结构、跨工具共享协作经验；然后基于 FWG 的全局结构，引入**解耦的工作流规划与工具选择**，让具体工具选择与整体工作流对齐；最后，为保证可靠的工具数据流，采用强化学习（RL），提出**源门控与技能特定奖励**，在工具调用间维持来源可追溯的信息流。在两个分布内（ID）和三个分布外（OOD）基准上的实验表明，ToolLIFT 一致优于 SOTA 基线，展现出对未见工具集的强泛化。

## 1. 解决什么问题？

### 背景
LLM 智能体可以复用历史经验来完成复杂任务，而不是每次从零推理。**工具调用轨迹**记录了"多个工具如何通过调用序列和数据依赖协作"的经验，因此把单条轨迹的协作经验聚合成可复用结构，成了重要研究方向。现有工作（ToolNet、GTool、NaviAgent、AutoTool、ToolExpNet）构造**工具级图**：节点是工具、边是历史使用派生的关系。

### 问题是什么
1. **跨工具集难泛化**：工具级图只把协作经验绑定到历史轨迹里见过的工具。罕见工具连接稀疏，而**未见工具集的工具可能完全孤立于图**。模拟任务换了工具集就失效。
2. **缺全局视角**：现有方法在图上逐步搜索局部工具转移来构造计划，没有一个全局一致的工具计划。逐步决策在看不到整体工作流结构时就提交具体工具，容易短视导致整体计划失败。
3. **参数级数据流不可靠**：规划时不仅要确定工作流结构，还要填工具参数。中间工具输出在上下文里越积越多，识别每个参数的**正确来源**越来越难，容易幻觉数值或错误依赖。

**核心洞见**（Figure insight）：**用不同工具集实例化的模拟任务，往往共享相同的函数级工作流结构**——对应位置的工具不同，但承担同样的功能角色。函数级抽象比具体工具更可迁移。

## 2. 用了什么方法？

### 核心思想
**提升（lift）到函数级**：把具体工具按功能特征抽象成"函数"，把工具级轨迹提升为函数级工作流，聚合成**函数级工作流图（FWG）**；基于 FWG 全局结构做**解耦的工作流规划 + 工具选择**；再用 **RL（GRPO）+ 源门控/技能特定奖励**学习跨调用的来源可追溯数据流。三管齐下：经验跨工具共享、全局一致的规划、可靠的参数数据流。

### 方法架构

![ToolLIFT method](images/Method_page1.png)

**组件一：轨迹提升构造 FWG（Trajectory Lifting）**
- **工具→函数提升**：LLM 把每个训练工具 schema $d_t$ 分解为**功能描述** $d_t^{\mathrm{func}}$ 和**领域描述** $d_t^{\mathrm{dom}}$（分离功能与领域专属信息，跨域可比）；只用 $d_t^{\mathrm{func}}$ 用 BGE-M3 编码 → UMAP 降维 → K-means 聚类（$L$ 由轮廓系数 silhouette 选，默认 $L{=}30$），得函数簇 $\mathcal{C}=\{c_1,\dots,c_L\}$，映射 $\phi:\mathcal{T}\to\mathcal{C}$。
- **轨迹提升**：工具级轨迹 $\mathcal{W}_t^{(m)}$ 提升为函数级工作流 $\mathcal{W}_c^{(m)}=\phi(t_k^{(m)})$；统计相邻函数对转移计数并行归一化成转移概率 $w(c,c')$，构成有向加权图 $\mathcal{G}_{\text{fwg}}=(\mathcal{C},\mathcal{E},w)$。保留自转移（功能角色可在工作流内重复）。
- **冷启动转移继承**：未见工具 $t_{\text{new}}$ 提升后归到最近质心簇 $\phi(t_{\text{new}})=\arg\min_c\|\tilde e_{t_{\text{new}}}-\mu_c\|_2$，继承其函数的 FWG 转移。

**组件二：解耦工作流规划与工具选择**
- **FWG 引导的工作流规划**：把候选工具映射为函数角色，取 FWG 诱导子图并序列化为文本（按 $w$ 降序列出每个函数的出邻），作为软证据；规划器一次调用生成**完整函数级工作流** $\mathcal{W}_c=(c_{\sigma(1)},\dots,c_{\sigma(K)})$，而非逐步遍历。
- **函数覆盖奖励**：用多重集 Jaccard 比较预测与目标工作流（容忍独立调用的多种合法线性化）：
  $$R_{\mathrm{func}}^{(1)} = 2\rho \cdot \frac{\mathrm{MJ}(\hat{\mathcal{W}}_c,\mathcal{W}_c^*) + I(\hat{\mathcal{W}}_c,\mathcal{W}_c^*)}{1+|\mathcal{W}_c^*|} - \rho$$
- **工作流约束的工具选择**：给定 $\mathcal{W}_c$，工具生成器在对应函数簇里选具体工具，得 $\hat{\mathcal{W}}_t$，约束 $\phi(\hat t_k)=c_{\sigma(k)}$。**工具匹配奖励** $r_{\mathrm{match}}$（ToolRL 改编）：工具集 Jaccard + 匹配调用参数名集 Jaccard。

**组件三：RL 数据流学习（Source-Traceable Tool Calls）**
- 每个参数是**直接参数** $a\leftarrow x$（来自查询/静态上下文）或**引用参数** $a\leftarrow \mathrm{out}(p_j)$（$j<i$，来自前序工具输出）。$j<i$ 编码数据流先序而不强制独立调用顺序。
- **源门控 + 技能特定参数奖励**：
  $$r_{\mathrm{val}}(\hat v,v^*) = \begin{cases} 0, & \tau(\hat v)\ne\tau(v^*) \\ \mathds{1}[\hat v=v^*], & \tau(v^*)=\mathrm{reference} \\ \mathrm{ROUGE\text{-}L}_{\mathrm{F1}}(\hat v,v^*), & \tau(v^*)=\mathrm{direct} \end{cases}$$
  先验**源类型**（不匹配给 0），再按类型打分：引用只有指对来源才有效（精确匹配），直接值用 ROUGE-L F1（容忍多种合法文本实现）。

**两阶段 GRPO 训练**：Stage 1 用 FWG 训练工作流规划器；Stage 2 训练工具生成器做工具选择 + 显式数据流建模。还加**工作流扰动**（概率 $\epsilon_{\mathrm{pert}}{=}0.2$ 扰动输入工作流，仍按真值工具调用算奖励），防止生成器过度依赖完美工作流输入、让规划器错误在推理时传播。

### 关键创新
1. **轨迹提升（Trajectory Lifting）到函数级** — 把"协作经验"从工具绑定中解放出来，跨工具集共享；冷启动继承让未见工具直接受益于同函数工具积累的经验。
2. **解耦的全局工作流规划 + 工具选择** — 先产出完整函数级工作流（看清全局），再按函数约束选具体工具，避免逐步决策的短视。
3. **源门控 + 技能特定 RL 奖励** — 显式区分"直接值/引用"两种参数来源，先验源类型再按类型打分，学出来源可追溯、反幻觉的数据流。
4. **工作流扰动训练** — 模拟端到端错误传播，让工具生成器学会用查询纠正内容规划器的小错。

## 3. 实验怎么设计的？

### 数据集
- **训练/ID**：HuggingFace（AI 模型组合任务）、Multimedia（媒体处理）——用它们的 held-out 测试集做 ID 评估。
- **OOD（工具集与训练不相交）**：DailyLifeAPIs（日常 API 任务）、ToolAlpaca（跨服务类别的模拟 API）、Seal-Tools（含嵌套调用的挑战性多工具任务）。

### 基线方法
- **Tool-Planner**：相似 API 分组为 toolkit，做 toolkit 内替换 + 跨 toolkit 重规划。
- **ToolNet**：构造工具依赖图做图遍历。
- **GTool**：构造工具依赖图做调优式图推理。
- **DFSDT**：免训练的深度优先树搜索。
- **ToolRL**：用 RL + 细粒度奖励训练工具使用策略。

两个 LLM 骨干：Qwen2.5-7B-Instruct、Llama-3.1-8B-Instruct。

### 评估指标
- **Overall Accuracy (Acc)**：规则 + LLM-as-a-Judge 验证下计划（工具调用 + 参数）正确的比例。
- **Node F1 ($n$-F1)**：预测与目标工具集的 F1。
- **Link F1 ($l$-F1)**：预测与目标依赖链接集的 F1。
- **Source Error Rate (SER)**：错误识别的参数来源百分比（评估来源追溯）。

### 主要结果（Llama 骨干，Acc 重点）

| 基准（ID/OOD） | GTool | ToolRL | **ToolLIFT** |
|----------------|-------|--------|--------------|
| HuggingFace (ID) | 68.34 | 76.07 | **77.44** |
| Multimedia (ID) | 73.66 | 78.88 | **80.38** |
| DailyLifeAPIs (OOD) | 48.22 | 64.61 | **69.30** |
| Seal-Tools (OOD) | 43.37 | 53.41 | **56.63** |
| ToolAlpaca (OOD) | 30.61 | 35.78 | **40.68** |

- **ID**：两个骨干都最高 Acc；Llama 上比最强基线 +1.37/+1.50（HuggingFace/Multimedia），$n$-F1、$l$-F1 全 ID 设置最优。
- **OOD 优势更明显**：Llama 上比最强基线 +4.69/+3.22/+4.90（DailyLifeAPIs/Seal-Tools/ToolAlpaca），$n$-F1、$l$-F1 同样提升——强泛化到未见工具集。

### 进一步分析
- **跨工具经验共享**：把实例按训练轨迹中所需工具最小出现次数分成 rare/moderate/frequent。ToolLIFT 在 rare 组增益最大（HuggingFace 上 Acc +1.44、$l$-F1 +0.73；Multimedia 上 +2.81/+1.37 对比其 tool-graph 变体）——**工具级证据稀疏时轨迹提升最有用**。
- **全局规划 vs 链长**：medium 链（3–4 调用）增益最大；短链余地小，长链错误累积抵消部分收益。
- **来源追踪**：ToolLIFT 比用 $r_{\mathrm{val}}^{\mathrm{EM}}$（精确匹配替代依赖感知奖励）的变体在所有数据集上降低源错误率——显式学数据流确实保住参数来源依赖。
- **簇数敏感性**：准确率随 $L$ 从 10→40 升、$L{=}50$ 降；轮廓系数选的 $L{=}30$ 已近最优（仅比 ID/OOD 峰值低 0.28/0.06）。太少簇把不同功能合并、转移不精确；太多簇把相似工具分开、削减簇内共享证据。

## 4. 消融实验与结论

### 消融设计
- **w/o FWG**：去掉 FWG 编码的经验，保留工作流规划器。
- **w/o workflow planner**：直接预测工具调用。
- **$r_{\mathrm{val}}^{\mathrm{EM}}$**：用精确匹配替代依赖感知的参数奖励。
- **w/o perturbation**：$\epsilon_{\mathrm{pert}}{=}0$，只用真值工作流训练生成器。

### 关键结论
1. **FWG 对 OOD 泛化最关键**：去掉 FWG 在 DailyLifeAPIs 上 Acc 降幅大于 HuggingFace，说明它把协作结构迁移到未见工具集的价值。
2. **工作流规划提供任务级上下文**：去掉它在 OOD（DailyLifeAPIs）上降幅更大，函数级规划对工具选择与依赖预测有实际帮助。
3. **依赖感知奖励保住来源**：$r_{\mathrm{val}}^{\mathrm{EM}}$ 削弱参数来源识别信号。
4. **工作流扰动防错误传播**：去掉它造成最大的 OOD 退化，也降 ID 性能——防止小的规划错误扩散到工具调用计划。

## 5. 借鉴价值

### 对该领域的贡献
把"工具规划经验"从**工具绑定**提升为**函数级工作流**：提出 FWG + 轨迹提升 + 解耦规划 + 来源可追溯 RL 数据流四件套，在 ID 全优、OOD 大幅领先（+3~+5 Acc），证明函数级抽象是跨工具集可迁移的中间表示。SER 指标首次显式评估参数来源追溯。

### 横向对比
- 与 **SkillDisCo（轨迹→程序技能蒸馏）**：同为抽取层，但 SkillDisCo 造的是**可读的程序化技能文本**，ToolLIFT 造的是**函数级工作流图**（结构化、可转移、跨工具共享）——本文把"轨迹→图"的产物从技能文本升级为可泛化的图结构，与 HiSkill 的"层次技能图"同属结构化递进。
- 与 **SkillTrace 的 SOG**：SkillTrace 用 SOG 做**审计 }\（溯源），ToolLIFT 用 FWG 做**规划**（生成），两者都是"轨迹→图"但服务于治理层 vs 抽取层不同目的。
- 与 **HiSkill（层次技能图）**：ToolLIFT 是"函数级工作流图（扁平）+ 工具选择"，HiSkill 是"层次技能图（分层组织）"——抽取层结构化的两种形态。

### 局限性
- **依赖工具 schema 的 LLM 功能/领域分解**：分解质量影响聚类，进而影响 FWG。
- **$L$（簇数）需调**：虽有轮廓系数自动选，但仍是超参数。
- 主实验是规划生成（plan），未做完整执行端到端下游任务评估（SER 只看生成计划中的参数来源，不保证真实执行）。
- 两阶段 GRPO 训练成本不低（H200）。

## 6. 与已有笔记的对比分析

> 深读时自动对比：抽取层已有笔记。

### 同领域已有笔记
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo：Distilling Agent Traces into Reusable Procedural Skills]]（抽取层·文本技能）
- [[20_Research/Papers/智能体记忆/SkillTrace_Multi-Trace_Provenance_Auditing_for_LLM-Agent_Skill_Reuse|SkillTrace：SOG 溯源审计]]（治理层·图结构）

### 对比分析

| 对比维度 | 本文 ToolLIFT | 已有论文 SkillDisCo | 差异分析 |
|----------|--------------|--------------------|----------|
| 核心问题 | 轨迹→**可泛化函数级工作流图**用于工具规划 | 轨迹→**可复用程序化技能** | 同为抽取层，产物形态不同：图 vs 文本 |
| 方法范式 | 工具→函数聚类 + FWG + 解耦规划 + RL 数据流 | 轨迹→程序化技能蒸馏 | 结构化 vs 语义化 |
| 泛化取向 | 跨**工具集**泛化（OOD 转移） | 跨任务复用 | 本文显式测 OOD 工具集 |
| 结论一致性 | 抽取层产物越结构化越可迁移 | 抽取层产物越语义越可读 | **互补**：结构化图规划 + 可读技能解释 |

| 对比维度 | 本文 ToolLIFT | 已有论文 SkillTrace | 差异分析 |
|----------|--------------|--------------------|----------|
| 三层位置 | 抽取层（正造工具规划结构） | 治理层（反查技能溯源） | trace→skill 流水线两端 |
| 图结构 | FWG（函数角色 + 转移） | SOG（操作块 + 三视图） | 同为"轨迹→图"，目的相反 |

### 位置定位
- **本文在领域中的位置**：抽取层的**结构化递进**代表——把 SkillDisCo 的"文本技能"升级为"函数级工作流图"，与 HiSkill 一起构成"轨迹→图"的子线。
- **与已有论文的演进关系**：SkillDisCo（文本技能）→ ToolLIFT（函数级图规划）/ HiSkill（层次技能图）是一条抽取层结构化递进线。
- **后续研究方向**：把 FWG 的泛化抽象与 SkillDisCo 的可读技能语义结合（图组织 + 文本解释）；把来源可追溯的 RL 数据流思路借鉴到治理层（如 SkillTrace 审计的"参数来源"信号）。

## 我的评价

**8.1/10** — 一个干净的抽象跃迁：把"协作经验"从工具绑定提升到函数级工作流，OOD 上 +3~+5 的显著增益和来源可追溯的 RL 数据流设计都很有说服力；与 SkillDisCo 形成抽取层"文本技能 vs 结构化图"的互补。局限在依赖 schema 分解质量与未做完整执行端评估。

## 相关论文
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 抽取层互补：文本技能 vs 函数级图
- [[20_Research/Papers/智能体记忆/SkillTrace_Multi-Trace_Provenance_Auditing_for_LLM-Agent_Skill_Reuse|SkillTrace]] — 治理层镜像：一条图管规划、一条图画审计

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.03468)
- [PDF](https://arxiv.org/pdf/2608.03468)