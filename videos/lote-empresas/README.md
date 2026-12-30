# Vídeos em lote por empresa

Gera um vídeo vertical (24 s, 1080×1920) para cada empresa de uma lista, usando o vídeo de
`../modelo-site-novo`. Nada é enviado a ninguém: os vídeos ficam só no seu computador.

## Como usar

Precisa de Node.js 22 ou mais novo, FFmpeg, Google Chrome e a pasta `videos/modelo-site-novo`.

1. Nesta pasta, copie `lista-exemplo.json` para `lista.json`.
2. Troque os dados, com um bloco por empresa:

   ```json
   [{ "nome": "Padaria Pão Fictício", "cidade": "Vila Exemplo", "ramo": "Padaria" }]
   ```

   Escreva o ramo com inicial maiúscula e no singular. Separe os blocos com vírgula, sem vírgula depois do último.
   Para mostrar o seu número no final, acrescente `"contato": "(00) 00000-0000"` a cada bloco.

3. Rode `npm run render`. Cada vídeo leva cerca de um minuto.
4. Os vídeos saem em `renders/`, com o nome `Empresa - Cidade.mp4`. O arquivo `renders/manifest.json` mostra o que deu certo ou falhou.
5. Assista a cada vídeo antes de usar, principalmente os de nomes longos.

Para testar com as três empresas fictícias: `npm run render:exemplo`.

`lista.json` e `renders/` não vão para o repositório, para não publicar dados de empresas reais.

## Cuidados

- O nome, o ramo e a cidade aparecem só na abertura. O site mostrado é sempre o da floricultura fictícia.
- A abertura diz "Ramo em Cidade". Em cidades como Rio de Janeiro, sai "em Rio de Janeiro", e não "no".
- Um campo com nome errado (por exemplo, `Nome`) interrompe o lote antes de gerar qualquer vídeo.
- Um campo que falta **não** interrompe: o vídeo sai com o texto padrão do modelo, como "Flor de Exemplo".
- Duas linhas com o mesmo nome e a mesma cidade dão erro, porque gerariam o mesmo arquivo.
- Evite `/` no nome e na cidade: a barra cria uma subpasta.
- Gere um vídeo por vez, como já vem configurado. Com três ao mesmo tempo, um dos testes falhou.
