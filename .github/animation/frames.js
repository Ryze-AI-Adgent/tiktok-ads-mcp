const { pathToFileURL } = require('node:url');
const { join } = require('node:path');
const { chromium } = require('playwright');

async function main() {
  const [html, outdir, seconds = '11'] = process.argv.slice(2);
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 640 } });
    const url = pathToFileURL(html).href;
    for (let frame = 0; frame <= Number(seconds) * 10; frame++) {
      await page.goto(`${url}#t=${(frame / 10).toFixed(1)}`);
      await page.reload();
      await page.screenshot({ path: join(outdir, `${String(frame).padStart(3, '0')}.png`) });
    }
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
