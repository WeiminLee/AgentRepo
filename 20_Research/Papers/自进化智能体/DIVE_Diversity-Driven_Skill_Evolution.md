---
date: "2026-08-17"
paper_id: "arXiv:2608.12486"
title: "DIVE: Unlocking Self-Improvement in Frozen Language Models Through Diversity-Driven Skill Evolution"
authors: "Siheng Xiong, Ali Payani, Oguzhan Gungordu, Faramarz Fekri"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill-evolution
  - frozen-llm
  - diversity-driven
  - skill-population
  - upper-confidence-bound
  - skill-transfer
  - 技能进化
  - 免参数自改进
quality_score: "8.8/10"
pdf_path: "2608.12486.pdf"
created: "2026-08-17"
updated: "2026-08-17"
status: analyzed
---

# DIVE: Unlocking Self-Improvement in Frozen Language Models Through Diversity-Driven Skill Evolution

## 基础信息
- **论文ID**：arXiv:2608.12486
- **作者**：Siheng Xiong, Ali Payani, Oguzhan Gungordu, Faramarz Fekri
- **机构**：Georgia Institute of Technology（佐治亚理工）、Cisco Research
- **发布时间**：2026-08-12
- **会议/期刊**：arXiv preprint（cs.CL）
- **链接**：[arXiv](https://arxiv.org/abs/2608.12486) | [PDF](https://arxiv.org/pdf/2608.12486) | [本地PDF](2608.12486.pdf)

## 摘要

### 英文摘要
Large language models cannot retain post-deployment experience without parameter updates. We introduce DIVE, a diversity-driven framework that enables frozen LLMs to improve by evolving persistent natural-language skills from task experience and verifier feedback. These skills encode reusable reasoning procedures, verification strategies, common failure modes, and output constraints and are both executed and revised by the same underlying model without access to a teacher model. Since natural-language skill evolution is a stochastic, non-convex search process, optimizing a single skill trajectory can overfit to sampled experience or converge to a suboptimal solution. DIVE mitigates this optimization variance by independently evolving multiple skill populations from bootstrapped experience, adaptively refining them through diverse transformations, and jointly selecting a complementary set of skills. Across six mathematical and logical reasoning tasks and multiple model families, DIVE consistently outperforms existing reasoning methods, prompt-optimization approaches, skill-development frameworks, and memory-based baselines.

### 中文翻译
LLM 不做参数更新就无法保留部署后的经验。DIVE 是一个**多样性驱动框架**：让冻结的 LLM 从任务经验和 verifier 反馈中**进化出持久的自然语言技能**来实现自改进。技能编码可复用的推理过程、验证策略、常见失败模式和输出约束，由同一个冻结模型自己执行、自己修订（无教师模型）。因为自然语言技能进化是个随机非凸搜索，单条技能轨迹容易过拟合抽样经验或收敛到次优解。DIVE 用**多技能群体**（从 bootstrap 经验独立进化）+ **多样化变换算子**（自适应精炼）+ **联合选择互补技能集**来缓解这种优化方差。在 6 个数学/逻辑推理任务、多模型族上，一致超越推理方法、prompt 优化、技能开发框架和记忆基线；更少的 rollout 换来比 SFT/GRPO/GEPA 更大的增益；技能还能跨模型规模与家族迁移（GPT-5-nano 带技能可媲美 GPT-5）。

## 1. 解决什么问题？

### 背景
LLM 部署后行为基本静止：模型反复遇到某类例题、收到反馈、发现好策略，但这段经验既不改变参数、也不会自动留存到下次查询。微调能内化经验，但要权重访问权、大规模算力、精心设计的训练流水线——这些对 API-only 模型或有限适应预算的场景越来越不可行。

### 问题是什么
核心问题：**冻结的 LLM 能否把经验变成持久的自然语言技能，实现自我改进？** 设定很严格：同一个冻结模型要同时充当求解者、verifier 反馈的解释者和自己知识的修订者，全程不用更强的教师模型。这带来三个挑战：
1. **自生成修订有噪声**：局部有利的编辑可能删掉有用指导、过拟合一小撮失败、放大错误反思——贪心的单候选精炼很脆。
2. **经验很快超出上下文预算**：演示、轨迹、反馈必须被蒸馏成紧凑可复用的抽象，而不是无限追加。
3. **技能进化是路径依赖的**：不同初始技能、抽样经验和修订轨迹会导向差别很大的解；只维护单条演化轨迹会过早丢掉有希望的替代方案或收敛到次优解。

## 2. 用了什么方法？

### 核心思想
DIVE 的灵魂是**在技能演化的全程保持多样性，推理时再利用这种互补性**。不精炼单条 incumbent 技能，而是从 bootstrap 经验独立进化 K 个技能群体；群体内用一组异质演化算子（反思修复、探索性修订、压缩、多父重组）提候选；用 **UCB（上置信界）** 策略按观察效用动态分配预算给各算子（还能从演化历史生成新算子）；最后所有候选在共享验证集上**联合选择**出紧凑互补的技能集。推理时各技能独立生成候选解，由冻结模型排名选最终答案。

### 方法架构

![[2608.12486_Framework_page1.png|800]]

> 图：DIVE 总览。开发数据切分为演化集 $D_{evo}$、验证集 $D_{val}$、测试集 $D_{test}$。从 bootstrap 子集并行构建 K 个独立技能群体，每个群体用 UCB 分配预算的异质算子进化（Reflective Repair / Exploratory Revision / Compression / Multi-Parent Recombination，且可自适应生成新算子），全部候选在共享验证集上联合选择形成最终互补技能集 M 个，推理时技能独立生成候选、冻结模型排名选最优。

### 关键创新

1. **多技能群体（multi-population）对抗非凸搜索** — 技能演化是随机非凸搜索：不同初始化/样例/修订轨迹 → 不同解。DIVE 对每个群体 $\mathcal{S}^{(k)}_B = \text{DevelopSkill}(D^{(k)}_{exp}, D^{(k)}_{ref})$ 独立 bootstrap 经验子集和反思子集，诱导不同推理程序和验证策略的出现，保住多样轨迹。

2. **异质演化算子 + UCB 自适应预算分配** — 单一修订策略会限制搜索空间。算子库支持互补的技能演化形态：Reflective Repair（按失败改进策略）、Exploratory Revision（探索新方向）、Compression（压缩抽象）、Multi-Parent Recombination（综合多技能知识）。UCB 选择：
   $$a_t = \arg\max_{a \in \mathcal{A}} \left[ \hat{\mu}_a(t) + \beta\sqrt{\frac{\log t}{N_a(t)}} \right]$$
   其中 $\hat{\mu}_a(t)$ 是算子的经验均值 parent-relative reward $R_\tau = U(s'_\tau) - \max_{s\in P_\tau} U(s)$（提议技能相对最优父技能的改进）。第一项利用、第二项探索；还能在 $t_{new}$ 步从演化历史 $\mathcal{H}_t$ 生成 $N_{new}$ 个针对失败模式的新算子，让算子组合自身也适应演化动态。

3. **联合互补技能选择（joint complementary skill selection）** — 验证集上评估所有候选，用"候选集合 + 排名管线的验证效用"为目标做贪心选择：每个技能独立生成候选、冻结模型联合评估（推理、答案一致性、约束遵循）选最高分：
   $$\hat{o}_S(x) = \text{SelectTop}_{f_\theta}(x, \{f_\theta(x;s)\}_{s\in S}), \quad \max_S \hat{V}_{D_{val}}(S) \text{ s.t. } |S|\le M, |S\cap \mathcal{S}^{(k)}_B|\le 1$$
   每个群体最多取一个技能进最终集（保证互补、防群体内同质冗余）。

4. **严格的数据隔离 + 跨模型迁移** — 优化器只能看 evolution split；validation 只用于选技能集、绝不进生成/修订 prompt；test 严格留出。技能是纯文本，天然跨模型规模/家族迁移（Table 3：Qwen3.5-9B 的技能迁移到 Qwen3.5-27B 和 DeepSeek-v4-flash 都有大增益）。

## 3. 实验怎么设计的？

### 数据集
6 个数学/逻辑推理任务：**HMMT**（竞赛数学）、**Equational Theories**（等式理论）、**Sudoku**、**Cryptarithm**、**Calcudoku**、**Futoshiki**（后四个逻辑推理取 hard 子集）。每个数据集切 evolution / validation / test。

### 基线方法
- 标准推理：ICL（few-shot）、**Self-Consistency (SC)**、**Tree-of-Thought (ToT)**
- 经验/记忆：**Experience RAG**、**ExpeL**
- 技能学习：**Direct Skill Generation**、**SkillOpt**
- Prompt 优化：**MIPROv2**、**GEPA**
- 参数化：**SFT、GRPO**（Qwen3-8B 上对比 rollout 效率）
模型：GPT-5-nano、DeepSeek-v4-flash、Qwen3.5-9B/27B。

### 评估指标
各任务准确率 + 平均；优化效率用"达到的准确率 vs 使用的 rollout 数"；成本用每例推理 token/费用。

### 主要结果

| 方法 | HMMT | Eq.Theories | Sudoku | Crypt. | Calc. | Futo. | Avg. |
|------|------|-------------|--------|--------|-------|-------|------|
| **GPT-5-nano** | | | | | | | |
| Zero-shot | 64.3 | 56.5 | 71.7 | 20.1 | 30.4 | 70.8 | 52.3 |
| SC | 80.1 | 59.1 | 86.5 | 48.9 | 49.1 | 82.7 | 67.7 |
| ToT | 74.3 | 62.3 | 92.8 | 55.1 | 68.4 | 93.1 | 74.3 |
| GEPA | 61.3 | 56.0 | 78.6 | 25.6 | 31.8 | 77.2 | 55.1 |
| **DIVE (M=10)** | **82.9** | **64.5** | **96.0** | **61.5** | **84.8** | **99.2** | **81.5** |
| **DeepSeek-v4-flash** | | | | | | | |
| Zero-shot | 75.8 | 43.7 | 77.0 | 70.8 | 84.6 | 91.2 | 73.9 |
| SC | 90.1 | 65.0 | 93.1 | 90.0 | 90.3 | 92.5 | 86.8 |
| **DIVE (M=10)** | **93.3** | **91.5** | **99.1** | **99.0** | **97.9** | **97.8** | **96.4** |

- **小模型带技能 vs 大模型**：GPT-5-nano + DIVE（avg 81.5）超过 GPT-5 + ICL（avg 79.8），推理成本还低 **42.5%**（$0.088 vs $0.153）。
- **rollout 效率**（Figure 1，Qwen3-8B）：DIVE 快速爬升，SFT/GEPA 提前平台化且绩效低，GRPO 更慢且要更多 rollout。
- **跨模型迁移**（Table 3）：Qwen3.5-9B 的技能让 DeepSeek-v4-flash 平均 73.9→90.5（免再进化）；目标模型再特异性进化还能到 96.4（"迁移 + 定向精炼"两级）。

## 4. 消融实验与结论

### 消融设计
1. **技能集大小**（Figure 3）：M=1→10，性能上升但收益递减 → 互补技能假设有效。
2. **演化策略**（Figure 4）：Single（最优单算子）vs M-Unif（多算子均匀分配）vs M-UCB（UCB 分配）vs Full（+自适应算子生成）——逐级增益。
3. **技能集构建策略**（Table 4）：Zero-shot（27.2）/ Best Single Skill（37.2）/ Random M Skills（49.3）/ Top-M Individual（54.1）/ **Joint M-Skill Selection（56.6）** → 联合选择最优，个体最优 ≠ 集合最优。

### 关键结论
- **多算子 > 单算子**：heterogeneous operators 直接贡献性能；**UCB > uniform**：把预算集中在实证有效的变换上比均匀分配强；**自适应算子生成再进一步**：算子组合跟着演化历史走。
- **联合选择 > 个体选 Top-M**：验证集上"候选集 + 排名管线"的联合效用胜过按个体性能挑——技能之间是互补关系不是竞争关系（呼应 COVE 的"互补技能集"思想）。
- **M=10 时效果最强**，logical reasoning 上提升最猛（Crypt. 20.1→61.5，Calc. 30.4→84.8，Futo. 70.8→99.2）——hard 逻辑任务对这种可组合候选排名最受益。

## 5. 借鉴价值

### 对该领域的贡献
- 把"冻结模型自改进"形式化为**自然语言技能进化**：推理、验证策略、失败模式、输出约束都编码进技能，同一模型自己执行自己修订，无教师、免参数。
- 正面回答了"多轨迹"问题：**多样性不是副作用而是手段**——多群体 + 多算子 + 联合选择，把非凸搜索的方差变成推理时的互补性。
- 技能跨模型迁移（同族 + 跨族）直接服务"小模型经济学"：技能即压缩后的知识资产，可复用到任何冻结模型。

### 横向对比
与 [[Parametric_Skills]]（把技能**内化进权重**）相反：DIVE 是**纯外部**技能，连模型都不动，两者是"技能到哪里去"的两极，DIVE 更契合 API-only 场景。与 [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]（评测 episodic→procedural 的进化）互补：DIVE 提供了其中"进化方法"的一个强实例。与 [[SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent|SkillProx]]（proximal textual gradient descent 单轨迹优化）对照：DIVE 用群体多样性替代"步长可控的贪心修订"，直接回应了单轨迹过拟合。与 [[Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-Alpha]]（渐进式技能生成）不同：DIVE 不渐进，而是并行多轨迹 + 联合选择。

### 局限性
- 推理成本高：M=10 时每例 10.9 次调用、216K 输出 token——**进化与推理都靠"更多采样"换质量**，成本结构不如参数化深层能力（与 [[Learning_What_to_Remember_and_What_to_Internalize_in_LLM_Self-Evolution_via_Adaptive_Memory-Parameter_Coordination|COVE]] 的"该内化就内化"恰恰相反，两者是光谱两端）。
- 任务限定在数学/逻辑推理，verifier 是即时的二值/结构化信号；开放域任务（没有干净 verifier）不适用。
- verifier 只给二值信号不给 NL 批评——设定更严格但也放弃了丰富反馈。
- 技能集大小 M、群体 K、算子生成时机 $t_{new}$ 都是超参，跨任务敏感性研究有限。

## 6. 与已有笔记的对比分析

### 同领域已有笔记（检索自 `20_Research/Papers/自进化智能体/` 与相关）
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — episodic→procedural 技能进化基准
- [[SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent|SkillProx]] — proximal textual gradient descent 技能优化
- [[Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-Alpha]] — 渐进式技能生成
- [[Self-Supervised_Skill_Optimization|Self-Supervised Skill Optimization]] — 自监督技能优化

### 对比分析

| 对比维度 | 本文 DIVE | SkillProx | Skill-Alpha | SkillEvolBench |
|----------|-----------|-----------|-------------|----------------|
| 进化轨迹 | **多群体并行** + 联合选择 | 单轨迹贪心（proximal） | 渐进式链 | 评测框架（不进化） |
| 方差处理 | 多样性缓解（UCB 分配） | 步长控制 | 渐进积累 | -- |
| 算子 | 异质算子库 + 自适应生成 | 文本梯度 | 技能细化步骤 | -- |
| 跨模型迁移 | ✅ 显式验证 | 未强调 | 未强调 | 关注通用性 |
| 关系 | ⭐多样性路线代表 | 单轨迹对照 | 渐进策略对照 | 评测场 |

### 位置定位
- **本文在领域中的位置**：已有路线的**改进者/整合者**——把"技能进化"从单轨迹贪心（SkillProx）升级为多群体多算子联合选择，是"免参数技能自改进"这条线上目前综合最强的一档。
- **与已有论文的演进关系**：`SkillProx（单轨迹文本梯度）→ Skill-Alpha（渐进链）→ DIVE（并行群体 + 联合选择）`是技能进化的"从单点到多点再到多线 + 聚合"演进；与 SkillEvolBench 形成"方法-评测"配套。
- **后续研究方向**：DIVE（纯外部技能进化的极致）与 COVE（外部/参数协调）是光谱两端——"挥发性知识该内化还是保留在技能里"在 DIVE 语境就是"技能集该全保留吗"，可以与 [[Experience_Compression_Spectrum_Unifying_Memory_Skills_and_Rules|压缩谱系]] 结合：DIVE 技能集如何被压缩（==> [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] 正是干这个的）。

## 我的评价

**8.8/10** — "多样性对抗非凸搜索"这个洞察准确击中文本技能优化的要害，方法和实验都干净，跨模型迁移直接解锁小模型经济学；代价是推理成本高企、任务局限在可验证推理域。与 COVE 合读正好看完整条"经验该存哪"的光谱。

## 相关论文
- [[SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent|SkillProx]] — 对照：单轨迹文本梯度优化
- [[Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-Alpha]] — 对照：渐进式技能生成
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 相关：技能进化评测基准
- [[Learning_What_to_Remember_and_What_to_Internalize_in_LLM_Self-Evolution_via_Adaptive_Memory-Parameter_Coordination|COVE]] — 对照：外部/参数协调（光谱另一端，今日同批精读）
- [[Parametric_Skills]] — 对照：技能参数化（内化路线）

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2608.12486)
- [PDF](https://arxiv.org/pdf/2608.12486)