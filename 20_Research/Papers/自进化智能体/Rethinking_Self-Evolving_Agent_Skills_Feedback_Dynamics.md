---
date: "2026-08-08"
paper_id: "arXiv:2608.02636"
title: "Rethinking Self-Evolving Agent Skills: Feedback Dynamics over Multiple Rounds"
authors: "Yuxuan Liu, Zhaochen Su, Yuhao Zhang, Jiahe Guo, Zhongwei Xie, Huihao Jing, Lingyun Xie, Qing Zong, Yauwai Yim, Zhixiong Zhang, Haoran Li, Yangqiu Song"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Skill-Self-Evolution
  - Feedback-Dynamics
  - Controlled-Evaluation
  - Skill-Revision
  - Success-only
  - Fail-only
  - Validation-Filtered-Search
  - Test-Time-Scaling
quality_score: "8.2/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# Rethinking Self-Evolving Agent Skills: Feedback Dynamics over Multiple Rounds

## 基础信息
- **论文ID**：arXiv:2608.02636
- **作者**：Yuxuan Liu, Zhaochen Su, Yuhao Zhang, Jiahe Guo, Zhongwei Xie, Huihao Jing, Lingyun Xie, Qing Zong, Yauwai Yim, Zhixiong Zhang, Haoran Li, Yangqiu Song
- **机构**：香港科技大学（HKUST）、哈尔滨工业大学、上海交通大学
- **发布时间**：2026-07-31
- **会议/期刊**：AAAI 2027 投稿
- **链接**：[arXiv](https://arxiv.org/abs/2608.02636) | [PDF](https://arxiv.org/pdf/2608.02636) | [Code](https://github.com/HKUST-KnowComp/rethinkskill)

## 摘要

### 英文摘要
Self-evolving skill systems promise to improve agents by turning execution feedback into persistent skill updates without changing the underlying model. Yet it remains unclear when further evolution helps, how successful and failed trajectories shape revision, and whether extra test-time computation can recover the same gains. We present a controlled evaluation framework across five benchmarks and three models. Our primary study contains 42 feedback runs across 14 model–benchmark settings. Within each setting, we hold the executor and optimizer configuration, revision procedure, validation rule, and round budget fixed, while varying only the feedback shown to the optimizer. Evolution is sparse: only 55 of 388 candidates establish byte-distinct validation bests. Validation-based selection chooses an evolved skill in 11 of 14 settings, nine of which improve released-test performance. All 11 selections come from feedback conditions that include failed trajectories. A broader SearchQA analysis covering eight models shows similarly sparse, feedback-dependent dynamics. Overall, persistent skill self-evolution is better understood as sparse, validation-filtered search with model- and benchmark-dependent returns, rather than steady improvement from additional rounds.

### 中文翻译
自进化技能系统承诺：把执行反馈变成持久技能更新，而不改动底层模型，就能提升智能体。但以下问题一直不清楚：什么时候进一步进化有用？成功/失败轨迹如何塑造修订？额外的测试时计算能否复现同样的收益？本文提出一个跨 5 个基准、3 个模型的控制评估框架。主研究包含 14 个模型–基准设定下的 42 次反馈运行。在每个设定内，执行器与优化器配置、修订流程、验证规则、轮次预算全部固定，只改变给优化器看的反馈。结论：进化是**稀疏的**——388 个候选中只有 55 个建立了逐字节不同的验证最优。验证式选择在 14 个设定中有 11 个选出进化技能，其中 9 个提升了发布测试性能。**全部 11 个被选技能都来自包含失败轨迹的反馈条件**。综上所述，持久技能自进化更适合被理解为**稀疏的、验证过滤的搜索**，收益依赖模型与基准，而非「多跑几轮就稳定变好」。

## 1. 解决什么问题？

### 背景
自进化技能系统在模型之外编码可复用行为，通过执行轨迹和评估反馈来生成、修复、保留技能的新版本。它不需要更新模型参数，一个修订后的技能能跨未来执行持续生效。这是自进化智能体（agent skill self-evolution）的核心卖点。

但现有系统有个方法论盲区：**每个系统都只用自己的一套「反馈选择」被整体评估**。成功门控的方法（SkillsVote）只保留成功轨迹；诊断导向的方法（SkillRevise、SkillForge）基于失败修订；混合轨迹的方法（SkillOpt、Trace2Skill）两样都用。这些选择反映了不同直觉，但**没有任何研究把反馈构成隔离出来**——即在同一套修订与选择流程下，单独比较「只给成功」「只给失败」「混合」对结果的影响。

### 问题是什么
三个悬而未决的问题：
1. **什么时候进一步进化有用？** 前后分数对比掩盖了「接受的修订、被拒的候选、回滚、停止决策」，看不出多跑几轮是推进了还是停滞了。
2. **成功/失败轨迹如何分别塑造修订？** 跨系统比较无法回答：在相同流程、不同模型下，成功轨迹、失败轨迹、还是两者都对进化有影响。
3. **额外测试时计算能否替代持久技能？** 不改变持久技能，只增加单次实例推理，能否得到同样收益？

此外，运行间方差和验证器选择会进一步混淆比较，因为分数变化不一定反映持久的技能变化。

## 2. 用了什么方法？

### 核心思想
构建一个**受控评估框架**：在 42 次反馈运行、14 个模型–基准设定中，固定执行器/优化器配置、修订流程、验证规则、轮次预算，**只改变给优化器的反馈视角**（Normal=成功+失败、Fail-only=只失败、Success-only=只成功）。然后逐轮追踪完整搜索轨迹（候选、接受/回滚、最优更新、技能身份），用验证选出的技能在发布测试、鲁棒性、迁移上做受控评估，并对比测试时扩展。

### 方法架构
![[figure1_framework_page1.png|800]]

> 图1：反馈条件化技能进化与受控评估。每轮执行当前技能 → 构造反馈视角 → 提议候选 → 验证门决定下一轮技能，仅在严格提升后更新最佳检查点 → 冻结最佳检查点做受控评估。

### 关键创新
1. **受控反馈对比**：首次在固定进化流程下，单独隔离「成功轨迹 / 失败轨迹 / 混合」三种反馈，跨模型、跨基准系统比较其作用。
2. **完整搜索轨迹追踪**：记录所有候选、接受/回滚决策、最优更新、技能身份，暴露每个视角的完整搜索轨迹，而非只看前后分数。
3. **三路径拆分**：把持久技能收益与单实例推理（测试时扩展）、验证特定改进分开评估，用 SESA-Off/On 式控制区分「策略内化」与「推理时检索」。
4. **稀疏性揭示**：用 388 个候选、55 个验证最优的大样本，实证「技能自进化是验证过滤的稀疏搜索」这一反直觉结论。

### 数学公式（Markdown LaTeX）

**修订提议**（$O$ 是修订算子，条件于当前技能与条件特定证据）：
$$\widehat{s}_{r+1}^{(c)}=O(s_r^{(c)},\tau_r^{(c)},f_r^{(c)})$$

**接受/回滚**（验证不降则接受，否则保留）：
$$s_{r+1}^{(c)}\leftarrow\widehat{s}_{r+1}^{(c)} \quad \text{(否则保留 } s_r^{(c)}\text{)}$$

**受控评估**（执行 + 验证）：
$$o=A(x,s,z), \qquad y=V(x,o)$$

## 3. 实验怎么设计的？

### 数据集
- **5 个基准**：SearchQA（检索QA）、OfficeQA（企业QA）、SpreadsheetBench（表格操作）、LiveMath（数学推理）、DocVQA（多模态文档QA）
- **主研究**：GPT-5.5、Gemini 3.1 Pro、DeepSeek V4-Pro × 5 基准 = 14 个模型–基准设定（DeepSeek–DocVQA 因端点不接受原生页面图片而排除）= 42 次匹配反馈运行（每个设定 Normal/Fail-only/Success-only 三种）
- **扩展 SearchQA 分析**：8 个模型（另含 Claude Opus、Kimi、GLM、Grok、Qwen3.5-Plus）
- **测试时扩展基**：GPT-5.5 的 5 个基准，对比 Parallel Sampling 与 Sequential Refinement

### 基线方法
- **三种反馈视角**：Normal（成功+失败）、Fail-only（只失败）、Success-only（只成功），从同一父技能出发，其余全固定。
- 对比的自进化系统（按反馈分类）：Success-only（SkillsVote）、Failure-driven（SkillRevise、SkillForge、EvoSkill、MemSkill、SkillAdaptor）、Normal（SkillOpt、Trace2Skill、GeoSkill、SkillGen、OptSkills）。
- **测试时扩展控制**：Parallel Sampling（oracle）、Sequential Refinement。

### 评估指标
- **Validation**（驱动选择）、**Test**（发布测试）、**R**（同任务鲁棒性，R1/R2/R3 三档）、**T**（迁移，T1/T2/T3 三档）
- pass/失败由各基准自己的验证器判定

### 主要结果

**反馈视角对比（主研究）**：

| 视角 | 被选数/14 | Val.↑ | Test↑ | Robust.↑ | Transfer↑ |
|------|---------|-------|-------|---------|-----------|
| Normal | 9 | 10 | 9 | 8 | 9 |
| Fail-only | 2 | 11 | 9 | 9 | 9 |
| Success-only | 0 | 6 | 5 | 5 | 6 |

**关键发现**：
- **所有被选进化技能都来自含失败轨迹的反馈**：14 个设定中验证选出 11 个进化技能，Normal 占 9 个、Fail-only 占 2 个，**Success-only 从未被选**（主研究）。扩展 SearchQA 中 8 个模型有 6 个设定 validation 与 test 排名不同。
- **进化稀疏**：388 个候选中仅 55 个建立逐字节不同的验证最优；38 个在 1-4 轮，17 个在 6-9 轮。修改很常见（Evidence：SearchQA 8 模型 210 候选 191 个改变技能），但验证确认的改进稀疏（29 个）。
- **多轮收益递减**：1-4 轮产生 38/55 个新最优，但 6-9 轮仍贡献 6/11 个被选技能——晚轮不来自稳定改进，而是搜索后更晚的发现。
- **SpreadsheetBench 收益最大最稳定**：GPT-5.5 +35.6、Gemini +37.7、DeepSeek +28.8；LiveMath 模型依赖（Gemini/DeepSeek +22.6/+10.4，GPT-5.5 反而 -6.6）。
- **测试时扩展不均匀**：或acles Parallel Sampling 在 SearchQA 接近（差 0.43 分），但 SpreadsheetBench 差 30.96 分；Sequential Refinement 两者都赶不上——**持久技能收益不能被简单推理扩展替代**。

## 4. 消融实验与结论

### 消融设计
本文的「消融」本质是**反馈组成对比**（Normal/Fail-only/Success-only 固定流程）+ **测试时扩展对照**（Parallel/Sequential）+ **双路径（Off/On）拆分**。这是对「反馈如何影响进化」的受控变体实验。

### 关键结论
- **失败轨迹是必需的**：全部被选技能来自含失败的反馈。Fail-only 触发逐字节验证改进最多（11/14），但 Normal 被选最多（9/14）——因为成功轨迹提供「该保留什么」的参考，失败提供「该修什么」的对照，两者结合最优。
- **Success-only 的陷阱**：成功只展示「什么有效」，不提供「什么必须纠正」的对照。成功率低时，优化器会把偶然共性误当成任务级规则（DeepSeek–LiveMath 从 8 条成功轨迹外推出「最强/等价」启发式，把输出从选项标签改成完整选项文本，验证从 40.0 崩到 11.4）。
- **验证过滤 ≠ 测试提升**：LiveMath GPT-5.5 的 round-3 Fail-only 技能是唯一验证改进，却让 Test 降 6.6 分。文档示例：DocVQA 的 Normal 让 Test +0.2 但 Robustness 掉 12.4。
- **忽略不可恢复**：OfficeQA 案例显示，失败暴露「不支持的首轮答案」，成功轨迹给 Normal「该保留什么」的参考，最终合成「检索-读取-计算 + 答案格式约束」的技能，超越 Fail-only。

## 5. 借鉴价值

### 对该领域的贡献
第一次用**严格受控的反馈对比**把「哪些执行证据塑造技能进化」这个被忽视的设计维度独立出来，并给出反直觉但扎实的结论：**技能自进化是稀疏的、验证过滤的搜索，失败轨迹是核心驱动，Success-only 基本不可用，多轮收益递减且有模型/基准依赖性**。这为「何时该停」「该喂什么反馈」提供了证据基础。

### 横向对比
- 与 **VaG**（Pre-Commit Gating）：VaG 从「污染的不可逆性」推出「准入必须前置」，本文从「反馈的稀疏性」揭示「进化本身是过滤搜索」。两者互补：VaG 关注「要不要放行」，本文关注「放行后喂什么反馈、跑几轮」。都指向「验证前置」而非「无条件累积」。
- 与 **SkillEvolBench**：SkillEvolBench 提供演化评估基准/度量，本文提供受控反馈对比的**实验范式**，可视为基准的补充。
- 与 **SkillRevise/SkillForge**：这些系统用失败修订，但没隔离反馈组成；本文证明「失败确实关键」这一假设的边界——但它一定要配成功提供的「保留参考」。
- 与 **SSO**：SSO 用无监督 LLM judge 做比较式反馈，本文用受控的离线反馈视角对比——都强调「反馈内容决定进化质量」。

### 局限性
1. **规模小且受控**：主研究 14 设定、42 运行，CI 带宽大，靠方向差异而非单轮显著性。
2. **不算新的学习方法**：本文是「评估/诊断」工作，提供的不是新进化算法，而是对现有方法的受控检验。
3. **验证器依赖**：依赖各基准自己的验证器，验证器选择会影响结论（作者也明确提到 verifier sensitivity）。
4. **测试时扩展对比有限**：只在 GPT-5.5 上做，且 Parallel Sampling 是 oracle 上界，现实中不可得。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]（智能体记忆）— 从情景经验到程序技能演化的评估基准
- [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]]（智能体记忆）— 失败定位技能缺陷并修订
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|When Self-Evolution Backfires (VaG)]]（自进化智能体）— 技能准入治理
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]]（AgentSkill）— 记忆技能学习与进化

### 对比分析

| 对比维度 | 本文 (Feedback Dynamics) | SkillEvolBench | 差异分析 |
|----------|-----------|----------------|----------|
| 核心问题 | 反馈组成如何影响多轮技能进化 | 如何评估从经验到技能的演化过程 | **递进**：SkillEvolBench 提供度量，本文提供受控反馈实验范式 |
| 方法范式 | 受控反馈对比（固定流程，只变反馈） | 基准 + 度量 | **互补**：一个测「怎么评估」，一个测「喂什么反馈」 |
| 结论 | 进化稀疏、失败驱动、Success-only 无用 | 提供演化阶段的判断标准 | **相互印证**：都指向「进化非单调、需验证筛选」 |

| 对比维度 | 本文 (Feedback Dynamics) | When Self-Evolution Backfires (VaG) | 差异分析 |
|----------|-----------|----------------|----------|
| 核心问题 | 反馈稀疏性 + 何时该停 | 污染不可逆性 + 准入何时该挡 | **互补双视角**：一个从「证据供给」、一个从「准入控制」看同一问题 |
| 方法范式 | 受控评估（诊断） | pre-commit 门控（治理机制） | **不同路径**：本文诊断现象，VaG 给出解决方案 |
| 结论一致性 | 多轮收益递减、验证过滤必要 | 无条件累积变差、必须前置验证 | **互相支持**：两篇独立得出「需要验证筛选」 |

| 对比维度 | 本文 (Feedback Dynamics) | SkillRevise | 差异分析 |
|----------|-----------|-------------|----------|
| 核心问题 | 不同反馈视角的对比 | 用失败修订技能 | **验证/扩展**：本文验证了 SkillRevise 依赖失败这一假设的边界，并补充「失败需配成功参考」 |
| 方法范式 | 受控实验 | 失败定位 + 修订 | **包含**：本文把 SkillRevise 归入 failure-driven 类，并孤立其效果 |

### 位置定位
- **本文在领域中的位置**：不是新方法的提出者，而是**受控评估者/对比验证者**——它把「反馈选择」这个被忽视的设计维度独立出来检验。
- **与已有论文的演进关系**：技能自进化线从「如何蒸馏」（Trace2Skill）→「如何评估」（SkillEvolBench）→「如何治理」（VaG）→「如何喂反馈」（本文 Feedback Dynamics）。本文在为 SkillRevise 这类失败驱动方法提供证据边界，与 VaG 共同支撑「验证/治理前置」的方向。
- **后续研究方向**：① 把反馈对比与 VaG 的门控结合——不同反馈视角产出的技能，其污染率是否不同；② 把「何时停」的发现做成自适应停止准则；③ 扩展受控反馈到更多 backbone 与更长时间尺度。

## 我的评价

**8.2/10** — 扎实的受控评估工作，用一个干净的实验设计回答了「反馈到底怎么影响技能进化」，给出反直觉但重要的稀疏性结论。不提出新方法，但对现有自进化系统的设计有直接指导意义。与 VaG 形成「诊断–治理」互补。

## 相关论文
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 前序：演化评估，本文做受控反馈对比
- [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]] — 被检验对象：失败驱动修订
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|When Self-Evolution Backfires (VaG)]] — 互补：准入治理
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — 相关：记忆技能进化

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.02636)
- [PDF](https://arxiv.org/pdf/2608.02636)
- [Code](https://github.com/HKUST-KnowComp/rethinkskill)