## 模式 J: 排行榜驳回记录批量申诉提交 (Ranking Appeal Batch Submission)

针对企业级 AI 排行榜（如 `tech-committee.dslyy.com/#/ranking`）中「我的积分申请记录」→「已驳回」多条记录需要批量申诉的场景。

### J.1 核心挑战与定位陷阱

1. **抽屉触发器误判**：页面同时存在 `div.spec-drawer-title`（隐藏，宽高 0）与 `div.my-rank-link`（可见）。点击前者无效，只有后者才能打开 `el-drawer.apply-drawer`。
2. **弹窗选择器宽泛**：申诉弹窗必须用 `.appeal-dialog` 精准选择。用宽泛 `.el-dialog` 会命中抽屉本身（title="我的积分申请记录"），导致找不到 textarea。
3. **提交按钮文本准确性**：确认提交按钮的文本是「提交申诉」，不是「提交」或「确定」。
4. **记录缺少数字 ID**：列表卡片通常无稳定 ID 属性，需靠标题关键词匹配。

### J.2 批量提交流水线

```javascript
// 1. 打开抽屉
const trigger = document.querySelector('div.my-rank-link');
trigger.click();
await sleep(1200);

// 2. 切到「已驳回」（可选，默认「全部」也可见申诉按钮）
// 点下拉 → 选「已驳回」 → 等刷新

// 3. 逐条定位与提交
for (const { keywords, reason } of appeals) {
  // 通过卡片文本关键词找申诉按钮
  const cards = Array.from(document.querySelectorAll('[class*="card"], [class*="record"]'));
  const card = cards.find(c => keywords.some(k => c.textContent.includes(k)));
  const btn = card.querySelector('button:has-text("申诉")');
  btn.click();
  await sleep(1200);
  
  // 强断言申诉弹窗
  const dialog = document.querySelector('div.appeal-dialog');
  if (!dialog || !dialog.offsetParent) throw new Error('no appeal dialog');
  if (dialog.querySelector('.el-dialog__title').textContent !== '申诉申请') throw new Error('title mismatch');
  
  // 注入申诉原因（原生 setter + 冒泡）
  const ta = dialog.querySelector('textarea.el-textarea__inner');
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, reason);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  ta.dispatchEvent(new Event('change', {bubbles: true}));
  
  // 回读校验字数
  if (ta.value.length !== reason.length) throw new Error('inject failed');
  
  // 提交（按钮文本「提交申诉」）
  const submit = Array.from(dialog.querySelectorAll('button')).find(b => b.textContent.trim() === '提交申诉');
  submit.click();
  await sleep(2000);
  
  // 验证：弹窗关闭 + toast 回执
  if (dialog.offsetParent) throw new Error('dialog still open');
  const toast = document.querySelector('.el-message__content');
  if (!toast?.textContent.includes('申诉已提交')) throw new Error('no toast');
}
```

### J.3 huashu-chrome 返回值解构 (Bridge-Client-Specific)

huashu-chrome 扩展的 `BridgeClient` 返回值格式与其他驱动不同：

| 指令 | 返回结构 | 解构方式 |
|---|---|---|
| `eval` | `{text: "<JSON字符串>"}` | `JSON.parse(resp.text)` |
| `screenshot` | `{dataUrl: "data:image/png;base64,...", scale: 1}` | `resp.dataUrl.split(',')[1]` |
| `snapshot` | `{text: "<JSON字符串>"}` | `JSON.parse(resp.text)` |

示例：
```javascript
const result = await client.call('eval', { expr: '(function(){ return {success: true}; })()' }, { tabId });
const data = JSON.parse(result.text);  // {success: true}

const shot = await client.call('screenshot', { focus: true }, { tabId });
const base64 = shot.dataUrl.split(',')[1];
fs.writeFileSync('out.png', Buffer.from(base64, 'base64'));
```

### J.4 标准工具实现

复用模板已封装在 `scripts/ranking_appeals_batch.mjs`。每条申诉配置一个 `{keywords, reason}` 对象；脚本负责批量定位、填充与回执校验：
```bash
node ~/.agents/skills/huashu-jev-automation/scripts/ranking_appeals_batch.mjs <tabId>
```
申诉原因文本须经 `skill://claim-first` 修订，确保事实前置、条件句表述未确认判断、给出验收方式，避免防御性堆砌。
