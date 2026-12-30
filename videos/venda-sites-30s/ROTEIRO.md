# Venda de sites para pequenas empresas: roteiro e narração (v1)

Vertical 1080×1920. O `index.html` é só uma prévia: fundo liso, narração e legendas. As
imagens do vídeo ainda não foram feitas.

## Roteiro

| # | Função | Narração |
|---|--------|----------|
| 1 | Gancho | Seu cliente procura no Google antes de comprar. E o que ele encontra da sua empresa? |
| 2 | Problema | Se não encontra nada, ele chama o concorrente. |
| 3 | Oferta | A gente cria o site da sua empresa: bonito, rápido e fácil de usar no celular. |
| 4 | O que vem | Com seus serviços, seu endereço e um botão que leva direto pro seu WhatsApp. |
| 5 | Tranquilidade | Você cuida do seu negócio. Do site, cuidamos nós. |
| 6 | Chamada | Mande uma mensagem e peça uma proposta, sem compromisso. |

## Suposições a confirmar

- **Oferta:** todo site inclui página de serviços, endereço e botão de WhatsApp (frase 4).
- **Manutenção:** "Do site, cuidamos nós" promete cuidar do site depois de pronto (frase 5).
- **Contato:** o cliente chega por mensagem e a proposta é gratuita (frase 6).
- **Público:** empresas locais de qualquer ramo, sem site ou com site fraco.
- **Afirmações 1 e 2:** são argumento de venda, sem pesquisa citada por trás.
- Não há nome da empresa, preço nem prazo porque não foram informados.

## Como foi feito

Mesmo método de `videos/rio-janeiro-60s` (branch `claude/rio-janeiro-video-60s-sqe5l2`): voz
sintética local Kokoro `pm_alex`, pt-BR, 1,15×, e legendas de 2 a 3 palavras no mesmo estilo.
Diferença: no Rio o tempo de cada palavra foi estimado; aqui foi medido pelo Whisper.

- `assets/narracao.mp3`: narração completa. `assets/voice/f1.wav` a `f6.wav`: frase por frase.
- `assets/legendas.srt`: legendas para subir em redes sociais ou editores.
- `assets/captions.json` e `compositions/captions.html`: legendas animadas.

Para mudar o texto ou a voz, edite `LINES` em `tools/gerar.py` e rode o comando do topo do
arquivo. Ele regrava todos os arquivos acima e o `index.html`.
