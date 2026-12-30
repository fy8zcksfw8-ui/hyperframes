// Ilustrações em SVG feitas para o exemplo (nenhuma foto de terceiros).
(function () {
  const cores = {
    rosa: ["#F4A9BE", "#E27C9B", "#7A2140"],
    coral: ["#FF8A66", "#EE6240", "#7D2413"],
    amarelo: ["#FFCB45", "#F2AC1B", "#8A4B0B"],
    branco: ["#FFF6EE", "#F1DCD2", "#E0A33A"],
    vinho: ["#A93A5E", "#822846", "#F4A9BE"],
  };
  const g = (x, y, s, r, c) =>
    `<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})">${c}</g>`;
  const roda = (n, d, cor, extra = 0) =>
    Array.from(
      { length: n },
      (_, i) => `<path d="${d}" fill="${cor}" transform="rotate(${(360 / n) * i + extra})"/>`,
    ).join("");
  const flor = {
    gerbera: ([a, b, m]) =>
      roda(16, "M0 0C-11 -18 -10 -46 0 -52C10 -46 11 -18 0 0Z", b, 11) +
      roda(16, "M0 0C-9 -16 -9 -38 0 -44C9 -38 9 -16 0 0Z", a) +
      `<circle r="13" fill="${m}"/><circle r="6.5" fill="${b}"/>`,
    ipe: ([a, b, m]) =>
      roda(
        5,
        "M0 0C-34 -14 -36 -48 -14 -51C-7 -52 -3 -47 0 -43C3 -47 7 -52 14 -51C36 -48 34 -14 0 0Z",
        a,
      ) +
      roda(5, "M0 -6C-5 -16 -4 -28 0 -34C4 -28 5 -16 0 -6Z", b) +
      `<circle r="7" fill="${m}"/>`,
    rosa: ([a, b, m]) =>
      roda(6, "M0 0C-34 -8 -34 -42 0 -48C34 -42 34 -8 0 0Z", b) +
      roda(5, "M0 0C-24 -6 -25 -31 0 -35C25 -31 24 -6 0 0Z", a, 20) +
      `<path d="M-13 2A13 13 0 1 1 9 10M-6 1A6 6 0 1 1 5 4" fill="none" stroke="${m}" stroke-width="3" stroke-linecap="round" opacity=".55"/>`,
  };
  const ramo = (cor, n = 6) => {
    let s = `<path d="M0 0C5 -50 -5 -100 0 -${n * 24}" stroke="${cor}" stroke-width="4" fill="none"/>`;
    for (let i = 1; i <= n; i++) {
      const w = 21 - i * 1.5;
      s += [-1, 1]
        .map(
          (l) =>
            `<ellipse cx="${l * (w + 1)}" cy="${-i * 23}" rx="${w}" ry="${w * 0.62}" fill="${cor}" transform="rotate(${l * -28} 0 ${-i * 23})"/>`,
        )
        .join("");
    }
    return s;
  };
  const folha = (cor) =>
    `<path d="M0 0C-34 -34 -30 -92 0 -128C30 -92 34 -34 0 0Z" fill="${cor}"/><path d="M0 -4V-112" stroke="#0E2E22" stroke-opacity=".25" stroke-width="3"/>`;
  const laco = (cor) =>
    `<path d="M-6 204L-26 246L-12 242L2 208ZM6 204L26 246L12 242L-2 208Z" fill="${cor}"/><path d="M0 200C-16 178 -52 176 -50 200C-52 224 -16 222 0 200C16 222 52 224 50 200C52 176 16 178 0 200Z" fill="${cor}"/><circle cy="200" r="10" fill="#0E2E22"/>`;
  const papel = (a, b) =>
    `<path d="M-128 20C-60 -14 60 -14 128 20L34 250H-34Z" fill="${a}"/><path d="M-128 20C-70 62 -8 78 22 250H-34Z" fill="${b}"/>` +
    laco("#2F6B4F");
  const buques = {
    ipe: () =>
      g(-60, 10, 1.05, -38, ramo("#4F8A67")) +
      g(66, 6, 1.05, 36, ramo("#4F8A67")) +
      g(0, -30, 1.1, 2, ramo("#6BA37F")) +
      g(-104, 10, 0.95, -62, folha("#2F6B4F")) +
      g(104, 10, 0.95, 62, folha("#2F6B4F")) +
      papel("#F7D3DD", "#EDB9C8") +
      g(-78, -34, 1.02, 0, flor.ipe(cores.amarelo)) +
      g(76, -40, 1, 24, flor.ipe(cores.amarelo)) +
      g(0, -98, 1.05, 10, flor.ipe(cores.amarelo)) +
      g(-46, -104, 0.62, 0, flor.gerbera(cores.branco)) +
      g(58, -108, 0.6, 0, flor.gerbera(cores.branco)) +
      g(0, -16, 1.18, 40, flor.ipe(cores.amarelo)),
    jardim: () =>
      g(-50, 0, 1.12, -30, ramo("#6BA37F")) +
      g(56, 0, 1.12, 32, ramo("#6BA37F")) +
      g(8, -40, 1.15, 4, ramo("#4F8A67", 7)) +
      g(-110, 14, 1, -58, folha("#4F8A67")) +
      g(110, 14, 1, 58, folha("#4F8A67")) +
      papel("#FFF1DF", "#F3DCC0") +
      g(-86, -26, 1.02, 0, flor.rosa(cores.rosa)) +
      g(84, -28, 1.05, 30, flor.gerbera(cores.coral)) +
      g(-40, -106, 0.98, 12, flor.gerbera(cores.rosa)) +
      g(48, -110, 0.92, 0, flor.rosa(cores.vinho)) +
      g(4, -28, 1.22, 0, flor.rosa(cores.coral)) +
      g(8, -160, 0.62, 0, flor.ipe(cores.amarelo)),
    branco: () =>
      g(-60, 6, 1.1, -34, ramo("#4F8A67")) +
      g(60, 6, 1.1, 34, ramo("#4F8A67")) +
      g(0, -40, 1.12, 0, ramo("#6BA37F")) +
      g(-100, 14, 0.95, -66, folha("#2F6B4F")) +
      g(100, 14, 0.95, 66, folha("#2F6B4F")) +
      papel("#CFE3D2", "#B4D1BB") +
      g(-76, -34, 1.05, 0, flor.gerbera(cores.branco)) +
      g(78, -34, 1.05, 12, flor.gerbera(cores.branco)) +
      g(0, -104, 1.05, 6, flor.gerbera(cores.branco)) +
      g(0, -20, 1.1, 0, flor.rosa(cores.branco)) +
      g(-50, -112, 0.5, 0, flor.ipe(cores.amarelo)) +
      g(56, -104, 0.5, 0, flor.ipe(cores.amarelo)),
    vinho: () =>
      g(-60, 6, 1.1, -36, ramo("#2F6B4F")) +
      g(60, 6, 1.1, 36, ramo("#2F6B4F")) +
      g(0, -40, 1.12, 0, ramo("#4F8A67")) +
      g(-104, 14, 0.95, -60, folha("#2F6B4F")) +
      g(104, 14, 0.95, 60, folha("#2F6B4F")) +
      papel("#FFD9A8", "#F5BF7F") +
      g(-78, -30, 1.05, 0, flor.rosa(cores.vinho)) +
      g(78, -34, 1.05, 40, flor.rosa(cores.vinho)) +
      g(0, -102, 1.05, 20, flor.rosa(cores.vinho)) +
      g(0, -20, 1.15, 0, flor.gerbera(cores.rosa)) +
      g(-52, -106, 0.55, 0, flor.gerbera(cores.coral)) +
      g(56, -110, 0.55, 0, flor.gerbera(cores.coral)),
  };
  document.querySelectorAll("[data-buque]").forEach((el) => {
    el.innerHTML = `<svg viewBox="-226 -262 452 540" role="img" aria-label="${el.dataset.alt || "Buquê ilustrado"}">${buques[el.dataset.buque]()}</svg>`;
  });
  document.querySelectorAll("[data-flor]").forEach((el) => {
    el.innerHTML = `<svg viewBox="-54 -54 108 108" aria-hidden="true">${flor[el.dataset.flor](cores[el.dataset.cor])}</svg>`;
  });
})();
