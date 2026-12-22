---
name: cua-background-browser
description: 用 cua-driver 在后台驱动浏览器而不占用用户前台 Chrome，适用于已登录企业门户、需要持久化登录态的 Web 工作流、需要 JS 批量循环的页面自动化，以及 cua-driver 附加现有 Chrome 报 background_unavailable 或 browser_requires_setup 的排障。包含专用持久化 profile、会话绑定、已有 Chrome 登录态转移、agent-browser CDP 桥接和清理步骤。
---

# Cua Background Browser

cua-driver 自带的浏览器工具可以后台操作页面；当现有 Chrome 附加被拒绝时，用 **driver-owned 持久化隔离 profile** 解决，不启动前台接管。

## 1. 启动持久化隔离 profile

```bash
export PATH=/Users/suai/.local/bin:/opt/homebrew/bin:$PATH
cua-driver call browser_prepare \
  '{"session":"<session>","allow_launch":true,"profile":{"mode":"isolated_named","name":"<profile-name>"}}'
```

- `isolated_named` 保留 profile 和登录态，适合重复使用的企业门户；`isolated_new` 是一次性临时 profile。
- 返回后确认 `status: "ok"`、`prepared_pid` 存在、`side_effects.foregrounded_window: false`。

## 2. 绑定窗口并操作

```bash
cua-driver call list_windows '{"pid":<prepared_pid>}'
cua-driver call get_browser_state \
  '{"pid":<prepared_pid>,"window_id":<window_id>,"session":"<session>"}'
```

这次调用返回 `target_id`、`tab_id` 和 `tabs`。之后所有操作都使用同一 `session` 和这对 id：

- `browser_navigate` 打开/跳转 URL
- `browser_click` 点击 ref（后台用 `input_route:"dom_event"`）
- `browser_type` 输入文本
- `get_browser_state` 回读验证，优先 `snapshot_format:"semantic_v2"`；需要检查隐藏表单元素时用 `dom_refs_v1`

`end_session` 只结束浏览器进程，不删除命名 profile；下次用同一 `name` 重新 `browser_prepare` 即可恢复登录态。

## 3. 登录态初始化

**方式 A：页面内直接登录**。用状态快照找到账号和密码框，通过 `browser_type` 填入，再点击登录。sso.dslbuy.com 的账号密码登录 URL 参数是 `loginType=passport`，不是 `loginWay`。遇到滑块验证码或其他风控时不要盲目重试。

**方式 B：从已登录 Chrome 转移状态**。适合新 profile 触发风控、但用户日常 Chrome 已登录的场景：

1. 在已有 Chrome 上打开同源页面并保存状态（包含 cookies 和 localStorage）：

```bash
umask 077
agent-browser --session src --auto-connect tab new '<target-url>'
agent-browser --session src --auto-connect state save /tmp/auth-state.json
```

2. 读取 cua profile 的 `DevToolsActivePort` 第一行得到端口，用 agent-browser 连接同一隔离浏览器并加载状态：

```bash
PORT=$(head -n 1 "/Users/suai/Library/Application Support/CuaDriver/BrowserProfiles/<profile-name>/DevToolsActivePort")
agent-browser --session iso connect "$PORT"
agent-browser --session iso state load /tmp/auth-state.json
agent-browser --session iso open '<target-url>'
```

3. 回读页面确认已进入业务页面而不是 SSO 登录页。状态文件包含凭证，完成后删除 `/tmp/auth-state.json` 等临时文件。

## 4. 需要页面 JS 批量循环时

cua-driver 提供页面级读写，但不提供任意 JS eval。需要批量点击/断言时，**不要让 agent-browser 接管用户 Chrome**；直接连接上面那个隔离 profile 的 CDP 端口：

```bash
agent-browser --session iso connect "$PORT"
agent-browser --session iso eval '<原子脚本>'
```

循环放在宿主 shell 中，每次 `eval` 只做一个短小原子步骤，间隔约 250ms，不要页面内长 `await sleep`。这样仍然是后台隔离浏览器，不占用前台 Chrome。

## 5. 排障与清理

- `background_unavailable`：Chrome 要弹「Allow remote debugging?」才能新开 DevTools 连接时，现有 Chrome 附加会被拒绝；保持后台就改用 `isolated_named`。
- `browser_requires_setup`：Chrome 没有暴露唯一的 loopback 端点；不要反复前台重试，改用 `isolated_named`。
- `get_window_state` 可后台读取 AX 树；截图走 `get_browser_state({include_screenshot:true})`，不要与原生窗口截图混淆。
- 完成后 `cua-driver call end_session '{"session":"<session>"}'`；确认 profile 目录仍在，且没有把 cookie/状态文件写进仓库。
- `cua-driver serve --grant existing-profile` 只解决标准模式附加现有 Chrome 的 grant 门槛，不保证绕过 Chrome 自身的调试授权；隔离 profile 路径不依赖它。
