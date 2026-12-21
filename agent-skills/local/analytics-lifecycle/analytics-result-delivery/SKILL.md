---
name: analytics-result-delivery
description: Deliver analytics results as the single stage-five entry. Use for technical and business HTML pairs with Markdown sources, Excel/CSV detail contract, demand-ID delivery manifest, adversarial business review, and controlled learning from delivered assets. Routes by scenario and inherits Wiki, WBS, HPM, and video publishing rules.
---

# 阶段五：结果交付

## 进入阶段

读取 [共享契约](../analytics-demand-analysis/references/ANALYSIS_CONFIRMATION_CONTRACT.md)：继承已确认范围与稳定资产身份，按六栏交付，技术事实自行查证，只确认新增业务选择。按当前任务进入本阶段，复用已有上游产物。

## 场景路由（唯一入口）

本目录是交付权威。旧 delivery、briefing、tabular 名称保留为软链接导航；各分支定义自己的完成标准。

业务报告的写法标准与对抗审查规则只维护在 `business-delivery-review`，本目录引用而不复述。写汇报版前先读它；交付前用它做对抗审查。

| 场景 | 分支 |
|---|---|
| Excel、CSV、数仓明细导出与回读 | [明细交付](branches/tabular-delivery.md) |
| 决策报告：要批准、选方案、授权执行 | `business-delivery-review` 决策模式 + [业务简报](branches/briefing/guide.md) |
| 汇报展示：述职、进度、成果通报 | `business-delivery-review` 汇报模式 + [业务简报](branches/briefing/guide.md) |
| 交付前对抗审查：逐项查事实、交付与受众表达 | [业务交付对抗审查](branches/business-review.md) |
| 从交付物提炼规则或优化工作流 | [受控学习](branches/learning.md) |

两种业务报告按「读者是否要签字」区分。技术版覆盖数据、计算、复核与限制；受众按岗位、熟悉度、决策权限和已确认反馈描述，年龄仅作背景。

## 执行步骤

### 1. 汇总已验证结论

按 [交付模板](templates/delivery_report_template.md) 写 Markdown 真源，包含背景、结论、证据与行动。事实、预测和建议执行分开；销售重分类不算增长，历史无流水不直接认定因果增量。策略比较列门店数、增量及总条目、店均量、目录与全店动销率、销占/毛占和测算金额，说明口径。

业务正文在[业务简报分支](branches/briefing/guide.md)按六问编排，写法标准读 `business-delivery-review`；技术正文按模板写清背景、结论、证据与行动。

完成标准：读者能复述为何选此方案、何时改选、证据在哪；每个决策数字可回溯，示例与实测可辨。

涉及生产节点改造的交接文档，按[交接范例](examples/golden_development_handoff.md)取 frontmatter、章节脉络与验收 SQL 结构；范例只定格式，不引入具体需求数字。

### 2. 生成默认 MD + HTML 双交付（技术版、汇报版各一份）

先更新技术 Markdown 与业务 Markdown，再分别生成两份 HTML。**汇报版开工前先读 `business-delivery-review`**，按其中决策模式或汇报模式取规则。技术版提供完整口径、计算、运行和复核入口；汇报版先给量化结论、关键证据与待决策事项，方法细节回链技术版。两页标题明确区分「技术报告」和「业务汇报」，首屏标同一需求编号，并在首屏导航和页末互链。

一份需求交付清单登记每个交付物：需求编号、稳定 ID、用途、路径、版本状态与必交属性；含需求、画像、方案/脚本、验证、两份报告真源、明细、审查和已完成复盘。两页共用清单，按阶段显示交付链接；可经另一页访问技术附件，但不得漏掉需求承诺的文件。文件系统软链接用于稳定入口指向数据湖实体，HTML 互链另行验收。复杂流程从结构化图源（如 `archify`）内嵌响应式图并保留文字步骤。

视觉层级、色阶、内嵌图与折叠细节见[融合指南](references/DELIVERY_SYNTHESIS_REFERENCE.md)；单屏重点指标最多三个。

**分别适配桌面网页与手机**。桌面宽屏让有关联的模块左右并排、消除长面板旁的空白，宽表跨整行，正文限制行长。手机使用单列阅读顺序，按容器重排图例、标签与流程图（竖排卡片），清单优先按条展示。必须保留矩阵结构时，将横向滚动限于表格容器，所有列可访问。正式 HTML 为软链接时，先生成独立 `.preview.html` 验收后再覆盖正式目标。

完成标准：四份文件可打开，数字、SVG 与口径一致，两页互链及必交附件可达；按[清单契约](references/DELIVERY_MANIFEST.md)用脚本本地检查零错误。浏览器、外部链接、数仓与经营效果另行验收并分别记录。

### 3. 生成任务所需非 Excel 附加资产

Excel 工作簿在阶段四生成，本阶段只按路径引用并回读，不在本阶段写入或重新生成。
- 桑基：读 [样式契约](references/sankey_style_contract.md) 和 [文案模板](references/sankey_wording_templates.md)，使用 `scripts/sankey_engine.py`；核验八类流向及 Ledger 守恒，图元与清单联动按样式契约验收。
- 跨年月份：读 [月份规则](references/CIRCULAR_SEASON_PARSER.md)，调用 `scripts/format_circular_months.py`。

完成标准：所选非 Excel 资产完成内容回读与视觉检查；阶段四 Excel 路径已回读，证据随报告提供。

### 4. 核验发布实体与索引

按 [质量契约](../analytics-data-execution/references/DATA_QUALITY_CHECKLIST.md) 核对数据湖实体、稳定命名及软链接；同步需求交付清单和专题 manifest 的 datasets/deliverables，使用项目索引入口刷新。清单与需求逐项核销，过期/替代版本标明状态，不将旧稿列作现行结论。配置交付链接差异、写入、调度、验收分区与最终导出，区分原库存、候选和最终建议数量。

完成标准：报告、索引、链接和实际回读文件一致，数据湖边界检查通过。

### 5. 执行已授权协同与复盘

外部回写按下表读取分支规约并回读状态；未授权项注明未执行，不阻断本地交付。交付末尾询问是否复盘，已有授权直接继承；获准后按 [复盘模板](templates/decision_postmortem_template.md) 记录决策、复用入口与已证实陷阱，挂入专题 README，保持交付口径不变。

完成标准：每项外部动作有回读证据或未执行状态；复盘状态明确。

## 协同分支

| 触发 | 读取与验收 |
|---|---|
| Wiki 发布/改写 | [发布契约](references/wiki_publishing_contract.md)：专项页面、附件预览、原行高亮改写与暂停项说明，回读页面和附件。 |
| WBS/工时 | [表格规约](references/wecom_sheet_patterns.md) 与 [门户流程](../../product-strategy/ps-portal-sync/SKILL.md)：基于真实提交及需求编号更新，核验整周工时守恒。 |
| HPM 自评 | [绩效规约](references/hpm_criteria.md)：先读在线责任书，逐项照录名称、类型、权重、档位、目标与计划；挂接证据，草稿未定项留空，核对权重 100%、突破类上限及责任书一致性。 |
| 视频汇报 | [视频流程](../../product-strategy/web-video-presentation-delivery/SKILL.md)：按所需渠道生成并验证可播放产物。 |

## 阶段验收

按共享契约 §2 的门槛附证据，并执行 §2.0 产物审查。**交付前用 `business-delivery-review` 对汇报版做对抗审查**：先判决策报告或汇报展示，再按对应规则逐条写通过或未通过，阻断项清零才交付。依次完成本地清单、内容事实、受众表达、真实浏览器和适用数据回读；逐类记录已执行/未执行，不用总分抵消事实错误或漏交。全部适用门禁通过、阻断为零才宣布完成。中文业务正文按 `humanizer-zh` 润色，保留数字、口径与证据。

HPM 需要录入或保存时，继续读取 [完整自评流程](../../product-strategy/hpm-performance-review/SKILL.md)，继承已有授权并回读保存结果。
