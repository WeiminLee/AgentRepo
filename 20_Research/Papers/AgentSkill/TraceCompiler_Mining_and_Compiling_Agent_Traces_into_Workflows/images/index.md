---
date: "2026-08-06"
type: "图片索引"
paper: "TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows"
---

# TraceCompiler (arXiv:2608.02680) 图片索引

| 图片 | 说明 |
|------|------|
| [[pipeline.png\|pipeline.png]] | 图1：Overview。多次噪声执行 → 行为聚类 → 去噪 → 依赖验证（hard edge 仅当证明数据流）→ 类型化工作流。核心原则：观测到的相邻 ≠ 依赖。 |
| [[fig_cluster_venmo.png\|fig_cluster_venmo.png]] | 图2：Venmo 收款意图编译。左边原始轨迹 vs 右边编译后工作流。灰=schema-discovery，红=重试/分页，白=必要步骤。34 次调用 → 11 次运行时调用。 |
| [[fig_cluster_spotify.png\|fig_cluster_spotify.png]] | 图3：Spotify/Todoist 意图编译。106 次调用，每首歌搜索是真正扇出（并行），但因"添加还是移除播放列表"方向未定（两个相反不可逆副作用），编译器拒绝产出可执行图。 |
| [[fig_call_reduction.png\|fig_call_reduction.png]] | 图4：调用削减。Venmo 34→11 运行时调用；Spotify/Todoist 只削减到逻辑活动数，因方向未定无可执行运行时计数。 |