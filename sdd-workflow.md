# TRAE SDD 使用说明

版本：2.0.0

本项目用 SDD（Specification-Driven Development，规格驱动开发）组织游戏 UI 制作：将需求写成可验证的规格，以规格和已确认设计驱动任务，再用实际产物完成验收。

## 开始使用

1. 在 TRAE IDE 打开本项目，使用内置 Agent。
2. 在输入框输入 `/`，从命令菜单选择 `sdd-start`，附上需求、PRD / GDD 或参考文件。
3. 查看 Agent 产出的规格、原型和设计，在对应节点给出具体反馈；已有确认按 `SDD-22｜确认复用` 复用。
4. 按流程完成基准页，再推进其他页面与最终交付。

示例输入：

```text
/sdd-start 为 game-hud 建立 UI 制作规格。需求文件是 projects/game-hud/references/game-gdd.md，
交付可交互 H5，目标画幅 1920×1080，暂不需要引擎导出。
```

这是用法示例，`game-hud` 及示例 GDD 并非当前项目已有产物。

项目命令按官方目录配置放在 `.trae/commands/`。如果当前客户端未展示命令，可直接输入“读取 `.trae/skills/ui-sdd/SKILL.md`，执行 start，需求是……”。这会使用同一流程。

## 组成与职责

```mermaid
flowchart TD
    C[斜杠命令：选择动作] --> S[ui-sdd 技能：执行步骤]
    A[主 Agent：协调与记录] --> S
    R[宪章、SDD 规则、UI 工作流] --> S
    S --> P[当前规格与设计]
    P --> T[任务及实现产物]
    T --> V[检查证据与用户验收]
    V --> P
    S --> E[专项审核子智能体]
    E --> A
```

| 组成 | 入口 | 维护内容 |
| --- | --- | --- |
| 通用规则 | [constitution.md](.trae/rules/constitution.md) | 文档、编号、状态、版本与确认 |
| SDD 规则 | [sdd.md](.trae/rules/sdd.md) | 执行路由、文档位置和追溯 |
| UI 规则 | [.trae/rules/sdd-ui.md](.trae/rules/sdd-ui.md) | 制作顺序与 UI 质量要求 |
| 命令 | [.trae/commands/](.trae/commands/) | 动作入口 |
| 技能 | [ui-sdd/SKILL.md](.trae/skills/ui-sdd/SKILL.md) | 动作步骤与模板选择 |
| 专项检查 | [.trae/agents/](.trae/agents/) | 规格检查、验收证据检查 |
| 协作入口 | [AGENTS.md](AGENTS.md) | Agent 阅读索引 |

子智能体由内置 Agent 调用。客户端需要启用 Subagents 目录；未启用时，主 Agent 按相同步骤完成检查。

## 日常命令

| 命令 | 使用时机 |
| --- | --- |
| `/sdd-start` | 从新需求开始或恢复既有范围 |
| `/sdd-spec` | 整理或补齐需求规格 |
| `/sdd-prototype` | 制作结构与关键操作原型 |
| `/sdd-design` | 制作基准风格或当前页效果图 |
| `/sdd-plan` | 将设计转成实现方案和任务 |
| `/sdd-implement` | 执行当前页素材、H5 与自检 |
| `/sdd-review` | 检查指定产物或处理用户验收意见 |
| `/sdd-deliver` | 联调、打包和最终交付 |
| `/sdd-change` | 分析变更并更新受影响内容 |
| `/sdd-handoff` | 建立或接收交接 |
| `/sdd-status` | 只读查看当前进度和下一动作 |

输入中可以附 scope（项目目录名称）、页面编号、任务编号、文件路径和版本。例如：

```text
/sdd-review game-hud 基准页：确认本次展示的 design.md 1.0.0 与默认、禁用状态效果图。
/sdd-implement game-hud 执行 TASK-1.0.7。
/sdd-change game-hud 将背包入口从主界面移入暂停菜单，请分析影响。
/sdd-status game-hud
```

确认对象、版本和范围由实际展示材料决定；以上编号和版本仅为语法示例。阶段条件集中维护在 [节点表](.trae/skills/ui-sdd/references/stages.md)，执行步骤见 [动作步骤](.trae/skills/ui-sdd/references/operations.md)。

## 文档位置

```text
仓库根目录/
├── .trae/                         公共规则、命令、智能体、技能与模板
├── AGENTS.md / README.md          协作与使用入口
├── ui-workflow.md / sdd-workflow.md 公共流程说明
└── projects/<项目名称>/
    ├── sources.md                 来源与确认
    ├── changes.md                 文档修订
    ├── tasks.md / tasks/          本项目任务总表与详情
    ├── reviews.md / reviews/      审核总览与清单
    ├── handoffs.md / handoffs/    按需建立交接
    ├── references.md / references/ 参考总览与资料
    ├── assets.md / assets/        按需建立资产文档
    ├── prompts.md / prompts/      按需建立提示词文档
    ├── spec.md                    当前有效需求
    ├── prototype.md               结构与交互
    ├── visual.md                  视觉规范
    ├── implementation.md          实现方案
    ├── pages/<page>/design.md     页面设计
    └── delivery.md                交付说明
```

实际 H5、图片和导出包的位置由实现方案确定；资产文档记录实际文件引用。目录按产物出现的阶段建立，无需预先填充空文档。

项目目录名称与 `scope` 的关系引用 `SDD-07｜范围标识`。任务编号采用 `SDD-12｜任务分配` 的项目内序列；任务详情的文档版本独立递增。跨项目引用与委派采用 `SDD-24｜跨项目定位`。

## 与 TRAE 内置 Spec 的关系

这套流程通过普通 Agent 和项目命令即可使用。`/sdd-spec` 是项目命令，内置 `/Spec` 是客户端工作流入口，两者各有入口。

若使用内置 Spec，按 `SDD-06｜规格位置`、`SDD-08｜全局记录`、`SDD-21｜内置模式衔接` 衔接：

- 业务规格使用宪章定义的项目 `spec.md`。
- 内置模式需要的局部 `tasks.md` 只引用所属项目的任务总表及相关任务详情；与项目总表同路径时直接复用。
- 局部 `checklist.md` 只引用所属项目 `reviews/` 下的实际审核清单。

内置模式自身的批准提示继续由客户端处理。若客户端要求另建任务状态记录，按 `SDD-23｜冲突处置` 改用普通 Agent 项目命令，继续使用所属项目的记录。

## 检查与维护

运行静态检查：

```bash
python3 .trae/skills/ui-sdd/scripts/check_sdd.py
```

脚本检查配置元信息、11 个命令的路由、G1–G11 节点、Markdown 相对链接、规则编号和任务总表。它不判定图片质量、浏览器交互或用户是否批准。

添加 `--self-test` 可在临时副本验证断链、非法任务状态、规则重号、未填写占位符和缺失命令的检出能力。

修改公共行为时更新对应规则；修改执行方式时更新技能步骤；修改业务需求时使用 `/sdd-change`。流程规格见 [ui-sdd/spec.md](projects/ui-sdd/spec.md)。
