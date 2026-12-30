# Vídeo modelo: site novo para pequenas empresas

Vídeo vertical (1080×1920, 24 s) em português do Brasil para WhatsApp e Instagram.
Um cliente pergunta se a empresa tem site, o site abre no navegador, passa para o
celular, vira um pedido no WhatsApp e termina com o convite para contato.

## Como gerar

```bash
npm run site     # refaz as capturas de site-exemplo/ (só se mudar o site)
npm run check
npm run render   # grava renders/modelo-site-novo.mp4 (fora do git)
```

`npm run site` precisa do Playwright instalado na máquina.

## O que dá para trocar sem mexer no código

| Variável  | Onde aparece                             | Padrão          |
| --------- | ---------------------------------------- | --------------- |
| `nome`    | topo da conversa                         | Flor de Exemplo |
| `ramo`    | topo da conversa                         | Floricultura    |
| `cidade`  | topo da conversa                         | Cidade Exemplo  |
| `contato` | abaixo do botão final; vazio não aparece | vazio           |

```bash
npx hyperframes@0.10.82 render --variables '{"contato":"(00) 00000-0000"}'
```

O site mostrado continua sendo o da floricultura, qualquer que seja o ramo.

## Suposições

- A empresa Flor de Exemplo, os preços e o endereço são fictícios. O vídeo e a página avisam isso.
- `flordeexemplo.example` usa uma terminação reservada para exemplos; não é um site real.
- A marca e o número de quem vende os sites ainda não foram informados, por isso o vídeo
  termina só com "Me chame no WhatsApp".
- Cores e letras do vídeo são uma escolha provisória, sem marca definida.

## Peças usadas

`compositions/components/` tem cópias adaptadas de `browser-device-stage`,
`multi-device-splay` e `cta-close`; o topo de cada arquivo lista as mudanças.
As ilustrações foram desenhadas para este exemplo. Fontes: Bricolage Grotesque, Figtree
e Young Serif (licença OFL). Efeitos sonoros: `skills/media-use/audio/assets/sfx`
(licença de conteúdo do Pixabay).

## Revisão

- Conferido: `check` sem erros, quadros de todas as cenas e trocas, nome longo nas variáveis.
- O som foi medido, não ouvido: há seis efeitos curtos e nenhuma música.
- Avisos mantidos: a página rolando dentro das telas, os aparelhos saindo pela borda de baixo
  no final e textos fora da área segura do TikTok e do YouTube Shorts.
