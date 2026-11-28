---
name: dashenlin-ppt-polish
description: Use when polishing DaShenLin review slides via SVG lanes, patching existing PPTX slides/notes in place with minimal XML diffs, auditing typography/forbidden terms, or previewing slide PNGs in product_strategy.
---

# 大参林述职 PPT

按页校对、预览、确认。以当前磁盘稿为基线。项目工具位于 `topics/smart_assortment/04_outputs/ppt_master/templates/dashenlin/`，从仓库根目录运行命令。

## 路径选择（先选一）

- **SVG Lane 改版**（重排布局、新建/合并页面）：走 `scripts/page_lane.py` 抽取与合并链路。
- **原生 PPTX 原位微调**（保版式、保页序、只改数值/文案/备注/矢量图）：按 [原生 PPTX 保真补丁规范](references/pptx-in-place-patch.md) 以源 ZIP 为底做最小 XML 替换。

## 执行步骤

1. **锁定基线与先给建议。** 核对目标文件、版本、页码；遇 `%TSD-Header-###%` 先用 `decrypt-materialize` 解密。新改页面前先给出 2–3 条具体优化建议或列明数据真源原文与门店范围，与用户对齐后再动稿。完成条件：目标页、备注与真源口径已对齐。
2. **核数、定主张、业务化改写。**
   - **指标与口径**：展开完整指标名（如「目录销售额占比」「目录毛利额占比」「店均清理不动销库存成本」），用业务可读口径（如「组货口径」）替代内部字母代号；页脚仅写业务口径与统计截至时间。
   - **视觉与叙事**：顶部横幅放 claim-first 量化结论；采用平面去框构图（左对齐轴、细分隔线、顶部 KPI ≤ 3 个）。同期对比使用「去年 vs 今年」并列双柱；证明仓库承接无压优先用「实收柱状 + 周转折线」组合图；策略归因按「存量下行 → 增量正贡献 → 汰换优化 → 净正收益」组织；工作举证避免写成修复自身 bug。改动克制，保留原版层级与排版风格。
   - **布局与对齐**：同栏新图元对齐上方标题 `x` 基准线；左右栏与季度多列时间轴（如 Q1–Q4）垂直均匀铺展至近底线（不挤在上半区）；同栏多张图片高度均衡协调（上排对齐）；清除段落遗留 `<a:buChar>` 圆点与缩进；术语业务化（「货架异常率」替代「失配」）；正文页缺少 `master-shape` 绿色页眉横条或书签时从基准页补回最底层。
   - **去 AI 味与色阶呼应**：横幅与小标题使用业务直白动词（避开「定位堵点/反哺/迭代」等模板词）；重点栏切换主色时，对应图注或子模块主色同步呼应。
   - 完成条件：每页单一主张、零内部黑话、每个数字可追溯至真源。
3. **几何检查、门禁与渲染预览。**
   - 改后必跑**四项硬阻断脚本检查**（任一不通过不得出图）：① `buChar == 0`（无遗留圆点）；② `overlaps == 0` 与 `WRAP == 0`（防碰撞与意外换行）；③ 同页多栏底部 `max_y` 差 `<= 40pt`（防止某栏或季度计划挤在上半区）；④ 正面业务表达与真源口径全量复核（覆盖正文与备注，无负向残留词或缩略黑话）。更新矢量图元前先按名称前缀全清旧节点。
   - 整稿收官时运行 `dashenlin_ppt_kit.py audit-gates <pptx> --content-slides <spec>` 与 `dashenlin_ppt_kit.py audit-pptx <pptx> --rebuilt-slides <spec>`（验证全稿 `buChar == 0`、无旧口径/禁用词、页眉一致、字体 `PingFang SC` `0 violations`）及 `pptx_delivery_check.py`。
   - 生成单页 PNG（SVG 走 `preview-lane.sh`，PPTX 走单页拆出 + `qlmanage -t -s 1920`）发用户确认。完成条件：门禁 `0 violations`，无重叠/截断/意外换行。
4. **确认、归档与交付。** 用户确认单页后进入下一页；整稿定稿后记录源稿与归档版 SHA-256、口径与改动清单至本地归档说明（合并/发布按 `PLAYBOOK.md` 执行）。

## 按需读取

- **原生 PPTX 补丁**：[原生 PPTX 保真补丁规范](references/pptx-in-place-patch.md)（ZIP 最小替换、`.rels` 动态寻址、`/tmp` 校验与 `qlmanage` 渲染）。
- **布局与视觉**：项目工具目录 `PLAYBOOK.md`「Visual Design & Layout Craft」及 `templates/` 规范。
- **黄金案例**：[案例索引](references/golden-cases.md)（借鉴结构，数字以本轮真源为准）。
