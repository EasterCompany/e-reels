import { existsSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

/**
 * A product screenshot, taken by the browser installed on this machine.
 *
 * Playwright is not a dependency of this workflow: it ships with the agent runtime, so where it
 * lives is a fact about the machine rather than about the package. PLAYWRIGHT_MODULE names it
 * (a file path or a package specifier); a plain `playwright` import is tried next; the checkout
 * it has been run from is the last resort. The browser comes from CHROMIUM_PATH, then the usual
 * paths, and otherwise from whatever Playwright brings itself.
 */
const MODULES = [
  process.env.PLAYWRIGHT_MODULE,
  'playwright',
  '/root/easter-co-smp.github.io/node_modules/playwright/index.mjs',
].filter(Boolean);
const BROWSERS = [
  process.env.CHROMIUM_PATH,
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
  '/usr/bin/google-chrome',
].filter(Boolean);

async function loadPlaywright() {
  for (const candidate of MODULES) {
    try {
      return await import(candidate.startsWith('/') ? pathToFileURL(candidate).href : candidate);
    } catch {
      // Not this one; try the next.
    }
  }
  throw new Error('capture.mjs: Playwright was not found. Set PLAYWRIGHT_MODULE to its index.mjs'
    + ' (tried: ' + MODULES.join(', ') + '). A still can also come from a public release asset.');
}

const [source, output] = process.argv.slice(2);
if (!source || !output) throw new Error('Usage: node capture.mjs <public URL or local HTML> <output.png>');

const module = await loadPlaywright();
const executablePath = BROWSERS.find((path) => existsSync(path));
const browser = await module.chromium.launch({
  ...(executablePath ? { executablePath } : {}),
  args: ['--no-sandbox'],
});
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  await page.goto(source.startsWith('https://') ? source : pathToFileURL(resolve(source)).href);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: output, animations: 'disabled' });
} finally {
  await browser.close();
}
