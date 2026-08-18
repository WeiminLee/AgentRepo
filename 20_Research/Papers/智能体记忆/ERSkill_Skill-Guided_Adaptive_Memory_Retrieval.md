---
date: "2026-08-17"
paper_id: "arXiv:2608.12720"
title: "ERSkill: Evolving for Skill-Guided Adaptive Memory Retrieval"
authors: "Haolong Chen, Liang Zhang, Zhuo Li, Lei Xue, Guangxu Zhu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 自进化智能体
  - skill-guided-retrieval
  - retrieval-skill
  - experience-trie
  - double-frontier
  - skill-router-coevolution
  - 检索技能
  - 记忆检索
quality_score: "8.6/10"
pdf_path: "2608.12720.pdf"
created: "2026-08-17"
updated: "2026-08-17"
status: analyzed
---

# ERSkill: Evolving for Skill-Guided Adaptive Memory Retrieval

## 基础信息
- **论文ID**：arXiv:2608.12720
- **作者**：Haolong Chen, Liang Zhang, Zhuo Li, Lei Xue, Guangxu Zhu
- **机构**：深圳市国际工业与应用数学中心、深圳市大数据研究院、香港中文大学（深圳）、中山大学深圳校区、深圳环路研究院
- **发布时间**：2026-08-13
- **会议/期刊**：arXiv preprint（cs.CL, cs.AI）
- **链接**：[arXiv](https://arxiv.org/abs/2608.12720) | [PDF](https://arxiv.org/pdf/2608.12720) | [本地PDF](2608.12720.pdf)

## 摘要

### 英文摘要
While LLM agents increasingly rely on long-term memory for persistent interactions, the retrieval mechanisms governing this memory are rarely treated as evolvable components. This static approach limits performance on heterogeneous memory queries, which often demand diverse evidence construction strategies. To address this, we introduce ERSkill, a retrieval-centric framework for self-evolving, skill-guided memory access. ERSkill compiles interaction histories into a structured memory store and represents retrieval behaviors as executable skills composed of fundamental primitives. At inference time, a trained router dynamically matches each query to the optimal skill to construct tailored evidence for answer generation. To enable continuous improvement, ERSkill co-evolves the skill set and the router during training. It employs an experience trie to efficiently record explored retrieval paths, alongside a double-frontier mechanism that safely decouples the expansion of new skill capabilities from stable, router-facing deployment. Experiments across multiple agent memory benchmarks demonstrate that ERSkill substantially outperforms strong non-evolving and self-evolving baselines.

### 中文翻译
LLM 智能体越来越依赖长期记忆做持久交互，但**管理记忆的检索机制却很少被当作"可进化组件"**——这种静态方法是异构记忆查询的性能瓶颈：不同查询（精确事件定位 vs 因果推断）需要不同的证据构建策略。ERSkill 提出一个**检索中心的自进化框架**：把交互历史编译成结构化记忆存储，把检索行为建模为"由基础原语组成的可执行技能"。推理时，一个训练好的路由器动态匹配查询到最优技能；训练时，技能集与路由器**共同进化**，用 experience trie 记录已探索的检索路径，用 double-frontier 机制把"新技能能力扩张"与"面向路由器的稳定部署"安全解耦。在多个 agent 记忆 benchmark 上显著超越强基线，总体平均（F1/BLEU-1/LLM-judge）相对提升 31.3%（Qwen3-Next）和 28.1%（GPT-5.4-nano）。

## 1. 解决什么问题？

### 背景
Agent 记忆已经有大量工作：如何抽取、压缩、更新、遗忘（A-Mem、MemoryOS、LightMem），如何反思轨迹、蒸馏可复用经验（ReasoningBank、GEPA），甚至如何进化"记忆构建技能"（MemSkill）。但所有系统在**查询时刻怎么取记忆**这一步，几乎都是预设死的：就是 dense retrieval 一把梭。

### 问题是什么
记忆问答的查询信息需求差异极大：
- "Alice 在夏威夷给 Bob 买了什么礼物？" → 只需要**定位一个具体事件**。
- "Alice 后来为什么不再计划和 Bob 去夏威夷？" → 要**串起前后事件找出因果链**。

这两种查询需要**质上不同的证据构建行为**（单点检索 vs 多步展开+关系连接）。固定检索策略必然在某类查询上吃亏。核心问题：**智能体能否把一个复杂的检索过程当作技能来进化、学习与组合，让检索行为适配异构查询的信息需求？**

## 2. 用了什么方法？

### 核心思想
把"记忆检索"从**静态策略**变成**可进化技能**：记忆通过原语库暴露（dense / BM25 / entity search + 各种扩展原语），检索行为 = 原语序列组成的可执行技能；路由器按查询选技能；更关键的是——**技能集和路由器在训练中共同进化**，用 experience trie 记账探索历史、用 double-frontier 保住"能力上限不降、部署稳定"。

### 方法架构

![[2608.12720_main_architecture.png|1034]]

> 图：ERSkill 总览。交互历史 → 结构化记忆存储（原子记录 + 索引 I + 图 G）；检索原语库（entity_search / lexical_search / dense_search / temporal_focus_expand / similarity_expand / relation_expand / llm_process）；技能 = 原语序列程序 (cκ, ρκ)；路由器按查询选技能；训练时 skill 与 router 共进化（experience trie + double frontier）。

### 关键创新

1. **检索中心 + 技能即程序** — 记忆不只存储，更是**可执行基质**：原语是状态转移 $p: (q, s, M(D)) \mapsto s'$（q=查询，s=证据状态，s'=更新后状态）。技能是原语序列 $\rho_\kappa = (p_{\kappa,1},\dots,p_{\kappa,L_\kappa})$，存成 markdown 文件，可复用、可解释、可精炼。技能 $\kappa = (c_\kappa, \rho_\kappa)$：$c_\kappa$ 是描述+信息偏好，$\rho_\kappa$ 是原语程序。

2. **查询条件路由器（query-conditioned router）** — 用共享编码器把查询 $q$ 和技能 $\kappa$ 编码（Qwen3-Embedding-0.6B），一个 Linear + 2 层 MLP 打分 $u_\theta(q,\kappa)$，softmax 成技能分布：
   $$R_\theta(\kappa \mid q, K) = \frac{\exp(u_\theta(q,\kappa))}{\sum_{\kappa' \in K} \exp(u_\theta(q,\kappa'))}$$
   关键设计：路由器从技能**文本描述/程序**打分，因此新进化的技能**无需改变输出空间**即可被路由。冻结编码器，只训路由参数。

3. **Experience Trie（经验字典树）** — 技能都是固定原语库上的序列，天然共享前缀。把每个已探索原语路径存进 trie（前缀共享只存一次），记录 train/validation rollout 与 frontier 状态，**避免重复提出等价的检索程序**，被拒的候选也留在 trie 里指导后续进化。

4. **Double-Frontier（双前沿，Pareto 风格）** — 缓解"技能在理论上好用 vs 路由器真能选中"的落差：
   - **Capability frontier** $C_t$：保留有 oracle 侧价值（按查询最优选技能时可达到的效用）的技能，追踪"已经发现的检索能力"。
   - **Deploy frontier** $B_t$：面向路由器的部署集，只放验证通过的、路由器能可靠选中的技能。
   - 更新用前沿重算子 $\Phi$：按效用排序，只有移除不降低任何查询的 oracle profile $g_K(q)=\max_{\kappa\in K} r(q,\kappa)$ 时才剪枝。
   - Deploy frontier 只在 $\Delta_{route} \ge \gamma_{route}$（路由增益）或 $\Delta_{route} \ge -\xi_{drop} \wedge |B'_t|\le|B_t|$（小性能下降换更紧凑集）时接受。
   - **Proposition 2.1**：两个前沿的 validation oracle coverage 都单调不减，能力扩张与部署稳定解耦。

5. **Router 训练：软标签交叉熵** — 用 rollout 分数诱导软目标分布：
   $$\tilde{p}(\kappa \mid q, K_q) = \frac{\exp(r(q,\kappa))}{\sum_{\kappa' \in K_q} \exp(r(q,\kappa'))}, \quad \mathcal{L}_{router} = -\sum_{(q,K_q,\cdot)\in M}\sum_{\kappa\in K_q} \tilde{p}(\kappa\mid q,K_q) \log R_\theta(\kappa\mid q,K_q)$$
   注意用**历史技能集** $K_q$（rollout 时的技能集）而非当前技能集，避免标签漂移。

## 3. 实验怎么设计的？

### 数据集
三个 agent 记忆 benchmark：**LoCoMo**（多会话对话历史）、**LongMemEval**（多会话对话+分区）、**PerLTQA**（对话之外异构来源的记忆使用）。跨数据直接迁移测试（LoCoMo 训练 → LongMemEval 零样本）。

### 基线方法
- 非进化：**A-Mem、MemoryOS、LightMem**（专注记忆构建/维护，无自进化）
- 自进化：**Dynamic Cheatsheet、ReasoningBank、GEPA、MemSkill**（反思轨迹蒸馏经验；MemSkill 进化记忆构建技能但仍是预定义 dense 检索）

### 评估指标
F1、BLEU-1 (B1)、LLM-as-a-Judge (L-J，GPT-4o-mini)。两个骨干：Qwen3-Next-80B-A3B-Instruct 和 GPT-5.4-nano。嵌入用 Qwen3-Embedding-0.6B，dense 检索用 Contriever。

### 主要结果

| 方法 | LoCoMo (F1/B1/LJ) | LongMemEval* (F1/B1/LJ) | PerLTQA | 平均 |
|------|-------------------|------------------------|---------|------|
| **Qwen3-Next-80B-A3B** | | | | |
| A-Mem | 32.96/37.20/43.63 | 15.13/11.10/48.73 | 42.37/37.94/42.65 | 30.15/28.75/45.00 |
| MemoryOS | 34.03/37.43/46.49 | 18.15/12.60/49.74 | 43.70/36.45/46.79 | 31.96/28.83/47.67 |
| LightMem | 42.63/42.89/64.96 | 16.48/11.00/55.83 | 43.14/35.30/39.54 | 34.08/29.73/53.44 |
| MemSkill | 43.25/44.01/60.19 | 11.35/6.93/49.74 | 40.97/32.93/34.78 | 31.86/27.96/48.24 |
| **ERSkill** | **49.96/50.18/70.06** | **46.79/53.31/59.39** | **51.89/44.07/54.45** | **49.55/49.19/61.30** |
| **GPT-5.4-nano** | | | | |
| LightMem | 36.43/37.63/58.28 | 15.95/10.73/50.25 | 39.91/33.26/37.88 | 30.76/27.21/48.80 |
| MemSkill | 25.39/24.80/58.59 | 18.17/13.05/46.19 | 42.23/35.57/47.82 | 28.60/24.47/50.87 |
| **ERSkill** | **38.68/33.46/72.93** | **38.89/41.01/56.35** | **45.35/38.40/54.04** | **40.97/37.62/61.11** |

*LongMemEval 为 LoCoMo 训练后直接迁移、零样本测试。

ERSkill 在三个 benchmark、两个骨干下全面最优；总体平均提升 **31.3%（Qwen3-Next）**、**28.1%（GPT-5.4-nano）**。细粒度（Figure 4）显示增益集中在**证据密集任务**（Single Hop / Multi Hop）——检索行为的调控直接提升了证据定位能力。成本端（Figure 5）：记忆构建 token 最省（只在原子间做关系抽取），推理 token 也低，**增益来自"定向证据构建"而不是喂更多检索内容**。

## 4. 消融实验与结论

### 消融设计
四个核心组件逐一移除：**w/o skill evolution**（只留初始 seed 技能：semantic-clue/entity-focus/surface-fact）；**w/o router**（用 LLM prompt 选技能替代学习到的路由器）；**w/o double frontier**（接受所有生成候选）；**w/o experience trie**（只从当前 frontier 生成，无历史路径记录）。

### 关键结论
- **去掉 skill evolution 和 router 掉得最多** → 既要有"发现有效检索技能"的能力，也要有"按查询学习技能选择"的能力。
- **double frontier 与 experience trie 也各自贡献**：前者稳定技能接受、防部署不稳定；后者减少重复探索、用累积的路径级经验指导候选生成。
- **batch size=20 最优**：一个平衡点——更大 batch 每次进化更稳但更新次数少；更小 batch 更新频繁但 rollout 统计不可靠。只跑一个 epoch。
- **evolution 稳定性**：5 次独立运行 CV 全指标 < 5.4%（F1 3.56%，B1 5.39%，LJ 2.81%）。
- **进化案例**（Figure 7）：capability/deploy 前沿 oracle 精度稳步上升；routed deploy 精度在替换技能时可能**暂时下探随后恢复**——双前沿确实把"能力扩张"和"部署稳定"解耦开，且前沿规模始终受控（能力前沿只在新增非冗余 oracle 价值时增长）。

## 5. 借鉴价值

### 对该领域的贡献
- 把**检索行为**正式纳入自进化的对象：此前自进化进化"内容/推理/记忆构建"，本文进化"访问方式"。
- **原语库 + 技能程序**的抽象让检索可复用、可解释、可精炼，且技能以 markdown 形式落地，工程友好。
- **experience trie + double frontier** 是针对"LLM 演化型检索"的可靠性设计：防重复探索、防部署翻车，还有可证明的 oracle 覆盖不减（Proposition 2.1）。

### 横向对比
与 [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] 是**互补的两半**：MemSkill 进化"记忆构建技能"（怎么写记忆），ERSkill 进化"记忆检索技能"（怎么取记忆）；MemSkill 查询时刻仍是预定义 dense 检索，ERSkill 把它变成可进化。与 [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as a Controlled Process]]（学习"何时检索/遗忘"的动态管理策略）异曲同工，但 ERSkill 的粒度更细——不是选"检索 or 不"和"检索多少条"，而是**组合出具体的检索程序**。

### 局限性
- 实验依赖 **LLM-as-a-Judge 打分**作为效用度量 $r(q,\kappa)$——评委偏差可能系统性影响前沿取舍（与 [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|Blind Curator]] 的警告有关）。
- 原语库固定（不进化原语本身），技能表达能力受原语集上限约束。
- 29 页论文、3 个 benchmark，LongMemEval/PerLTQA 规模与复杂度不如 LoCoMo 深入；迁移是单向的（LoCoMo→LongMemEval）。
- 路由器打分用冻结文本编码器 + MLP，对"技能程序"这种结构化内容只编码成文本，可能损失程序结构信息。

## 6. 与已有笔记的对比分析

### 同领域已有笔记（检索自 `20_Research/Papers/智能体记忆/`）
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — 进化记忆构建技能，预定义 dense 检索
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as a Controlled Process]] — 学习动态记忆管理策略
- [[MemChain_Learning_Interpretable_Memory_Traces_for_Memory-Augmented_LLM_Agents|MemChain]] — 可解释记忆痕迹
- [[Organize_then_Retrieve_Hierarchical_Memory_Navigation_for_Efficient_Agents|Organize then Retrieve]] — 层次化记忆导航

### 对比分析

| 对比维度 | 本文 ERSkill | MemSkill | Memory as a Controlled Process | MemChain |
|----------|-------------|----------|-------------------------------|----------|
| 进化对象 | **记忆检索技能**（怎么取） | 记忆构建技能（怎么写） | 记忆管理决策（何时/多少） | 不进化（静态记忆痕迹） |
| 查询时刻行为 | 路由选技能→执行原语程序 | 固定 dense 检索 | 学习何时检索/遗忘 | 固定检索策略 |
| 表示 | 原语序列技能 + trie | 文本技能 | 决策策略 | 记忆痕迹 |
| 自进化机制 | skill-router 共进化 + double frontier | 任务信号改进提取技能 | 记忆操作学习 | 无 |
| 关系 | ⭐本文的对应物 | 互补：构建 vs 检索 | 同精神：检索动态化，粒度不同 | 更早的静态对照 |

### 位置定位
- **本文在领域中的位置**：已有路线的**开创者**（检索侧自演化）——"写入侧"已被 AutoSkill/EvoDS/MemSkill 等覆盖，"读取侧"本文是第一个成体系的技能化方案。
- **与已有论文的演进关系**：`静态检索（A-Mem/MemChain）→ 动态管理策略（Memory as a Controlled Process）→ 可进化检索技能（ERSkill）` 是"记忆访问自适应化"的主线；`MemSkill（构建→检索固定）+ ERSkill（检索→构建固定）` 合起来正好是完整的"记忆技能化"两半。
- **后续研究方向**：ERSkill 进化检索 + MemSkill 进化构建 + [[Learning_What_to_Remember_and_What_to_Internalize_in_LLM_Self-Evolution_via_Adaptive_Memory-Parameter_Coordination|COVE]] 的挥发性分流（volatile 知识检索该用哪种技能？），三者是可以拼成一个闭环的。"原语库本身也进化"（meta-level）是明显空缺。

## 我的评价

**8.6/10** — "检索也是可以进化的"这个视角切得准，双前沿让"能力扩张"与"部署稳定"可证明地解耦，工程完成度高；但对 LLM-judge 的依赖和固定原语库让通用性存疑。与 MemSkill 正好互补，值得组合思考。

## 相关论文
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — 互补：记忆构建 vs 记忆检索
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as a Controlled Process]] — 相关：检索/遗忘决策动态化
- [[MemChain_Learning_Interpretable_Memory_Traces_for_Memory-Augmented_LLM_Agents|MemChain]] — 对照：静态记忆痕迹
- [[Learning_What_to_Remember_and_What_to_Internalize_in_LLM_Self-Evolution_via_Adaptive_Memory-Parameter_Coordination|COVE]] — 相关：记忆知识的通道分流（今日同批精读）
- [[Organize_then_Retrieve_Hierarchical_Memory_Navigation_for_Efficient_Agents|Organize then Retrieve]] — 相关：层次化记忆导航

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2608.12720)
- [PDF](https://arxiv.org/pdf/2608.12720)