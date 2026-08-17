---
date: "2026-08-17"
paper_id: "arXiv:2608.01234"
title: "COVE: Learning What to Remember and What to Internalize in LLM Self-Evolution via Adaptive Memory-Parameter Coordination"
authors: "Tianyun Ji, Zhenya Huang, Jiayu Liu, Zirui Liu, Yu Su, Hongbin Pei"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 自进化智能体
  - memory-parameter-coordination
  - harness-evolution
  - knowledge-volatility
  - anti-recitation
  - task-routing
  - 记忆-参数协调
quality_score: "8.7/10"
pdf_path: "2608.01234.pdf"
created: "2026-08-17"
updated: "2026-08-17"
status: analyzed
---

# COVE: Learning What to Remember and What to Internalize in LLM Self-Evolution via Adaptive Memory-Parameter Coordination

## 基础信息
- **论文ID**：arXiv:2608.01234
- **作者**：Tianyun Ji, Zhenya Huang, Jiayu Liu, Zirui Liu, Yu Su, Hongbin Pei
- **机构**：中国科学技术大学、香港城市大学、合肥师范大学、西安交通大学
- **发布时间**：2026-08-02
- **会议/期刊**：ACM 格式会议投稿（cs.AI）
- **代码**：https://anonymous.4open.science/r/cove-8BCC/
- **链接**：[arXiv](https://arxiv.org/abs/2608.01234) | [PDF](https://arxiv.org/pdf/2608.01234) | [本地PDF](2608.01234.pdf)

## 摘要

### 英文摘要
LLM agents increasingly operate in dynamic environments where tool interfaces, APIs, and user requirements change after deployment. Existing self-evolution methods mainly follow two paradigms: harness-based approaches, which externalize feedback into editable memories or skills for rapid adaptation, and parameter-based approaches, which internalize experience into model parameters for deeper capability improvement. However, using either mechanism alone creates a trade-off between flexibility and performance. This paper asks how an agent can coordinate both channels to achieve robust self-evolution. We present COVE, a unified agent self-evolution framework that combines harness-based and parameter-based learning through task-aware routing, stage-aware scheduling, and knowledge optimization. Through this design, COVE treats self-evolution not as indiscriminate accumulation of experience, but as a coordinated process that matches tasks and knowledge types to appropriate learning mechanisms. Experiments across multiple task categories show that COVE outperforms single-channel evolution strategies, demonstrating more robust and efficient improvement under changing environments.

### 中文翻译
大语言模型智能体越来越多地在动态环境中运行，工具接口、API、用户需求在部署后都会变化。现有自进化方法主要有两种范式：**harness 类方法**（把反馈外化为可编辑的记忆或技能，快速适应）和**参数类方法**（把经验内化进模型参数，能力提升更深）。但只用任何一种机制都有"灵活性与性能"的权衡。本文提出 COVE，一个统一的自进化框架，通过**任务感知路由、阶段感知调度、知识优化**三机制协调两种学习通道。实验表明，COVE 优于任何单一通道策略，在动态环境下更强健、更高效。

## 1. 解决什么问题？

### 背景
LLM agent 已经不只是"生成文本"，而是会规划、调工具、写代码、在环境里行动的交互系统。但外部世界一直在变：API 升级、数据库 schema 变、新库出现、用户提出没预见到的任务。要让 agent 持续保持高性能，要么不断人工重配置，要么反复重训练——都贵。

"自进化"（self-evolution）把部署当成学习的起点而不是终点：把执行反馈变成可复用的经验，让 agent 自己越用越强。

### 问题是什么
现在自进化有两条路，各有个的死穴：

- **Harness 类**（如 Evo-Memory、Reflexion、Voyager）：把经验写成外部记忆/技能，推理时检索注入。优点：快、好改。缺点：**基础模型没能力解释反馈时，记忆会误导**。论文在 Lean 定理证明上实测——记忆从 2 条加到 8 条，成功率提升不到 3%，错误类型一条都没有持续下降（连最基本的语法错误都在变多）。记忆能存"提示"，但造不出"操作能力"。
- **参数类**（如 WizardLM、Self-Challenging）：用 SFT/RL 把经验写进权重。优点：能学到记忆写不出来的深层模式。缺点：**贵、慢、脆弱**。论文在 WikiTableQuestions 上把 API 名字一改，参数化模型的成功率从 40.5% 掉到 16.5%，API 调用正确率从 96.5% 掉到 54.0%。

两条路的局限正好互补，但每条都严重。所以核心问题是：**智能体自进化时，哪些经验该"记住"（外置记忆），哪些该"内化"（写进参数），什么时候切换？**

## 2. 用了什么方法？

### 核心思想
自进化不该是把经验"一股脑地攒起来"，而是一个**按任务类型、学习阶段、知识稳定性三件事来做决策的协调过程**：任务该走哪条通道、什么时候切换通道、每条知识该留在记忆还是进参数，全部动态决定。关键词是**挥发性（volatility）**：易变的知识（API 名、表结构）留在记忆里且被显式保护；稳定的知识（可复用的推理套路）才内化进参数。

### 方法架构

![[2608.01234_4_framework_page1.png|800]]

> 图：COVE 总览。三机制：① Task-aware Routing（按任务反馈选通道：harness_only / parametric_candidate / hybrid）；② Stage-aware Scheduling（监控 plateau / 数据量 / 冷启动失败，决定何时开训练）；③ KnowledgePO（记忆与参数双向协同：memory-aware rollout 提升训练数据质量 + 反背诵奖励保护易变知识 + 训练完成后的记忆释放）。

COVE 的目标函数是把"累计任务收益"最大化，同时扣掉推理 token 成本和参数更新成本：

$$\max \sum_{i=1}^{T} R_i - \alpha \sum_{i=1}^{T} C^{tok}_i - \beta \sum_{m=1}^{M} C^{train}_m$$

### 关键创新

1. **Task-aware Router（任务感知路由）** — 不是手工打分函数，而是一个受约束的 judge 决策策略：输入任务描述 + 执行反馈（结果状态/分数/诊断消息），输出通道选择 $m_i$、特征描述 $s_i$（如 `dynamic_tool`、`logical_rigor`）、一句话理由 $r_i$。三通道：`harness_only`（易变/上下文类知识）、`parametric_candidate`（值得内化的能力）、`hybrid`（比如又需要形式推理又要工具检索）。可解释、可审计，不同骨干模型（Qwen3-8B/GPT-4o-mini/DeepSeek-v3.2）路由结果 95%+ 一致。

2. **Stage-aware Scheduler（阶段感知调度）** — 把"何时切换通道"变成可测量的触发问题。触发条件三选一（OR 连接）：
   - `Plateau`：近 $w$ 个 episode 成功率/奖励提升低于阈值 $\epsilon$（最常见路径：harness 先探索，平台期再参数内化）
   - `DataSufficient`：高质量轨迹数 $|D_q| \ge N$
   - `ColdStartFailure`：任务族前 $k$ 个任务成功率低于 $\tau_c$（反路径：Lean 这类冷启动域，先参数更新造出基本语法能力，harness 演化才有产出）

3. **KnowledgePO：知识挥发性标注（volatility labeling）** — 每条记忆创建时标 $\ell_j \in \{\text{volatile}, \text{stable}, \text{strategic}\}$。被反复修订的条目自动升级为 volatile。检索时 volatile 条目用 `<volatile>...</volatile>` 标记包裹。三类知识的去路不同：**volatile**（API 名/表结构）→ 留在记忆、训练时显式保护；**stable**（算法习语/领域推理套路）→ 可内化进参数；**strategic**（如调试计划这类高层启发式）→ 先留记忆，反复验证稳定后再内化。

4. **Anti-recitation Reward（反背诵奖励）+ Memory Release（记忆释放）** — 训练前把 volatile 条目里的名字随机改名，模型若调用了旧的/未见过的名字就罚：
   $$R = R_{task} - \lambda \cdot \mathbb{I}[\text{uses stale or unobserved volatile name}]$$
   逼模型"读当前条目再行动"而不是"记住就重复"。训练后对每条 stable 记忆做 A/B 评估，若移除后性能不掉（$Score_B(\emptyset)$ 不低于 $Score_A$），标记为已内化、从在线检索集释放（留档审计但不检索）。volatile 记忆永不释放。这样知识库保持紧凑、参数也只吸收真正耐用的知识。

## 3. 实验怎么设计的？

### 数据集
5 个任务横跨 5 类能力：**WikiTableQuestions**（TableQA，表格问答/动态工具接口）、**HotpotQA**（多跳知识问答）、**APPS**（代码生成）、**MiniF2F**（Lean 形式定理证明）、**MATH**（数学推理）。

### 基线方法
- **Base**：原始 Qwen3-8B，无自进化
- **Evo-Memory**：harness 类自进化代表
- **Self-Challenging**：参数类自进化代表（按论文协议复现）
- 两个消融变体：**Harness-only**（只用 harness 侧演化、不训练）、**Parametric-only**（全量样本当训练数据、不用记忆/技能）

### 评估指标
成功率（Succ.）+ 每实例训练 token 成本（Tok.）；消融里用 Token/Inst.（每路由实例的参数训练成本）、Rel.（相对成本）、Eff.（性能每 token）评估性价比。

### 主要结果

| 方法 | Lean4 | APPS Succ. | APPS Tok. | TableQA Succ. | TableQA Tok. | HotpotQA Succ. | HotpotQA Tok. | MATH Succ. | MATH Tok. | Hybrid Succ. |
|------|-------|-----------|-----------|--------------|--------------|--------------|--------------|-----------|-----------|-------------|
| Base | 0.0 | 23.2 | -- | 34.3 | -- | 45.1 | -- | 75.1 | -- | 15.6 |
| Evo-Memory | 0.0 | 11.5 | -- | 36.2 | -- | 64.5 | -- | 69.0 | -- | 18.2 |
| Self-Challenging | 3.0 | 26.3 | 28.3K | 27.1 | 28.3K | 57.4 | 28.3K | 72.6 | 28.3K | 14.6 |
| Harness-only | 3.0 | 31.6 | -- | 53.5 | -- | 66.2 | -- | 84.0 | -- | 20.8 |
| Parametric-only | 6.2 | 33.1 | 44.0K | 47.0 | 5.5K | 69.4 | 2.0K | 91.6 | 4.8K | 21.3 |
| **Ours (COVE)** | **7.0** | **33.4** | 5.5K (↓88%) | **50.0** | 1.5K (↓73%) | **69.6** | 312 (↓84%) | **91.7** | 503 (↓90%) | **24.1** |

COVE 在 Lean4、APPS、HotpotQA、MATH 上最优，TableQA 上并列竞争，但训练 token 比全量参数化学习省 73%–90%。**Hybrid 子集上 24.1% 明显拉开**——路由器判为"两通道都需要"的样本上，协同训练的价值最大，说明增益不是靠任务级平均得来的。

**路由消融**（APPS/MATH/TableQA/HotpotQA）：

| 方法 | Succ. | Token/Inst. | Rel. | Eff. ↑ |
|------|-------|------------|------|--------|
| Always-Both | 69.0 | 14.1K | 1.00× | 4.89 |
| Random-Route | 62.7 | 7.1K | 0.50× | 8.82 |
| **Ours** | **65.0** | 2.3K | **0.16×** | **28.83** |

![[2608.01234_exp2_routing_pareto_page1.png|700]]

> 图：路由的 cost-performance Pareto。COVE 用 16% 的参数训练成本保住 Always-Both 94% 的性能，效率（性能/token）28.83 远超两者。

## 4. 消融实验与结论

### 消融设计
1. **路由消融**：对比 Always-Both（双通道全用）、Random-Route（随机路由）、COVE 路由。验证"省算力"来自"在该省的地方省"。
2. **API 改名压力测试**：同一批训练轨迹，训练两种模型——标准的直接微调 vs 反背诵（标记 volatile API 知识 + anti-recitation reward）。测试集分 same（不改名）和 rename（API 名混淆但语义不变）两 split。
3. **反背诵失败模式分解**：错误类型归因 + 注意力分布对比（同一输入下两种模型对 `<volatile>` 标记、指令区、默认 API 区的注意力差）。

### 关键结论
- **Lean 的层内洞察**：harness 记忆检索量 2→8 条，成功率提升 <3%（Figure 2）；错误类型 50→250 episode 无一致下降，语法错误反而更频（Figure 3）。→ **记忆造不出执行能力**。
- **TableQA 的参数脆弱性**：参数内化高频接口知识 = 定时炸弹。改名后成功率掉 59.3%、API 正确率掉 42.5 个百分点（Table 1）。→ **高频 ≠ 耐用**，接口形式必须留在外部。
- **反背诵有效**：same split 上两模型几乎一样（不失 ID 性能）；rename split 上标准的掉很大，反背诵稳定。失败模式分解显示标准的模型主要错在"wrong API"（推理还没开始就错了），反背诵的错在"correct API but wrong answer"（只护住了接口选择这步）。注意力分析：反背诵模型把注意力显著转移到 `<volatile>` 标记和指令区，而不是默认 API 区。→ **模型学会了"读当前条目再行动"，而不是背着旧接口**。
- **路由的出乎意料行为**：MATH 大量被路由到 harness 通道——因为模型推理时已经表现不错，喂进参数通道纯粹浪费算力；TableQA 参数比例最高（表格操作模式可复用），但仍有大量例子留 harness（列名/schema 是实例相关的）。

## 5. 借鉴价值

### 对该领域的贡献
- 把"harness vs 参数"从**二选一的对立**重新定义为**按知识挥发性分流的协调问题**，并给出三个可操作的决策机制（路由/调度/知识分类）。
- **挥发性（volatility）** 作为"该记住还是该内化"的统一判据，比 frequency 更安全的信号（论文专门反驳了"高频就该内化"）。
- **反背诵奖励**是把"外部知识"和"参数知识"隔离的实用工具，直接解决参数化学习把旧接口背进权重的坏习惯。这个设计对任何"环境接口会变"的真实部署都有价值。

### 横向对比
与 [[Parametric_Skills]]（用参数化的隐技能代替显式文本技能）相比，COVE 是**兼容而非取代**：它把"哪些技能值得参数化"显式化，用挥发性标注而不是笼统"参数化更好"。与 [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|Distill Skills into Weights]]（把抽象技能作为特权信号蒸馏进权重、完全抛弃 prompt 技能）形成鲜明对照——COVE 认为 volatile 知识**永远**该留在 harness，两家对"何时该蒸馏"的回答恰恰相反。与 [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|Learning What to Remember (TTT)]]（上下文压缩时该丢什么）同题不同面：那篇在问"上下文丢弃"的粒度，COVE 在问"经验存放"的通道。

### 局限性
- 路由和挥发性标注依赖**受约束 judge 的文本判断**，虽然跨骨干一致性 95%+，但 judge 本身的偏差没有系统刻画（和 [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|Blind Curator]] 提出的评委偏差问题可能有交互）。
- 5 个任务、Qwen3-8B 单一规模，没有跨规模/跨模型族的鲁棒性验证。
- 反背诵的名称随机化依赖"volatile 名字可列举"，对一些名字散落在自由文本里的知识（非 API 调用）如何标注不清晰。

## 6. 与已有笔记的对比分析

### 同领域已有笔记（检索自 `20_Research/Papers/智能体记忆/`）
- [[Parametric_Skills]]（2606.30015）— 参数化技能：把技能压缩进权重、替代显式文本技能
- [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|Distill Skills into Weights, Not Prompts]]（2608.09826）— 抽象技能作为特权信号做 on-policy 自蒸馏，技能全部进权重
- [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|Learning What to Remember: Test-Time Training via Context Distillation]]（2608.01672）— 测试时上下文压缩，"该记住什么"
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as a Controlled Process]]（2607.13591）— 记忆操作策略从静态转向学习到的动态策略

### 对比分析

| 对比维度 | 本文 COVE | Parametric Skills | Distill into Weights | Memory as a Controlled Process |
|----------|-----------|-------------------|----------------------|-------------------------------|
| 核心问题 | 经验该走 harness 还是参数通道？何时切换？ | 技能能否直接参数化替代文本？ | 技能能否全蒸馏进权重？ | 记忆的读写/遗忘操作策略是否该学出来？ |
| 方法范式 | **双通道协调**：路由+调度+挥发性标注+反背诵 | 单通道：权重内隐技能，告别显式技能 | 单通道：技能作为特权信号蒸馏，无运行时检索 | 单通道：学习记忆管理策略（何时检索/遗忘） |
| 知识分类 | 三分类：volatile / stable / strategic | 无显式分类 | 无显式分类 | 无显式分类 |
| 对 volatile 知识 | 显式保护：留记忆 + 反背诵奖励 | 未讨论（API 易变场景是盲区） | 未讨论 | 未讨论 |
| 实验设计 | 5 任务 + API 改名压力测试 + 路由消融 + 反背诵消融 | 技能泛化评估 | 数学推理 + 蒸馏 | 记忆管理策略对比 |
| 结论一致性 | -- | 分歧：参数化 vs 协调 | 分歧：全蒸馏 vs 保留 volatile | 一致：静态策略不好，但 COVE 加"通道"维度 |

### 位置定位
- **本文在领域中的位置**：已有路线的**统一者/协调者**——不是又一个单通道方法，而是把 harness 记忆与参数学习两派路线放进同一个框架并显式分工。
- **与已有论文的演进关系**：`Memory as a Controlled Process（记忆操作动态化）→ COVE（记忆/参数通道协调化）`是"记忆管理从静态走向自适应"序列的下一步。而 Parametric Skills / Distill into Weights 代表"全参数化"极端的先行者，COVE 用挥发性概念把它们的适用边界画出来：**稳定的才该参数化，易变的必须留在外部**。
- **后续研究方向**：反背诵依赖规则化标注，能否与 [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] 式的结构压缩/[[Experience_Compression_Spectrum_Unifying_Memory_Skills_and_Rules|压缩谱系]]结合做自动挥发性识别？COVE 与 [[Memento-Skills_Let_Agents_Design_Agents|Memento-Skills]]（"技能设计技能"）结合，可以让 router/judge 本身也自进化（meta-level 协调）。

## 我的评价

**8.7/10** — 用"知识挥发性"这个干净判据把 harness 记忆与参数学习从对立统一成协调框架，反背诵奖励是真正能落地的机制；但 judge 依赖和单一模型规模让结论的普适性还要打个折扣。这是"memory vs 参数化"之争里目前最值得一读的调和方案。

## 相关论文
- [[Parametric_Skills]] — 对照：参数化技能的先行者，COVE 圈定其适用边界
- [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|Distill Skills into Weights]] — 对照：全蒸馏路线 vs COVE 的"volatile 留外部"
- [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|Learning What to Remember (TTT)]] — 相关：同主题"该记住什么"，上下文压缩视角
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as a Controlled Process]] — 相关：记忆操作策略动态化
- [[Do_Self-Evolving_Agents_Forget_Capability_Degradation_and_Preservation_in_Lifelong_LLM_Agent_Adaptation|Do Self-Evolving Agents Forget]] — 相关：参数内化与遗忘/能力退化的关系

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2608.01234)
- [PDF](https://arxiv.org/pdf/2608.01234)
- [代码（anonymous）](https://anonymous.4open.science/r/cove-8BCC/)