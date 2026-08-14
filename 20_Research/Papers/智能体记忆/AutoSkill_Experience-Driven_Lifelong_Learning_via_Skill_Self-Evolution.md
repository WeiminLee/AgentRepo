---
date: "2026-08-07"
paper_id: "arXiv:2603.01145"
title: "AutoSkill: Experience-Driven Lifelong Learning via Skill Self-Evolution"
authors: "Yutao Yang, Junsong Li, Qianjun Pan, Bihao Zhan, Yuxuan Cai, Lin Du, Jie Zhou, Kai Chen, Qin Chen, Xin Li, Bo Zhang, Liang He"
institution: "华东师范大学（ECNU）、上海人工智能实验室"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-acquisition
  - skill-evolution
  - skill-bank
  - lifelong-learning
  - experience-driven
  - memory-to-skill
  - self-evolving
  - 技能获取
  - 技能库
  - 终身学习
quality_score: "7.5/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# AutoSkill: Experience-Driven Lifelong Learning via Skill Self-Evolution

## 基础信息
- **论文ID**：arXiv:2603.01145
- **作者**：Yutao Yang, Junsong Li, Qianjun Pan, Bihao Zhan, Yuxuan Cai, Lin Du, Jie Zhou, Kai Chen, Qin Chen, Xin Li, Bo Zhang, Liang He
- **机构**：华东师范大学（ECNU）、上海人工智能实验室
- **发布时间**：2026-03-01
- **会议/期刊**：arXiv (cs.CL, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2603.01145) | [GitHub](https://github.com/ECNU-ICALK/AutoSkill)

## 摘要

### 英文摘要
In practical LLM applications, users repeatedly express stable preferences and requirements—such as reducing hallucinations, following institutional writing conventions, or avoiding overly technical wording—yet such interaction experience is seldom consolidated into reusable knowledge. Consequently, LLM agents often fail to accumulate personalized capabilities across sessions. We present AutoSkill, an experience-driven lifelong learning framework that enables LLM agents to automatically derive, maintain, and reuse skills from dialogue and interaction traces. AutoSkill abstracts skills from user experience, supports their continual self-evolution, and dynamically injects relevant skills into future requests without retraining the underlying model. Designed as a model-agnostic plug-in layer, it is compatible with existing LLMs and introduces a standardized skill representation for sharing and transfer across agents, users, and tasks. AutoSkill turns ephemeral interaction experience into explicit, reusable, and composable capabilities.

### 中文翻译
实际 LLM 应用中，用户反复表达稳定的偏好与需求（如减少幻觉、遵循机构写作规范、避免过于技术化的措辞），但这类交互经验很少被沉淀为可复用知识，导致 LLM agent 跨会话难以累积个性化能力。作者提出 **AutoSkill**，一个**经验驱动的终身学习框架**，让 LLM agent 从对话与交互轨迹中自动派生、维护、复用技能。AutoSkill 从用户体验中抽象技能、支持持续自进化、无需重训底层模型即可把相关技能动态注入未来请求。作为**模型无关的插件层**，它兼容现有 LLM，并引入标准化技能表示支持跨 agent/用户/任务的共享与迁移，把转瞬即逝的交互经验变成显式、可复用、可组合的能力。

## 1. 解决什么问题？

### 背景
LLM agent 正从受控基准走向真实部署，一个反复出现的模式是：**用户跨会话一再重述稳定偏好与操作要求**——不要幻觉、遵循官方写作风格、少用技术黑话、坚持某个工作流。现有记忆增强 agent 强调长期保存用户特定信息，但实践中这种重复交互经验很少被转成可复用能力，用户习惯与任务期望往往每个新会话都得从头重建。

### 问题是什么
现有方案只给部分解：
1. **参数更新/自进化**（self-reflection、feedback 驱动优化、self-training）能改行为，但在需要频繁细粒度个性化时成本高、难控制。
2. **记忆方法**（MemGPT、Mem0 等）保留事实/偏好/对话内容，但把过往交互当**待检索的文本**而非**待操作化的行为**。
3. **agent 框架/技能学习**（ReAct、Voyager、Reflexion）展示了可复用策略价值，但技能常**隐含在 prompt/轨迹/策略里**，缺统一机制做检查、编辑、迁移、长期维护。

核心问题：**能否把"反复出现的交互经验"转成显式、可复用、可维护、版本化的技能工件，让 agent 跨会话累积个性化能力而不重训模型？**

## 2. 用了什么方法？

### 核心思想
AutoSkill 把重复交互经验**不当作记忆，而当作技能形成的来源**：从用户交互中抽象可复用行为，结晶成标准化的 **SKILL.md 显式技能工件**（可检查/编辑/合并/版本化/跨会话复用），推理时检索注入相关技能、后台持续提取维护。一句话：**把"记忆"从文本记录升级为"行为单元"，让 agent 通过显式技能自进化实现终身个性化。**

### 方法架构
论文框架图（Figure 1）：

![[2603.01145_x1.png|800]]

> 图1：AutoSkill 框架。两个紧耦合循环：右侧"技能进化"循环把交互经验经提取+维护转成显式技能；左侧"技能增强响应生成"循环用当前技能库经查询重写、技能检索、上下文注入支持响应生成。通过显式记忆增长而非模型微调持续改进。

技能表示（关键定义）：

`$$s=(n,d,p,\tau,\gamma,\xi,v)$$`

其中 n=技能名、d=描述、p=可执行指令 prompt、τ=触发集、γ=标签集、ξ=示例集、v=版本号。技能库 `$\mathcal{B}_u^t$` 按用户维护。

### 关键创新
1. **显式技能工件（核心洞见）** — 把技能当作一等系统对象（SKILL.md 工件，可搭配 scripts/references/assets），而非隐式 prompt/轨迹/策略。行为模式（风格约束、响应策略、工具流程、领域约定）被结晶成可检查/编辑/合并/版本化的工件，提升透明、可控、可维护。
2. **只从用户侧信号提取（核心洞见）** — 技能提取**只用用户查询** `$\{q_1,\dots,q_t\}$`，不用模型响应当证据——避免把模型自己的内容/幻觉沉淀成"技能"，只捕获稳定用户需求。提取 prompt 强调捕捉"怎么做类似任务"的可移植规则、去掉一次性请求/过时约束/模型编造细节。
3. **检索辅助的 add/merge/discard 维护 + 版本化合并** — 新候选不直接入库，先检索最相似邻居做局部证据，judge 只对比候选与最近邻居（而非整个库）决定 add/merge/discard，可扩展性好。merge 时保留原能力身份、语义并集而非文本拼接、版本号 bump——**技能库靠"精炼"而非"重复"进化**。
4. **training-free 双循环 + 低摩擦部署** — 响应循环（查询重写→混合稠密/BM25检索→阈值 Top-K 注入→技能条件生成）在线、进化循环（提取→管理→合并）异步后台，互不阻塞。提供 Python SDK / Web UI / OpenAI 兼容反向代理三种接口，模型无关插件层可插任意 LLM。

## 3. 实验怎么设计的？

### 数据集
- 本文是**系统/框架论文**：描述动机、架构、技能生命周期与实现，并相对记忆/检索/个性化/agentic prior work 定位。抓取到的正文未给出 CL-bench 等定量实验表（Ctx2Skill 论文将 AutoSkill 的文档级变体 AutoSkill4Doc 用作基线，可作间接参照）。

### 基线方法
- 定位对照：参数自进化（SELF/RISE/SEC）、长期记忆（MemoryBank/MemGPT/Mem0/A-MEM）、技能学习（ReAct/Toolformer/Voyager/Reflexion）。

### 评估指标
- 系统论文，未给出统一量化指标；间接参照：Ctx2Skill 里 AutoSkill4Doc 在 CL-bench 上 GPT-4.1 求解率 13.2（vs Ctx2Skill 16.5）。

### 主要结果
- 无硬实验结果（截至抓取正文）。核心产出是**可部署系统**：SKILL.md 工件 + SkillBank 存储（Users/Common/vectors 分离）+ 三接口。
- 设计主张：技能库靠"精炼"而非"重复"进化，靠版本化合并保持一致性，避免重叠 prompt 碎片。

## 4. 消融实验与结论

### 消融设计
- 系统论文，未提供完整消融。设计上：提取只用用户查询（排除模型响应污染）、judge 只对比最近邻居（控制规模）、merge 语义并集 + 版本 bump（防重复）。

### 关键结论
- 设计层面的核心主张：**显式技能 + 受控进化 + 低摩擦部署**三原则。对比隐式记忆（待检索文本）与隐式策略（隐含在 prompt/轨迹），AutoSkill 主张"行为单元"更适合保存稳定偏好/风格约束/重复工作流——这类知识难用纯文本片段表示。

## 5. 借鉴价值

### 对该领域的贡献
把"交互经验"从记忆提升为**显式可复用技能工件**，提供完整的**经验→技能→检索→维护**生命周期与部署接口，推动"终身个性化 agent / 个人数字替身"的实用路径。对用户研究的 skill 生命周期，这是**技能形成侧"经验→技能"分支 + 建库维护**的开源系统代表——直接演示了一个可落地的 SKILL.md 技能库怎么从对话轨迹提取、维护、复用。

### 横向对比
- 相比 **Ctx2Skill**（同批深读）：AutoSkill 从多轮对话/交互轨迹提取（经验→技能，有用户查询信号），Ctx2Skill 从单一复杂文档提取（上下文→技能，零外部反馈）；AutoSkill 靠检索式 add/merge/discard 维护，Ctx2Skill 靠对抗 self-play + 跨时间重放。Ctx2Skill 把 AutoSkill4Doc 当基线并大幅超越（16.5 vs 13.2）。
- 相比 **CODESKILL**（技能管理可学习化）：CODESKILL 用 RL 学管理策略（add/merge/drop），AutoSkill 用 prompt 驱动 judge 做 add/merge/discard——同为"技能库怎么维护"的两种路径（可学习 vs prompt 规则）。
- 相比 **SkillCenter**（开源技能库质量门控）：SkillCenter 用 SkillGate 门控入库外部技能，AutoSkill 用检索辅助 judge 门控自产技能——一个管"收不收外部技能"、一个管"自产技能怎么进库"。
- 相比 **SkillReducer**（技能内容瘦身）：SkillReducer 压缩既有技能 token，AutoSkill 从源头控制技能质量（discard 门 + 语义合并），一个管"瘦身"、一个管"入库质量"。

### 局限性
- 系统/框架论文，**缺定量实验**（无统一基准上的硬指标），价值主要体现在架构与实现。
- 提取强依赖 LLM prompt 质量（提取/管理/合并均 prompt 驱动），judge/merge 的边界情况未系统刻画。
- 技能表示是单技能工件，多技能互依/组合语义未深入。
- 相比 RL 蒸馏（SkillRL/SKILL0），纯外部技能不更新参数，内化效率可能较低。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Ctx2Skill_From_Context_to_Skills|Ctx2Skill]] — 上下文→技能自博弈（同批深读，引用 AutoSkill4Doc 当基线）
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 技能库可学习维护
- [[SkillCenter_SkillHub_Open_Source_Skill_Library|SkillCenter]] — 开源技能库质量门控
- [[SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency|SkillReducer]] — 技能内容瘦身

### 对比分析
| 对比维度 | 本文 (AutoSkill) | Ctx2Skill | CODESKILL | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 交互经验→显式技能 | 无反馈上下文→技能 | 技能库可学习维护 | **AutoSkill 从"用户查询信号"出发最易落地** |
| 方法范式 | 提取+检索维护+版本合并 | 对抗 self-play + 重放 | 管理策略+GRPO+混合奖励 | prompt 规则 vs 自博弈 vs RL 管理 |
| 反馈来源 | 用户查询（user-side） | 无（Judge 自给） | 执行+rubric 奖励 | AutoSkill 居中有信号 |
| 参数 | 不更新（training-free） | 不更新（纯外部） | 策略可学习 | AutoSkill/Ctx2Skill 纯外部，CODESKILL 学管理 |
| 维护 | judge add/merge/discard + 版本 | Cross-time 均衡选择 | 显式 add/merge/drop | 三种维护路径互补 |

### 位置定位
- **本文在领域中的位置**：技能**形成侧"经验→技能"分支**的实用系统代表（显式 SKILL.md 工件 + 完整生命周期）。
- **演进关系**：技能形成（trace→skill W2S / **经验→skill AutoSkill** / 上下文→skill Ctx2Skill / 外部知识→skill Anything2Skill）→ 建库检索（SkillCenter/SkillTrace）→ 压缩执行（SkillZip/SkillReducer）→ 演化维护（GSE/CODESKILL/SkillHone）。AutoSkill 同时覆盖"形成 + 建库 + 维护"三环，是少见的完整单系统。
- **后续研究方向**：① 把 AutoSkill 的 prompt 驱动维护升级为 CODESKILL 式可学习管理策略；② 把其"只从用户查询提取"与 Ctx2Skill 的"零反馈自博弈"结合，覆盖更多输入形态；③ 给 AutoSkill 补上 CL-bench/agent 基准的定量消融，验证三原则的因果贡献。

## 我的评价

**7.5/10** — 以"显式 SKILL.md 技能工件 + 只从用户查询提取 + 检索辅助 add/merge/discard/版本合并"把交互经验沉淀为可复用能力，提供完整生命周期与三接口部署，是"经验→技能"分支的实用开源系统。但**缺定量实验**（系统/框架论文），价值主要在架构与实现而非验证，故评分低于有完整 CL-bench 结果与强消融的 Ctx2Skill(8.0)。

## 相关论文
- [[Ctx2Skill_From_Context_to_Skills|Ctx2Skill]] — 上下文→技能自博弈，将 AutoSkill4Doc 当基线并超越
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 技能库可学习维护，维护路径对照
- [[SkillCenter_SkillHub_Open_Source_Skill_Library|SkillCenter]] — 技能库质量门控，库层互补
- [[Trace-to-Skill_Learning_Generalizable_Skills_from_Agent_Traces|W2S]] — trace→技能，形成侧对照

## 外部资源
- [论文链接](https://arxiv.org/abs/2603.01145)
- [GitHub](https://github.com/ECNU-ICALK/AutoSkill)