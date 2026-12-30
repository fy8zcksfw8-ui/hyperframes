# Vídeos em lote por empresa

Gera um vídeo vertical curto (12,6 s, 1080×1920, sem som) para cada empresa de uma lista.
O modelo visual é **provisório**. Nada é enviado a ninguém: os vídeos ficam só no seu computador.

## Como usar

Precisa de Node.js 22 ou mais novo, FFmpeg e Google Chrome.

1. Nesta pasta, copie `lista-exemplo.json` para `lista.json`.
2. Troque os dados, com um bloco por empresa. Os três campos são texto:

   ```json
   [{ "nome": "Padaria Pão Fictício", "cidade": "Vila Exemplo", "ramo": "padaria" }]
   ```

   Escreva o ramo em minúsculas e no singular. Separe os blocos com vírgula, sem vírgula depois do último.

3. Rode `npm run render`.
4. Os vídeos saem em `renders/`, com o nome `Empresa - Cidade.mp4`. O arquivo `renders/manifest.json` mostra o que deu certo ou falhou.
5. Assista a cada vídeo antes de usar, principalmente os de nomes longos.

Para testar com as três empresas fictícias: `npm run render:exemplo`.

`lista.json` e `renders/` não vão para o repositório, para não publicar dados de empresas reais.

## Cuidados

- Um campo com nome errado (por exemplo, `Nome`) interrompe o lote antes de gerar qualquer vídeo.
- Um campo que falta **não** interrompe: o vídeo sai com o texto padrão, como "loja de exemplo".
- Duas linhas com o mesmo nome e a mesma cidade dão erro, porque gerariam o mesmo arquivo.
- Evite `/` no nome e na cidade: a barra cria uma subpasta.

## Suposições a confirmar

- O vídeo vai por mensagem, por isso termina com "Responda esta mensagem".
- Não há preço, prazo, marca nem contato de quem vende.
- O site mostrado é igual para todos os ramos e traz o aviso "Exemplo ilustrativo".

## Trocar o modelo

Outro modelo funciona com a mesma lista se o `index.html` dele declarar `nome`, `cidade` e `ramo` em `data-composition-variables`.
