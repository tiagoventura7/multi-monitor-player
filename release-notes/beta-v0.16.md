## Novidades da Beta V0.16

**Outputs**
- **Gravar um output sem ecrã já não sai a preto**: no motor de 2 decks a gravação usa sempre a imagem do compositor (com ou sem PiPs) — countdown, test pattern, opacidade e keying incluídos.
- **Checkbox à esquerda de «Gravar»**: marcada começa logo a gravar (com as últimas definições, sem janela); desmarcada pára. Acompanha a gravação iniciada pela janela, por triggers ou pela API.
- Um erro pontual do compositor já não marca o motor como falhado; fica registado no log com o sítio onde aconteceu.

**Triggers**
- **Alvo**: além dos outputs, cada **PiP** de cada output («Output 1 · PiP 2»). Parar, reproduzir, pausa, silenciar e volume atuam só nessa camada. Novas ações **PiP: reproduzir item nº** e **PiP: parar**.
- **Ações do countdown**: iniciar, pausa, repor, definir tempo (mm:ss ou segundos) e somar / tirar tempo (+1:00, -30).

**Countdown**
- **No fim**: posição X / Y (%) e tamanho (%) para o texto, o logo e o vídeo.
- **Mensagens de texto** (novo nome): posição X / Y (%) e tamanho (%) para cada uma.
- **Temas do plugin Countdown Arena** (build v5.38.214): os temas passam a ser as **24 cenas** do plugin para o Resolume — Néon, Néon rosa, Painel de aeroporto (split-flap), Metal líquido, Partículas, Minimalista, Synthwave, Cinema, Aurora, Painel LED, Gala dourada, Festa, Natal, Bengala de Natal, Noite de neve, Passagem de ano, Champanhe, Disco, Keynote, Anel de progresso, Lançamento tech, Gradiente, Luz clara e Geométrico — desenhadas com os mesmos shaders (fundos animados, estilos dos números, transições dos dígitos, brilho, anel / barra e efeitos ao chegar a zero: fogo de artifício, confetti, flash…). Mantém-se o tema **Clássico**; os outros 9 temas antigos foram substituídos (shows antigos passam para a cena mais parecida).
- Nas cenas: o nome da contagem fica por cima, as mensagens por baixo dos números (ou na posição X / Y escolhida), o texto e o logo do fim aparecem no lugar dos números com o efeito da cena; «Tensão aos N segundos» liga a tensão do plugin (cor quente, pulso, aumento e tremor nos últimos 10 s); «Permitir contagem negativa» mostra o tempo extra (+0:12). `{ano}` num texto = o ano em que chega a zero (FELIZ {ano}!).
- O quadro «Posição e tamanho» mostra a cena ao vivo. Precisa de OpenGL 3.3; sem ele volta ao desenho clássico.

## What's new in Beta V0.16

**Outputs**
- **Recording an output without a screen no longer comes out black**: on the 2-deck engine recording always uses the compositor's picture (with or without PiPs) — countdown, test pattern, opacity and keying included.
- **Checkbox left of «Record»**: ticked starts recording at once (last settings, no dialog); unticked stops. It follows recordings started from the dialog, triggers or the API.
- A one-off compositor error no longer marks the engine as failed; it is logged with where it happened.

**Triggers**
- **Target**: besides the outputs, each output's **PiP** («Output 1 · PiP 2»). Stop, play, pause, mute and volume act on that layer only. New actions **PiP: play item no.** and **PiP: stop**.
- **Countdown actions**: start, pause, reset, set time (mm:ss or seconds) and add / take time (+1:00, -30).

**Countdown**
- **At the end**: X / Y position (%) and size (%) for the text, the logo and the video.
- **Text messages** (new name): X / Y position (%) and size (%) for each one.
- **Countdown Arena plugin themes** (build v5.38.214): the themes are now the plugin's **24 scenes** for Resolume — Neon, Pink neon, Split-flap board, Liquid metal, Particles, Minimal, Synthwave, Cinema, Aurora, LED board, Gold gala, Party, Christmas, Candy cane, Snowy night, New Year's Eve, Champagne, Disco, Keynote, Progress ring, Tech launch, Gradient flow, Clean light and Geometric — drawn with the same shaders (animated backgrounds, number styles, digit transitions, glow, ring / bar and zero effects: fireworks, confetti, flash…). The **Classic** theme stays; the 9 other old themes were replaced (old shows move to the closest scene).
- In the scenes: the countdown's name goes above, the messages below the numbers (or at the chosen X / Y), the end text and logo replace the numbers with the scene's effect; «Tension at N seconds» turns on the plugin's tension (warm colour, pulse, enlarge and shake in the last 10 s); «Allow negative count» shows the extra time (+0:12). `{ano}` in a text = the year zero falls in (HAPPY {ano}!).
- The «Position and size» frame shows the scene live. Needs OpenGL 3.3; without it the classic drawing is used.
