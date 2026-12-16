// node tools/html2pdf.js <htmlDir> <outDir> [01 02 ...]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [htmlDir, outDir, ...ss] = process.argv.slice(2);
  const seasons = ss.length ? ss : Array.from({length: 11}, (_, i) => String(i + 1).padStart(2, '0'));
  const b = await chromium.launch();
  for (const s of seasons) {
    const pg = await b.newPage();
    await pg.goto('file://' + htmlDir + '/S' + s + '.html');
    const out = outDir + '/Season' + s + '.pdf';
    await pg.pdf({ path: out, format: 'A4', printBackground: true, displayHeaderFooter: true,
      headerTemplate: '<span></span>',
      footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#888"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
      margin: { top: '18mm', bottom: '18mm', left: '15mm', right: '15mm' } });
    console.log(out, Math.round(fs.statSync(out).size / 1024) + 'KB');
    await pg.close();
  }
  await b.close();
})();
