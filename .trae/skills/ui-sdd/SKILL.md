---
name: ui-sdd
description: 按项目宪章和 UI 工作流执行规格驱动开发。用于启动 SDD、澄清规格、原型设计、视觉设计、任务拆解、逐页实现、验收、变更和交接；不用于与本项目 UI 流程无关的通用问答。
---

# UI SDD

## 加载依据

1. 读取项目根目录的 `.trae/rules/constitution.md`、`.trae/rules/sdd.md` 和 `ui-workflow.md`。
2. 读取根目录 `sources.md`、`tasks.md` 及当前 scope 的 `spec.md`；首次运行时按需建立缺失记录。
3. 按 SDD-18 读取相关任务、审核或交接详情，确定当前页和执行节点。
4. 读取 [节点表](references/stages.md) 和 [动作步骤](references/operations.md) 中本次动作对应部分。
5. 需要建立文档时，从 [规格与设计模板](assets/spec-design.md)、[任务与审核模板](assets/task-review.md)、[记录与交接模板](assets/records.md) 选取对应片段。

## 动作路由

| 动作 | 用途 |
| --- | --- |
| start | 识别范围和已有产物，进入首个可执行动作 |
| spec | 整理范围、交互要求和验收标准 |
| prototype | 制作关键路径原型和基准页线框 |
| design | 制作视觉规范、基准页或当前页设计 |
| plan | 编写实现方案并拆解组件、素材、实现与验收任务 |
| implement | 执行当前页素材与 H5 制作、自检 |
| review | 审核产物或处理用户的明确验收意见 |
| deliver | 执行整体联调、打包和交付校验 |
| change | 分析变更影响并回到相应节点 |
| handoff | 建立或接收任务交接 |
| status | 只读检查进度、缺口及下一动作 |

命令参数取自用户附带的自然语言，使用 `scope`、页面编号、任务编号、产物路径和反馈范围定位对象，不依赖未经验证的参数占位符展开。

## 执行

1. 按节点表检查本次动作所需输入，依据 Q-01 至 Q-05 处理缺项。
2. 按动作步骤产出本次文档或实物。
3. 按 G-07、T-12、A-01 至 A-11、UI-01 至 UI-02 和 SDD-22 处理检查与确认。
4. 按 SDD-03 汇总来源、修订、任务及本次相关总览。
5. 输出可查看的本次结果、未完成事项和下一动作。

## 专项检查

主 Agent 可将规格完整性检查交给 `.trae/agents/sdd-spec-reviewer.md`，将设计、任务和验收证据的一致性检查交给 `.trae/agents/sdd-evidence-reviewer.md`。

委派时提供 scope、任务、文件路径、版本、检查条款及期望输出。子智能体未启用时由主 Agent 执行同一检查。
