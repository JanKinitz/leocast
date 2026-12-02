// Test: Verhalten bei Netz-Abbruch mitten in der Folge
import { chromium } from "playwright";
const base = "http://127.0.0.1:3000";
const scenario = process.argv[2];
const browser = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] });
const context = await browser.newContext({ viewport: { width: 412, height: 780 }, isMobile: true, hasTouch: true });
const page = await context.newPage();
page.on("pageerror", (e) => console.log("pageerror:", e.message));
const t0 = Date.now();
const ts = () => `[${Math.round((Date.now() - t0) / 1000)}s]`;
let blockMedia = false;
if (scenario === "C") {
  await page.route(/audiorella/, async (route) => {
    const req = route.request();
    if (req.resourceType() === "fetch") return route.abort(); // kein Vorladen
    if (req.resourceType() !== "media") return route.continue();
    if (blockMedia) return route.abort("internetdisconnected");
    // Nur kleine Häppchen ausliefern, damit der Player immer wieder nachladen muss
    const m = /bytes=(\d+)-/.exec(req.headers()["range"] || "");
    const start = m ? Number(m[1]) : 0;
    const end = start + 400000 - 1;
    try {
      const res = await route.fetch({ headers: { ...req.headers(), range: `bytes=${start}-${end}` } });
      const body = await res.body();
      const total = (/\/(\d+)/.exec(res.headers()["content-range"] || "") || [])[1];
      await route.fulfill({
        status: 206,
        body,
        headers: {
          "content-type": "audio/mpeg",
          "accept-ranges": "bytes",
          "content-range": `bytes ${start}-${start + body.length - 1}/${total}`,
          "access-control-allow-origin": "*",
        },
      });
    } catch {
      route.abort().catch(() => {});
    }
  });
}
if (scenario === "B") {
  // Vorladen verhindern: Abrufe der App selbst (fetch) zum Podcast-Server abbrechen, Player-Abrufe durchlassen
  await page.route(/audiorella/, (route) => (route.request().resourceType() === "fetch" ? route.abort() : route.continue()));
}
const pos = async () => Number(await page.locator('[aria-label="Stelle in der Folge"]').first().inputValue().catch(() => "-1"));
const logs = async () => page.evaluate(() => JSON.parse(localStorage.getItem("leocast:log") || "[]").reverse().map((e) => `${e.time} ${e.level} ${e.text}`));
let seen = 0;
const dump = async () => {
  const l = await logs();
  for (const x of l.slice(seen)) console.log("   LOG", x);
  seen = l.length;
};
await page.goto(`${base}/`, { waitUntil: "load" });
await page.evaluate(() => localStorage.clear());
await page.waitForTimeout(3000);
for (let i = 0; i < 3; i++) {
  try {
    await page.goto(`${base}/sendung/${scenario === "B" ? "bleib-entspannt" : "laluna"}`, { waitUntil: "load" });
    break;
  } catch (e) {
    console.log("goto:", e.message.split("\n")[0]);
    await page.waitForTimeout(3000);
  }
}
await page.waitForTimeout(8000);
await page.locator(".tile").first().click();
for (let i = 0; i < 9; i++) {
  await page.waitForTimeout(5000);
  console.log(ts(), "Position", await pos());
  await dump();
}
console.log(ts(), "=== Netz AUS");
if (scenario === "C") blockMedia = true;
else await context.setOffline(true);
let blockMedia = false;
if (scenario === "C") {
  await page.route(/audiorella/, async (route) => {
    const req = route.request();
    if (req.resourceType() === "fetch") return route.abort(); // kein Vorladen
    if (req.resourceType() !== "media") return route.continue();
    if (blockMedia) return route.abort("internetdisconnected");
    // Nur kleine Häppchen ausliefern, damit der Player immer wieder nachladen muss
    const m = /bytes=(\d+)-/.exec(req.headers()["range"] || "");
    const start = m ? Number(m[1]) : 0;
    const end = start + 400000 - 1;
    try {
      const res = await route.fetch({ headers: { ...req.headers(), range: `bytes=${start}-${end}` } });
      const body = await res.body();
      const total = (/\/(\d+)/.exec(res.headers()["content-range"] || "") || [])[1];
      await route.fulfill({
        status: 206,
        body,
        headers: {
          "content-type": "audio/mpeg",
          "accept-ranges": "bytes",
          "content-range": `bytes ${start}-${start + body.length - 1}/${total}`,
          "access-control-allow-origin": "*",
        },
      });
    } catch {
      route.abort().catch(() => {});
    }
  });
}
if (scenario === "B") {
  // In noch nicht geladenen Bereich springen, damit der Player wirklich Daten braucht
  for (let i = 0; i < 25; i++) await page.locator('[aria-label="30 Sekunden vor"]').first().click().catch(() => {});
}
for (let i = 0; i < (scenario === "C" ? 12 : 10); i++) {
  await page.waitForTimeout(6000);
  console.log(ts(), "Position", await pos());
  await dump();
}
console.log(ts(), "=== Netz AN");
if (scenario === "C") blockMedia = false;
else await context.setOffline(false);
for (let i = 0; i < 12; i++) {
  await page.waitForTimeout(5000);
  console.log(ts(), "Position", await pos());
  await dump();
}
await page.screenshot({ path: `test-${scenario}.png` });
await browser.close();
