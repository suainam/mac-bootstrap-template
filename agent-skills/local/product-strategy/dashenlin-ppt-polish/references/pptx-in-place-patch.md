# 原生 PPTX 保真补丁规范

适用于「保版式、保页序、只改局部数值/文案/备注/矢量图」的已有 PPTX 微调场景。

## 1. ZIP 最小化替换（禁止 `python-pptx` 全包覆写）

- `Presentation(src).save(dst)` 会重序列化全部幻灯片与 notes 关系 XML，污染未改动页面。
- 必须以源 PPTX ZIP 为底，从 `ppt/slides/_rels/slide<N>.xml.rels` 动态解析 `Type` 结尾为 `/notesSlide` 的目标路径（不同页面对应的 `notesSlide*.xml` 编号可能不同，禁止硬编码），只替换目标 `slide*.xml` 与 `notesSlide*.xml`，其余 ZIP 成员保持原始 `ZipInfo` 与解包字节 100% 一致。

## 2. `lxml` XML 安全编辑约定

- 查找子节点统一用 `is not None` 判断，禁止使用 `or`（空标签如 `<a:solidFill/>`、`<a:srgbClr val="..."/>` 在 `lxml` 中布尔值为 `False`，用 `or` 会重复创建子节点）。
- 放宽文本框防意外换行时，只调整对应 `<a:ext cx="..."/>` 宽度并确认不越过相邻分隔线或画布右边界。
- 更新矢量图表（柱状/折线/标注）前，必须先按统一名称前缀全量清除旧图元再生成新图元，避免重复叠加。
- 删除旧文本框/图片时，禁止跨组按泛用 `TextBox N` 名称删除；必须限定在目标 `<p:grpSp>` 内或按精确文本匹配，防止误伤他栏节点或残留旧框。
- 编辑段落时检查并清除 `<a:buChar>`（替换为 `<a:buNone/>` 并移除 `marL`/`indent`），保持干净左对齐。

## 3. 原子校验与单页预览

1. 先写入 `/tmp/*.tmp`，校验与源稿相比仅目标 XML 发生变更、无旧数/禁词残留。
2. 运行文本框包围盒几何碰撞检测，断言 `overlaps == 0`。
3. 运行 `dashenlin_ppt_kit.py audit-pptx` 确认 `0 violations` 后，再 `mv` 覆盖归档版。
4. 无 LibreOffice 时，用 `python-pptx` 抽离单页临时 PPTX 并执行 `qlmanage -t -s 1920 -o /tmp/...` 生成高清 PNG 发用户确认。
