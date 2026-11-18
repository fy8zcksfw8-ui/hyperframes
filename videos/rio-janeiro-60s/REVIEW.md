# Revisão — "A história do Rio de Janeiro em 60 segundos"

Vertical 1080×1920, 30 fps, 75 s, 10 cenas (`compositions/s1.html` … `s10.html`) + overlays
de legendas (`captions.html`), títulos (`titles.html`) e flashes de transição (`fx.html`).

## Decisões criativas

- **Visual em ilustração vetorial animada (estilo cartoon), não 3D Pixar.** Sem login HeyGen
  nem gerador de vídeo 3D nesta sessão, os personagens (navegador, tupinambás, Estácio de Sá,
  Dom João com a coxinha de frango, a carioca de chinelo) são SVG animados com GSAP, com
  paleta golden hour, gradientes de luz e câmera sempre em movimento (drone, travelling, zoom).
- **Roteiro seguido cena a cena** com os textos de tela pedidos. Não foram propostas
  storylines alternativas porque o roteiro veio pronto.
- **Anacronismo evitado:** o Cristo não aparece no Corcovado das cenas de 1502–1889.
- **Transições "mágicas":** neblina sobe e vira 1502; a areia vira vila (time-lapse); a
  tempestade de Napoleão se abre no céu dourado do Rio; a coroa vira bandeira do Império e
  depois da República; mergulho na baía até o baú; corte seco para preto.
- **Narração:** voz masculina pt-BR local (Kokoro `pm_alex`, 1,15×; gancho final em 1,0×).
- **Trilha e efeitos sintetizados** em `tools/audio.py`: samba suave → orquestra épica →
  pulso de suspense, mais ondas, rangido de caravela, sinos, canhões, trovões, multidão,
  fogos, whooshes e brilho mágico nas transições.

## O que foi medido e o que só foi olhado

- `hyperframes check`: 0 erros (lint, runtime, layout, motion, áudio).
- **Mix medido (EBU R128) por cena** com stems simulados (voz × trilha+efeitos): a narração
  fica de 6 a 10 LU acima do fundo. A primeira versão tinha efeitos mais altos que a voz;
  a trilha agora passa por um AGC suave em `tools/audio.py` e os efeitos foram baixados.
- Bugs de pivô SVG corrigidos depois de inspecionar frames do MP4: a boca do tupinambá
  aparecia como ponto no mar (cena 3) e o sino saía da torre (cena 4).
- Cerca de 45 frames inspecionados, com todas as cenas no início, meio e clímax.
- **Não ouvido:** narração, trilha e efeitos foram gerados e posicionados, mas ninguém os
  escutou. A pronúncia dos números (ex.: "1502") depende do fonemizador pt-BR.
- **Sincronia das legendas estimada:** a transcrição Whisper não baixou (sem acesso ao
  Hugging Face). Os tempos de cada palavra saem das pausas reais do áudio + peso silábico
  (`tools/words.py`), com desvio possível de ~0,2 s dentro de uma frase.

## Ponto mais fraco

- Cena 3 (tupinambás espiando): os personagens são pequenos e atuam pouco.
- O Cristo da cena 1 é bem simples no close extremo.
- Com mais tempo, ou com HeyGen/gerador 3D: planos 3D reais por cena, voz humana e trilha de
  catálogo.

## Avisos mantidos de propósito

- `contrast_aa_failure` nos títulos amarelos: o texto tem contorno preto de 14 px, que o
  medidor não considera.
- `line_unread` no contador de anos 1822→1889: é um rolo tipo caça-níquel, só o ano final
  precisa ser lido.
- `text_below_floor` em "1565" no marco e "BONDE" no bonde: são detalhes de cenário.
- `outside_safe_zone` de "BRASÍLIA": acontece só durante o pan de câmera.

## Como regenerar

```bash
python3 tools/audio.py           # trilha + efeitos → assets/audio
python3 tools/words.py           # tempos das palavras → assets/captions.json
python3 tools/build_overlays.py  # legendas, títulos e flashes
```
