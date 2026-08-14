---
title: "Neural Procedural Memory: Empowering LLM Agents with Implicit Activation Steering"
tags: ["论文笔记", "智能体记忆", "procedural-memory", "activation-steering", "implicit-memory", "RAG-alternative"]
arxiv_id: "2606.29824"
date: 2026-06-29
authors: "Chengfeng Zhao, Yuqiao Tan, Shizhu He, Yequan Wang, Jun Zhao, Kang Liu"
domain: "智能体记忆"
---

# Neural Procedural Memory: Empowering LLM Agents with Implicit Activation Steering

## 1. 研究问题

现有 agent 的 procedural memory 主要通过 **RAG 注入显式文本指南**到上下文中，但这种方法存在 **text-action disconnect**：文本指令常常无法激活模型内部执行任务所需的正确表示。本文提出 **Neural Procedural Memory (NPM)**，用隐式 activation steering 替代显式文本注入。

## 2. 核心方法

### 2.1 NPM 框架

```
历史对比经验 → 蒸馏 → Steering Vectors (激活空间)
                            ↓
                    直接激活任务相关神经机制
                            ↓
                       引导任务执行
```

- **Training-free**：不需要微调模型参数
- **Implicit**：通过激活向量而非文本指令传递 procedural knowledge
- **Contrastive**：从历史成功/失败对比经验中学习 steering vectors

### 2.2 与 RAG 的对比

| 维度 | RAG (显式) | NPM (隐式) |
|------|-----------|-----------|
| 表示形式 | 文本指令 | 激活向量 |
| 作用方式 | 上下文注入 | 激活导向 |
| 问题 | text-action disconnect | 需要对比经验 |
| 优势 | 可解释 | 直接激活神经回路 |

### 2.3 组合优势

NPM 与显式工作流**结合使用**时提供互补优势，实现更鲁棒的任务执行。

## 3. 实验结果

- 四个 agent 基准上性能与显式文本指令基线**相当**
- 组合隐式 steering + 显式工作流 > 单独使用任一种
- 表示分析表明 steering vectors 编码了**一致的任务逻辑**，在激活空间中形成有组织结构

## 4. 与已有笔记的对比分析

### 与 [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as Controlled Process]] 的对比

Memory as Controlled Process 通过 MDP/Contextual-Bandit 学习**何时**检索记忆，NPM 关注**如何**表示记忆。两者互补：前者优化记忆管理策略，后者优化记忆表示形式。结合后可以实现"何时激活什么记忆"的完整解决方案。

### 与 [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] 的对比

MSCE 的 L2 policies 是**显式文本技能**，NPM 是**隐式激活技能**。MSCE 的 evidence links 提供可解释性，NPM 的 activation steering 提供更直接的执行控制。理想系统可能结合两者：MSCE 负责可解释的 evidence-grounded 技能生成，NPM 负责将技能转化为激活导向。

### 与 [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals|Distill Skills into Weights]] 的对比

两者都探索了"技能不应仅作为文本 prompt"的思想。Distill Skills into Weights 将技能蒸馏到模型权重中（需要训练），NPM 通过 activation steering（training-free）。NPM 的方法更轻量，但可能不如权重蒸馏持久。

## 5. 关键贡献

1. **首次将 activation steering 应用于 agent procedural memory**
2. **Training-free**：不需要微调，即插即用
3. **解决 text-action disconnect**：绕过文本指令的局限性
4. **与显式方法互补**：组合使用优于单独使用

## 6. 局限与思考

- 性能与显式文本指令"相当"而非"超越"，提升主要来自组合使用
- 需要历史对比经验来蒸馏 steering vectors，冷启动问题
- Steering vectors 的可解释性和可调试性不如文本指令
- 不同任务可能需要不同的 steering vectors，管理复杂度

## 7. 对 memory-to-skill 方向的启示

NPM 为 memory-to-skill 提供了一种**全新的技能表示和执行范式**：技能不一定是文本，可以是激活向量。这为 memory-to-skill 方向打开了新维度：
1. Memory→skill 的转换可以不仅是文本压缩，还可以是激活模式提取
2. 隐式表示可能解决显式文本技能的 "instruction following" 瓶颈
3. 混合表示（显式文本 + 隐式激活）可能是最优方案