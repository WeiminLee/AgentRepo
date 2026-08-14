---
type: 系统配置记录
project: evil-read-arxiv
date: 2026-07-08
tags: [系统, 配置, evil-read-arxiv, 论文推荐]
---

# evil-read-arxiv 配置与修复记录

> 记录 evil-read-arxiv(论文搜索/推荐/分析 Claude Skills)在本机的配置、一处关键 bug 的诊断与修复。

## 一、环境与路径

| 项 | 值 |
|----|----|
| 源仓库 | `/Users/lwm/dev/SkillProjects/evil-read-arxiv` |
| Obsidian Vault | `/Users/lwm/WorkSpace/obsidian/AgentRepo` |
| 环境变量 | `OBSIDIAN_VAULT_PATH`(已写入 `~/.zshrc`) |
| Python 环境 | Vault 内 `.venv`(Python 3.12);依赖:pymupdf / PyYAML / requests / arxiv / pymed |
| 已装技能 | `~/.claude/skills/`:start-my-day、paper-analyze、extract-paper-images、paper-search、conf-papers |

### 配置文件位置(三份,需保持同步)
- 源仓库:`config.yaml`
- Vault 根:`config.yaml`(供 paper-search 的 paper_hunter.py 从 cwd 读取)
- Vault 内:`99_System/Config/research_interests.yaml`(供 search_arxiv.py 经环境变量读取)

### Vault 目录结构(技能脚本硬编码要求)
```
10_Daily/                         # 每日推荐笔记
20_Research/Papers/               # 论文详细笔记(按领域分子目录)
20_Research/PaperGraph/           # 知识图谱
99_System/Config/research_interests.yaml
```

### 研究方向(config.yaml → research_domains)
- **智能体记忆**:agent memory / long-term / episodic / working memory / memory retrieval / RAG …(19 关键词)
- **自进化智能体**:self-evolving / self-improving agent / self-refine / self-play / lifelong learning …(21 关键词)

## 二、使用方式

在 Vault 目录里,激活 venv 后启动 Claude Code:
```bash
cd "$OBSIDIAN_VAULT_PATH"
source .venv/bin/activate
claude
```
常用命令:`start my day`(每日推荐)、`paper-analyze <arxiv_id>`(深度分析)、`extract-paper-images <arxiv_id>`、`paper-search "关键词"`。

> Terminal 里用 Claude Code 触发,Obsidian 里看结果。Obsidian 本身不触发技能。

## 三、关键 bug 诊断与修复(2026-07-08)

### 症状
`start my day` 在"近30天"几乎搜不到记忆/自进化论文,与直觉(该领域论文很多)不符。

### 根因(实测证据)
默认模式按 **分类(cs.AI 等7类)+ 日期** 抓取,`sortBy=submittedDate 倒序` + `max_results=200`:
- 这7个分类近30天 arXiv 命中 **11,459 篇**;
- 取最新 200 篇 → 实际只覆盖 **2026-07-07 单独一天**,其余 29 天根本没抓取;
- 关键词只在事后打分阶段生效,抓都没抓到的论文自然过滤不出来。

> 注:**arXiv 分类没选错**——样本论文都落在 cs.AI/cs.CL/cs.LG/cs.MA,均在抓取分类内。问题在抓取策略,不在类目。

### 修复
只改 `start-my-day/scripts/search_arxiv.py`(源仓库 + 已装技能均已同步):
1. 新增 `search_arxiv_recent_by_domains()`:逐个研究域,用该域关键词直接查 arXiv(服务端过滤),再合并去重;
2. 默认模式 Step 1 改用该函数;配置无关键词域或未命中时,**自动回退**到原分类抓取。
3. `--categories` 参数保留,现仅用于回退兜底 + 打分时的"类别匹配"加分。

### 修复前后对比
| | 修复前 | 修复后 |
|---|---|---|
| 实际日期覆盖 | 仅 07-07 一天 | 06-08 ~ 07-08 完整30天 |
| 近期论文 | ~200(几乎无记忆相关) | 374 去重,307 打分,全部对口 |
| Top 结果 | 基本无记忆论文 | Gödel Machine 自进化、Nous/MemRefine 等记忆论文 |

## 四、已知遗留 / 待办
- **Semantic Scholar 未配 API key**:高热论文搜索易触发 429 限流(非致命,只影响"过去一年高引用"补充)。如需可在 config.yaml 的 `semantic_scholar_api_key` 填 key。
- **novelty(新近性)评分疑似恒为 0**:30天内论文按规则应 +3,实测 Top10 均为 0.0,relevance 仍占主导,推荐结果不受大影响,可后续排查。
- 三份 config 需手动保持同步(改研究方向时三处都要更新)。

## 关联
- 首个推荐结果:[[2026-07-08论文推荐]]
