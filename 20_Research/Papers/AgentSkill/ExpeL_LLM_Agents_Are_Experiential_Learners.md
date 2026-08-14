---
date: "2026-08-12"
paper_id: "2308.10144"
title: "ExpeL: LLM Agents Are Experiential Learners"
authors: "Andrew Zhao, Daniel Huang, Quentin Xu, Matthieu Lin, Yong-Jin Liu, Gao Huang"
domain: "AgentSkill"
tags:
  - 论文笔记
  - AgentSkill
  - trace-to-skill
  - experiential-learning
  - training-free
  - memory
quality_score: "8.0/10"
related_papers:
  - "Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills"
  - "Reflexion_Language_Agents_with_Verbal_Reinforcement_Learning"
  - "Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models"
created: "2026-08-12"
updated: "2026-08-12"
status: analyzed
---

# ExpeL: LLM Agents Are Experiential Learners

## 基础信息
- **论文ID**：arXiv:2308.10144
- **作者**：Andrew Zhao, Daniel Huang, Quentin Xu, Matthieu Lin, Yong-Jin Liu, Gao Huang
- **机构**：Tsinghua University（清华大学）
- **发布时间**：2023-08-20（v3: 2024-12-20）
- **会议/期刊**：AAAI 2024
- **链接**：[arXiv](https://arxiv.org/abs/2308.10144) | [PDF](https://arxiv.org/pdf/2308.10144)

## 摘要

### 英文摘要
The recent surge in research interest in applying large language models (LLMs) to decision-making tasks has flourished by leveraging the extensive world knowledge embedded in LLMs. While there is a growing demand to tailor LLMs for custom decision-making tasks, finetuning them for specific tasks is resource-intensive and may diminish the model's generalization capabilities. Moreover, state-of-the-art language models like GPT-4 and Claude are primarily accessible through API calls, with their parametric weights remaining proprietary and unavailable to the public. This scenario emphasizes the growing need for new methodologies that allow learning from agent experiences without requiring parametric updates. To address these problems, we introduce the Experiential Learning (ExpeL) agent. Our agent autonomously gathers experiences and extracts knowledge using natural language from a collection of training tasks. At inference, the agent recalls its extracted insights and past experiences to make informed decisions. Our empirical results highlight the robust learning efficacy of the ExpeL agent, indicating a consistent enhancement in its performance as it accumulates experiences. We further explore the emerging capabilities and transfer learning potential of the ExpeL agent through qualitative observations and additional experiments.

### 中文翻译
最近将大语言模型（LLM）应用于决策任务的研究蓬勃发展，得益于 LLM 中嵌入的广泛世界知识。虽然定制 LLM 用于特定决策任务的需求日益增长，但针对特定任务微调不仅资源密集，还可能削弱模型的泛化能力。此外，GPT-4 和 Claude 等最先进的语言模型主要通过 API 调用访问，其参数权重为专有且不公开。这一现状强调了需要新的方法论，使智能体能够从经验中学习，而无需参数更新。为此，我们提出了 Experiential Learning（ExpeL）智能体。该智能体自主地从一组训练任务中收集经验，并用自然语言提取知识。在推理时，智能体回忆其提取的洞见和过往经验，以做出明智的决策。实验结果凸显了 ExpeL 智能体的稳健学习效能，表明其性能随经验积累而持续提升。我们还通过定性观察和额外实验探索了 ExpeL 智能体的涌现能力和迁移学习潜力。

## 1. 解决什么问题？

### 背景
2023 年，LLM 被广泛用于决策任务（如 ReAct、Reflexion），但面临两个瓶颈：一是微调成本高、会损害泛化能力；二是 GPT-4/Claude 等最强模型只能通过 API 调用，无法微调。**参数冻结的前提下，如何让 agent 从过往经验中持续学习？**

### 问题是什么
现有方法（如 Reflexion）只做"单次反思"——执行失败后总结教训，但教训用完就丢，不会跨任务积累。ExpeL 要解决的问题是：**如何让 agent 像人类一样，把多次任务中积累的经验提炼成可跨任务复用的知识，且不需要任何参数更新？**

## 2. 用了什么方法？

### 核心思想
**把经验学习拆成两个阶段**：训练时从多个任务中"收集经验 → 提取跨任务洞见"；推理时"回忆相关洞见 → 指导决策"。全程用自然语言作为知识载体，不碰模型参数。

### 方法架构

```mermaid
graph TB
    subgraph 训练阶段
        A[训练任务集] --> B[收集经验<br/>gather experiences]
        B --> C[提取跨任务洞见<br/>extract insights]
        C --> D[经验池 + 洞见库]
    end
    subgraph 推理阶段
        E[新任务] --> F[回忆相关洞见<br/>recall insights]
        D --> F
        F --> G[基于洞见做决策<br/>informed decision]
    end
```

> 架构：训练阶段从多任务中收集经验并提取跨任务洞见，推理时回忆相关洞见指导决策。

### 关键创新
1. **训练无关（training-free）的经验学习** — 第一个在参数冻结条件下实现跨任务经验积累的 agent 框架，对只能通过 API 调用闭源模型（GPT-4/Claude）的场景至关重要
2. **自然语言作为知识载体** — 经验以自然语言存储和检索，不需要额外的知识表示或嵌入模型，极简且可解释
3. **两阶段分离** — 训练时提取洞见、推理时回忆洞见，两者解耦，使训练阶段的经验积累可以独立于推理时的具体任务

## 3. 实验怎么设计的？

### 数据集
- **HotpotQA**：多跳推理问答
- **ALFWorld**：具身家庭环境
- **WebShop**：网页商品搜索

### 基线方法
- **ReAct**：基础推理-行动循环
- **Reflexion**：单次反思学习
- **原始 LLM**：无经验学习的基座

### 评估指标
- 任务成功率（Success Rate）

### 主要结果
- ExpeL 在三个基准上均超越 ReAct 和 Reflexion
- 性能随积累经验数量单调提升——证明跨任务经验积累确实有效
- 展示了从简单任务到困难任务的迁移学习能力

## 4. 消融实验与结论

### 消融设计
- 移除跨任务洞见提取（仅保留单任务经验）→ 验证跨任务抽象的贡献
- 移除经验回忆（仅用当前任务上下文）→ 验证经验记忆的贡献

### 关键结论
- 跨任务洞见提取是关键增益来源——单任务经验只能改善"同一任务重试"，跨任务抽象才能带来真正的新任务泛化
- 经验池大小与性能正相关——越多经验，提取的洞见质量越高

## 5. 借鉴价值

### 对该领域的贡献
ExpeL 是 **trace→skill 方向的早期开创性工作**（2023年）。它第一次系统性地证明：agent 可以将跨任务执行经验提炼为可复用的自然语言知识，且全程不需要参数更新。这为后续的 Trace2Skill、SkillDisCo、MSCE 等工作奠定了"从经验中提取可复用知识"这一基本范式。

### 横向对比
- **vs Trace2Skill**：ExpeL 是"跨任务经验池 → 提取洞见"，Trace2Skill 是"单条轨迹 → 蒸馏 skill"。ExpeL 的跨任务视角更早，但 Trace2Skill 的 skill 结构更规范
- **vs Reflexion**：Reflexion 只做单任务内的反思，不跨任务积累；ExpeL 实现了跨任务的知识积累
- **vs Voyager**：Voyager 用代码作为技能载体，ExpeL 用自然语言；两者都是 training-free，但载体不同

### 局限性
1. **经验提取依赖 LLM 质量**：洞见提取的质量完全取决于 LLM 的归纳能力，没有验证机制
2. **自然语言检索粗糙**：用简单的语义相似度检索相关洞见，没有结构化检索机制
3. **实验规模有限**：只在三个相对简单的基准上验证，未涉及长程复杂任务
4. **洞见管理缺失**：没有去重、合并、退役等机制，洞见库会无限膨胀

## 我的评价

**8.0/10** — 作为 trace→skill 方向的早期开创性工作，ExpeL 的核心贡献是"跨任务经验积累 + training-free"这一范式的首次系统性验证。方法简洁，思路清晰，但洞见提取和检索机制都比较原始，后续工作（Trace2Skill、SkillDisCo、MSCE）在结构化和可验证性上做了大幅改进。

## 相关论文
- [[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 后继工作：从单轨迹蒸馏 skill，结构更规范
- [[20_Research/Papers/自进化智能体/Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models|Voyager]] — 同时期工作：代码作为技能载体
- [[20_Research/Papers/智能体记忆/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — 后继工作：记忆与技能协同进化，引入跨 episode 复现门槛

## 外部资源
- [arXiv 论文](https://arxiv.org/abs/2308.10144)
- [PDF 下载](https://arxiv.org/pdf/2308.10144)