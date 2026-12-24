// HTML → PDF: node tools/print.js [부 번호 ...] (tools/mkhtml.py 먼저 실행)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const OUT = path.join(__dirname, '..', 'pdf');
(async () => {
  const parts = process.argv.slice(2).length ? process.argv.slice(2) : ['1','2','3','4','5','6','7','8','9'];
  const b = await chromium.launch(); const pg = await b.newPage();
  for (const n of parts) {
    const h = path.join(OUT, `_part${n}.html`);
    await pg.goto('file://' + h, { waitUntil: 'load' });
    const out = path.join(OUT, `machi-no-koe_part${n}.pdf`);
    await pg.pdf({ path: out, format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: `<div style="font-size:8pt;width:100%;text-align:center;color:#666;">まちの声 第${n}部 — <span class="pageNumber"></span> / <span class="totalPages"></span></div>`,
      margin: { top: '16mm', bottom: '18mm', left: '15mm', right: '15mm' } });
    fs.unlinkSync(h); console.log(out, fs.statSync(out).size);
  }
  await b.close();
})();
