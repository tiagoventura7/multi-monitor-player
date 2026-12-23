# Beta V0.84 (build v5.38.282)

## Português

**Countdown nos PiPs (as duas interfaces)**
- Interface clássica: um countdown num PiP ficava vazio (o PiP tentava abrir o endereço «countdown://» como um ficheiro). Agora mostra o countdown como um output: fundo, cenas animadas, números e «Transparent background».
- Qt6 e clássica: Play num PiP passa a pôr a contagem a andar, como no output («Iniciar a contagem ao dar Play», «Ao reproduzir: reiniciar / retomar»). Antes o countdown aparecia parado.
- Qt6: um countdown com cena animada (Neon, Synthwave…) num PiP ficava em «A aguardar sinal…». A fonte da cena não avisava quando ficava pronta. Mudar o tema ou o fundo de um countdown passa também a chegar aos PiPs.

**Triggers (as duas interfaces)**
- Programar um countdown para aparecer num PiP («PiP: reproduzir item nº») já mostra o countdown a contar, também com cenas animadas.
- Novas ações:
  - **PiP: ligar (mostrar)** e **PiP: desligar (esconder, continua a tocar)**, com o fade de entrada / saída das Definições de PiP. Escondido, o PiP também fica sem som.
  - **Countdown: fundo transparente ligado / desligado**.
  - **Countdown: tema** (pelo nome, ex.: Neon, Pink neon, Clássico), **Countdown: texto no fim** e **Countdown: resolução**.

**«Output as Input» com miniatura**
- Qt6: nas vistas de ícones, Preview/Program e Presets (e na lista com miniaturas e em Layers), o «Output as Input» mostra a imagem do output que ele mostra, atualizada 2 vezes por segundo. Antes só tinha um ícone.
- Clássica: se a fonte não estava a correr quando a miniatura apareceu (por exemplo, o output ainda não tocava), a app volta a tentar de 5 em 5 segundos, em vez de ficar sem imagem.

**Layers: «Remover» de um espaço**
- Remover de um espaço um item que estava a tocar não tinha efeito: a app volta a pôr nos espaços o que os outputs estão a tocar, e o item regressava logo. Agora fica fora desse espaço enquanto continuar a tocar ali (o item continua a tocar). Quando essa camada toca outra coisa, tudo volta ao normal.

## English

**Countdown in PiPs (both interfaces)**
- Classic interface: a countdown in a PiP stayed empty (the PiP tried to open the address «countdown://» as a file). It now shows the countdown as an output does: background, animated scenes, numbers and «Transparent background».
- Qt6 and classic: Play in a PiP now starts the count, as on an output («Start counting on Play», «On Play: restart / resume»). The countdown used to stand still.
- Qt6: a countdown with an animated scene (Neon, Synthwave…) in a PiP stayed on «Waiting for signal…». The scene's source did not say when it was ready. Changing a countdown's theme or background now also reaches the PiPs.

**Triggers (both interfaces)**
- Setting a countdown to show in a PiP («PiP: play item no.») now shows it counting, animated scenes included.
- New actions:
  - **PiP: on (show)** and **PiP: off (hide, keeps playing)**, with the fade in / out of PiP Settings. Hidden, the PiP is silent too.
  - **Countdown: transparent background on / off**.
  - **Countdown: theme** (by name, e.g. Neon, Pink neon, Classic), **Countdown: text at the end** and **Countdown: resolution**.

**«Output as Input» thumbnail**
- Qt6: in the Icons, Preview/Program and Presets views (and the list with thumbnails and Layers), «Output as Input» shows the picture of the output it shows, updated twice a second. It used to have only an icon.
- Classic: if the source was not running when the thumbnail appeared (the output was not playing yet, say), the app tries again every 5 seconds instead of staying without a picture.

**Layers: «Remove» from a slot**
- Removing from a slot an item that was playing did nothing: the app puts in the slots what the outputs play, and the item came straight back. It now stays out of that slot while it plays there (the item keeps playing). When that layer plays something else, everything is back to normal.
