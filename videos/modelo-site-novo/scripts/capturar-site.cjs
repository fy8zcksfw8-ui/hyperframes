// Fotografa site-exemplo/ em três larguras e grava em assets/. Uso: node scripts/capturar-site.cjs
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

const raiz = path.resolve(__dirname, "..");
const telas = [
  { nome: "computador", width: 1100, height: 900, escala: 2 },
  { nome: "tablet", width: 820, height: 1093, escala: 1.5 },
  { nome: "celular", width: 390, height: 844, escala: 2.5 },
];

(async () => {
  const navegador = await chromium.launch();
  for (const t of telas) {
    const pagina = await navegador.newPage({
      viewport: { width: t.width, height: t.height },
      deviceScaleFactor: t.escala,
    });
    await pagina.goto(pathToFileURL(path.join(raiz, "site-exemplo/index.html")).href);
    await pagina.evaluate(() => document.fonts.ready);
    await pagina.screenshot({
      path: path.join(raiz, `assets/site-${t.nome}.jpg`),
      type: "jpeg",
      quality: 84,
      fullPage: true,
    });
    // Posições usadas para acertar a rolagem e o toque em index.html e pedido.html.
    const caixas = await pagina.evaluate(() =>
      [...document.querySelectorAll(".vitrine, .item, .item .botao, .entrega")].map((e) => {
        const r = e.getBoundingClientRect();
        return [e.className, r.x, r.y, r.width, r.height].map((v) => (v.toFixed ? +v.toFixed(0) : v));
      }),
    );
    console.log(t.nome, await pagina.evaluate(() => document.body.scrollHeight), JSON.stringify(caixas));
  }
  await navegador.close();
})();
