# 需求交付清单契约

每个需求一份 JSON 清单，登记该需求的全部交付物。`scripts/validate_delivery.py` 只做本地、确定性检查；浏览器、数仓对账与外部链接另行验收。

## 形状

```json
{
  "demand_id": "demand-12345",
  "project_root": "可选，相对清单目录；默认清单目录",
  "artifacts": [
    {"id": "tech-html", "role": "technical_html", "path": "05_delivery/demand-12345-...-technical.html"},
    {"id": "biz-html",  "role": "business_html",  "path": "05_delivery/demand-12345-...-business.html"},
    {"id": "tech-md",   "role": "technical_md",   "path": "05_delivery/md/demand-12345-...-technical.md"},
    {"id": "biz-md",    "role": "business_md",    "path": "05_delivery/md/demand-12345-...-business.md"},
    {"id": "detail",    "role": "attachment",     "path": "04_outputs/tables/demand-12345-....xlsx", "required": true}
  ]
}
```

- `role`：`technical_html`、`business_html`、`technical_md`、`business_md` 各恰好一件；`attachment`、`evidence`、`review` 数量不限。
- `required` 默认 `true`；`demand_id` 可逐项写，必须等于根值。
- `path` 相对 `project_root` 或绝对路径。仓库入口软链接指向数据湖实体时，登记软链接路径。

## 运行

```bash
python3 scripts/validate_delivery.py --manifest <清单.json>
```

退出码：`0` 通过，`1` 校验失败，`2` 清单不可读或形状错误（`status=error`，`errors[0].code=schema`）。输出 JSON 含 `status`、`errors`、`checks`、`external_links_unverified`、`fragments_unverified`。

## 检查范围

| 检查 | 失败码 |
|---|---|
| 四个核心角色各一件；ID、路径唯一；需求号一致 | `role_count` `duplicate_id` `duplicate_path` `demand_id_mismatch` |
| 路径存在、软链接未断、为文件 | `missing_path` `broken_symlink` `not_a_file` |
| 两份 HTML 标题非空且互不相同；HTML 与 MD 正文含需求号 | `empty_title` `title_not_distinct` `demand_id_missing` |
| 本地链接可达，锚点存在；拒绝 `javascript:`；页面链到未登记文件 | `broken_link` `missing_fragment` `javascript_link` `unsupported_link` `unregistered_link` |
| 技术页与汇报页互相有链接 | `missing_peer_link` |
| 每个必交物经两页（并集）可达 | `unreachable_artifact` |

链接按页面可见路径目录解析，不按软链接目标目录；匹配登记路径或其 realpath。`http`、`https`、`ftp` 不联网，只列入 `external_links_unverified`；非 HTML 目标的锚点列入 `fragments_unverified`。

## 边界

通过只说明清单、文件与本地链接一致。不证明浏览器渲染、数仓主键对账、数字口径或受众认可；这些仍按入口 `SKILL.md` 的验收逐项记录。
