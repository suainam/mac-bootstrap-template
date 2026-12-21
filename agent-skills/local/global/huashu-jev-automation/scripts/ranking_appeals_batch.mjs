#!/usr/bin/env node
/**
 * 排行榜驳回记录批量申诉提交（tech-committee.dslyy.com）
 * 
 * 用法:
 *   node ranking_appeals_batch.mjs <tabId>
 * 
 * 功能:
 *   1. 打开「我的积分申请记录」抽屉（div.my-rank-link 触发器）
 *   2. 状态可选过滤至「已驳回」（全部状态下申诉按钮也可见）
 *   3. 逐条靠标题关键词匹配，点申诉按钮，注入申诉原因，提交
 *   4. 回读 toast 回执（「申诉已提交，该申请已重新进入审核」）
 * 
 * 核心陷阱防护:
 *   - 触发器用 div.my-rank-link（文本「积分申请记录 N审核中 M」）；
 *     切勿点 div.spec-drawer-title（隐藏，宽高 0）
 *   - 申诉弹窗选择器必须 .appeal-dialog；宽泛 .el-dialog 匹配到抽屉
 *   - 提交按钮文本是「提交申诉」，不是「提交」/「确定」
 *   - huashu-chrome 返回 {text:"<JSON>"} 需 JSON.parse(resp.text)
 * 
 * 申诉配置:
 *   修改下方 APPEALS 数组（keywords 用于匹配卡片，reason 注入 textarea）
 */

import fs from 'fs';
import { getHuashuClient } from './huashu_driver.mjs';

const APPEALS = [
  {
    keywords: ['Story列宽固定', '标题截断', '测试工作台设计用例列表'],
    reason: [
      '申请按列表可读性优化复审：Story 列宜自适应宽度并自动换行，使完整标题直接显示在列表中。',
      '',
      '鼠标悬停可查看完整标题，这一点已确认。问题在于列表比对场景：多条 Story 标题前缀相同，区分信息位于末尾，截断后列表中各行显示一致。测试人员需逐行悬停才能区分，选错 Story 的概率随之上升；操作记录一旦关联到错误 Story，IT One 按 Story 统计的测试进度也会失准。',
      '',
      '建议：Story 列随可用宽度自适应，单行放不下时自动换行。验收方式：选取多条前缀相同、仅后缀不同的长标题，在常用窗口宽度下无需悬停即可区分。'
    ].join('\n')
  },
  {
    keywords: ['匿名签发', 'OSS预签名', '对象键可控'],
    reason: [
      '申请复审：本问题的漏洞点是预签名凭证签发接口，与已发放的 2421（匿名文件上传）、2292（匿名读取周报附件直链）根因和修复点不同，并已在生产环境复验命中。',
      '',
      '复验结果：测试与生产环境均可匿名 POST 获取有效预签名 URL（返回 code 20000）。对象键由客户端指定，含 `../` 的路径原样反射进签名。签名与 key 绑定，篡改 key 返回 403；对已存在对象的下载测试均返回 404，本次未读取到实际文件内容。',
      '',
      '2421/2292 修复的是数据读写接口的认证，本问题需在签发接口增加会话鉴权，并由服务端固定或白名单校验对象键。原申报标注「生产待验证」，现补充生产复验结果。'
    ].join('\n')
  },
  {
    keywords: ['Permissive CORS', '任意Origin反射', 'Access-Control-Allow-Origin'],
    reason: [
      '申请复审：本问题位于 API 响应的动态 Origin 反射，与已发放 2621 中的 Django 配置 `CORS_ORIGIN_ALLOW_ALL=True` 修复点不同，并已在生产环境复验命中。',
      '',
      '复验结果：测试与生产环境的 API 路径（如 `/api/api/user/info/`）对任意 Origin（含 `null`）原样回显 `Access-Control-Allow-Origin`，同时返回 `Access-Control-Allow-Credentials: true`；接口返回 401 时该响应头依然存在。根路径未出现该头。',
      '',
      '2621 关闭 Django 的全放行配置后，如果反射逻辑仍在网关或中间件层，问题依然存在，需要单独改为 Origin 白名单校验。原申报标注「生产待验证」，现补充生产复验结果。'
    ].join('\n')
  }
];

const LOG = '/tmp/ranking_appeals_batch.log';

function P(r) {
  if (!r) return null;
  const x = r.text ?? r.result ?? r;
  if (typeof x === 'string') {
    try {
      return JSON.parse(x);
    } catch {
      return x;
    }
  }
  return x;
}

const client = await getHuashuClient();
const tabId = parseInt(process.argv[2]) || 713210769;
fs.writeFileSync(LOG, '');
function log(s) { fs.appendFileSync(LOG, s + '\n'); console.log(s); }

try {
  // 0. 打开抽屉（触发器必须是 div.my-rank-link）
  log('打开抽屉...');
  await client.call('eval', {
    expr: `(function(){
      const t = document.querySelector('div.my-rank-link');
      if(!t || !t.offsetParent) return {error:'trigger not visible'};
      t.click();
      return {clicked:true};
    })()`
  }, { tabId });
  await new Promise(r => setTimeout(r, 1200));

  let success = 0;
  for (const { keywords, reason } of APPEALS) {
    log(`\n===== ${keywords[0]} =====`);

    // 1. 点申诉按钮（靠卡片文本关键词匹配）
    const rClick = await client.call('eval', {
      expr: `(function(){
        const kws = ${JSON.stringify(keywords)};
        const cards = Array.from(document.querySelectorAll('tr,[class*="card"],[class*="record"]'));
        for(const c of cards){
          const txt = c.textContent;
          if(!kws.some(k => txt.includes(k))) continue;
          const btn = Array.from(c.querySelectorAll('button,a')).find(b => b.textContent.trim()==='申诉');
          if(!btn || btn.disabled) return {error:'btn unavailable'};
          btn.click();
          return {clicked:true};
        }
        return {error:'no match'};
      })()`
    }, { tabId });
    log('点申诉: ' + JSON.stringify(P(rClick)));
    if (P(rClick)?.error) continue;

    await new Promise(r => setTimeout(r, 1200));

    // 2. 注入申诉原因（强断言申诉弹窗 .appeal-dialog）
    const rSubmit = await client.call('eval', {
      expr: `(function(){
        const reason = ${JSON.stringify(reason)};
        const dlg = document.querySelector('div.appeal-dialog');
        if(!dlg || !dlg.offsetParent) return {error:'no dialog'};
        const title = dlg.querySelector('.el-dialog__title');
        if(title?.textContent !== '申诉申请') return {error:'title mismatch'};
        const ta = dlg.querySelector('textarea.el-textarea__inner');
        if(!ta) return {error:'no textarea'};
        
        // 原生 setter 注入
        Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(ta, reason);
        ta.dispatchEvent(new Event('input',{bubbles:true}));
        ta.dispatchEvent(new Event('change',{bubbles:true}));
        
        // 回读校验
        if(ta.value.length !== reason.length) return {error:'inject failed',got:ta.value.length};
        
        // 提交按钮文本「提交申诉」
        const sb = Array.from(dlg.querySelectorAll('button')).find(b => b.textContent.trim()==='提交申诉');
        if(!sb || sb.disabled) return {error:'submit disabled'};
        sb.click();
        return {submitted:true,len:ta.value.length};
      })()`
    }, { tabId });
    log('提交: ' + JSON.stringify(P(rSubmit)));
    if (P(rSubmit)?.error) continue;

    await new Promise(r => setTimeout(r, 2500));

    // 3. 验证：弹窗关闭 + toast 回执
    const rVerify = await client.call('eval', {
      expr: `(function(){
        const dlg = document.querySelector('div.appeal-dialog');
        const msgs = Array.from(document.querySelectorAll('.el-message__content')).map(x => x.textContent);
        return {dialogOpen: !!(dlg && dlg.offsetParent), msgs};
      })()`
    }, { tabId });
    log('验证: ' + JSON.stringify(P(rVerify)));
    if (P(rVerify)?.msgs?.some(m => m.includes('申诉已提交'))) success++;
  }

  log(`\n===== 完成 ${success}/${APPEALS.length} =====`);

} catch (err) {
  log('FATAL: ' + err.message);
} finally {
  client.close();
}
