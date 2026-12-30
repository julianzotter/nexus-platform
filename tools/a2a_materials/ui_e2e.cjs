// Browser E2E for the MATERIAL-BOSS chat: input -> A2A answer -> trace -> MD download -> MD upload.
// Usage: node ui_e2e.cjs <gatewayUrl> <question> <outDir>; prints one JSON report line.
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

(async () => {
  const [url, question, outDir] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ acceptDownloads: true, viewport: { width: 1280, height: 900 } });
  const consoleErrors = [];
  page.on("console", (m) => m.type() === "error" && consoleErrors.push(m.text()));
  page.on("pageerror", (e) => consoleErrors.push(String(e)));
  await page.goto(url);
  await page.getByTestId("input").fill(question);
  await page.getByTestId("send").click();
  await page.waitForSelector(".msg.boss h3", { timeout: 60000 });
  const expertSections = await page.locator(".msg.boss h3", { hasText: "-Experte" }).count();
  const traceRows = await page.getByTestId("trace-row").count();
  const mangledStates = (await page.locator(".msg.boss").innerText()).includes("TASKSTATE");
  await page.screenshot({ path: path.join(outDir, "chat.png"), fullPage: false });
  const [download] = await Promise.all([page.waitForEvent("download"), page.getByTestId("download").click()]);
  const file = path.join(outDir, download.suggestedFilename());
  await download.saveAs(file);
  const downloadStartsWithFrontMatter = fs.readFileSync(file, "utf8").startsWith("---\nschema: nexus.a2a_materials.conversation/1.0");
  await page.reload();
  await page.getByTestId("upload").setInputFiles(file);
  await page.waitForFunction(() => document.querySelectorAll(".msg").length === 2, null, { timeout: 15000 });
  const restoredMessages = await page.locator(".msg").count();
  await browser.close();
  console.log(JSON.stringify({ expertSections, traceRows, downloadStartsWithFrontMatter, restoredMessages, mangledStates, consoleErrors }));
})().catch((e) => { console.error(e); process.exit(1); });
