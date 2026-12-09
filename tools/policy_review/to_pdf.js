// 客戶版 HTML → A4 PDF（列印樣式）。用法：node to_pdf.js <輸入.html> <輸出.pdf>
// 自動在 ~/.npm/_npx 找一份能啟動瀏覽器的 playwright-core；環境變數 PW_CORE 可直接指定路徑。
const fs = require('fs'), path = require('path'), os = require('os');
const [html, out] = process.argv.slice(2);
if (!html || !out) { console.error('用法：node to_pdf.js <輸入.html> <輸出.pdf>'); process.exit(1); }

function candidates() {
  if (process.env.PW_CORE) return [process.env.PW_CORE];
  const root = path.join(os.homedir(), '.npm/_npx');
  return fs.existsSync(root)
    ? fs.readdirSync(root).map(d => path.join(root, d, 'node_modules/playwright-core')).filter(fs.existsSync)
    : [];
}

(async () => {
  for (const pw of candidates()) {
    let b;
    try { b = await require(pw).chromium.launch(); } catch { continue; }
    const p = await b.newPage();
    await p.goto('file://' + path.resolve(html));
    await p.emulateMedia({ media: 'print' });
    await p.pdf({ path: out, format: 'A4', printBackground: true, scale: 0.9,
      margin: { top: '10mm', bottom: '10mm', left: '8mm', right: '8mm' } });
    await b.close();
    console.log(out);
    return;
  }
  console.error('找不到能啟動的 playwright-core：跑一次 npx playwright install chromium，或設 PW_CORE');
  process.exit(1);
})();
