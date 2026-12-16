---
name: analytics-business-briefing
description: Brief business owners on an analytics result when they must approve a decision; start a stage-five (阶段五) business briefing for business owners (业务负责人), translate evidence into options, and state the decision and rollout checks. Use after evidence is verified and before publication handoff.
---

# 阶段五：业务负责人简报

## 进入阶段

本技能接手已核验的分析结论，产出供业务负责人决策的简报。它遵循 `analytics-result-delivery` 的共享契约和 [结果交付入口](../../analytics-lifecycle/analytics-result-delivery/SKILL.md)，只编排简报的论证与版式，不重复 Excel、Wiki、WBS 或发布流程。证据未锁定或口径未核定时，退回对应上游阶段，不用简报掩盖缺口。

本技能的六个分支由 [新手六问](references/six_questions.md) 定义：为什么需要、为何选此呈现、证据从哪来、如何验证、如何 rollout、业务据此作何决定。每个分支都要在简报中给出可定位的答案；无法回答的分支写成待确认项，不写成结论。

## 执行步骤

### 1. 锁定决策与业务读者

写清审批对象、读者、要作的决定和不作的事。把“顾客体验”“维护成本”等目标写成目的，不写成已验证成效；时间、范围、预算未确认时标为待确认。承接共享契约中已确认的范围与稳定资产身份，不重开口径。

完成标准：读者能用一句话复述“要批什么、由谁批、批了以后授权什么”；目标、事实、预测、建议分列。

### 2. 编排六问与证据链

按 [新手六问](references/six_questions.md) 的回答次序组织正文：先结论和取舍，再证据来源、验证边界、rollout 条件与决定动作。每项判断只配一组能直接支持它的证据，图表和表格回链阶段四产物。采用 `claim-first` 写明判断，用 `humanizer-zh` 去掉空话；比较方案时并列基线、新值、差值和适用条件。

完成标准：六问逐项有答案；每个决策数字可回溯到已核验来源；事实、历史测算与建议不混写；不引入未授权的新模型、新数据或新口径。

### 3. 选择呈现与对齐层次

桌面用并排栏位把判断与对应证据配对，标题、证据起点和结论逐行对齐；移动端与打印按单一阅读顺序展开。一次简报最多三个首屏重点数字；图随文走，精确数值保留可访问的表。版式只服务于六问的先后，不为对齐制造空白，不套卡片。详细结构规则和反模式见 [版式契约](references/briefing_layout_contract.md)。

完成标准：遮住任一栏，另一栏仍能独立说清所查对象、比较方法和结论；桌面、移动端和打印的阅读顺序一致，无标题孤悬、串栏或图表错配。

### 4. 验证简报并交接发布

回读 Markdown 真源与渲染结果，核对数字、图序、表序、来源链接和附件路径；用 [验收清单](templates/briefing_acceptance_checklist.md) 逐项记录。离线检查宽屏、常规桌面与窄屏，核对目录跳转和打印顺序。通过后将真源和渲染件交给 `analytics-result-delivery` 的既定发布步骤；本技能不改正式件，不执行外部发布。

完成标准：清单各项有证据或通过状态；未通过项阻断交接；业务决定与待确认项明确，发布路径由结果交付技能继续执行。

## 阶段验收

六问可逐项回答，且每问的证据、验证与决定都能定位。简报不宣布未验证成效、上线日或节省工时；不写项目专名作为通用示例。中文业务正文按 `humanizer-zh` 润色，数字与口径保持不变。
