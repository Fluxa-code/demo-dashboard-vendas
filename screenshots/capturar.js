// Tira os prints do dashboard (rodar com o Streamlit no ar).
//   node screenshots/capturar.js [url]
// Requer Playwright para Node (npm i -g playwright && npx playwright install chromium).
const { chromium } = require("playwright");
const path = require("path");

const URL = process.argv[2] || "http://localhost:8501";
const ABAS = [
  { aba: "Visão geral", arquivo: "01-visao-geral.png", altura: 1330 },
  { aba: "Produtos e canais", arquivo: "02-produtos-e-canais.png", altura: 1450 },
  { aba: "Clientes e regiões", arquivo: "03-clientes-e-regioes.png", altura: 1180 },
];

(async () => {
  const browser = await chromium.launch();
  let erros = 0;
  for (const { aba, arquivo, altura } of ABAS) {
    const page = await browser.newPage({ viewport: { width: 1440, height: altura }, deviceScaleFactor: 2 });
    await page.goto(URL, { waitUntil: "networkidle" });
    await page.waitForSelector(".kpi", { timeout: 60000 });
    await page.getByRole("tab", { name: aba }).click();
    await page.waitForTimeout(3500); // tempo para os gráficos Plotly renderizarem
    const excecoes = await page.locator('[data-testid="stException"]').count();
    if (excecoes) {
      erros += excecoes;
      console.error(`ERRO: ${excecoes} exceção(ões) na aba "${aba}":`);
      console.error(await page.locator('[data-testid="stException"]').first().innerText());
    }
    await page.screenshot({ path: path.join(__dirname, arquivo) });
    console.log(`ok: ${arquivo}`);
    await page.close();
  }
  await browser.close();
  process.exit(erros ? 1 : 0);
})();
