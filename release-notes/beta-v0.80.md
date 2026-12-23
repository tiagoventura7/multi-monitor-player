# Beta V0.80 (build v5.38.278)

## Português

**Ficheiros movidos ou apagados**
- Ao abrir um show com ficheiros que já não estão no sítio, a app diz quais são e oferece-se para os procurar. Escolhes a pasta e as subpastas também são vistas. Cada ficheiro encontrado volta a ficar ligado.
- Menu de contexto do item:
  - «Procurar ficheiros em falta…»: procura os ficheiros selecionados, ou todos os do show, numa pasta.
  - «Substituir ficheiro…»: escolhe outro ficheiro para o item e mantém as definições. Outros ficheiros em falta que estejam na mesma pasta também voltam a ficar ligados.

**Countdown**
- «Transparent background» funciona em todos os temas, incluindo as cenas animadas (Néon, Synthwave, Aurora…): o fundo desaparece e, num PiP ou numa camada, vê-se o que está por baixo.
- Nova opção «Image at end»: ao chegar a zero, aparece uma imagem em vez dos números e do texto. Aceita JPG, PNG com transparência, GIF animado ou WEBM. Tem posição X / Y e um slider «Size» de 0 a 100 % (percentagem da imagem). Substitui o antigo «Logo no fim».
- «Tension at N segundos» passa a «Tension».

**Miniaturas**
- As miniaturas dos vídeos (do PC e do YouTube) só se mexem quando o item está mesmo a reproduzir num output, e mostram então a imagem desse output. Parados, ficam com a miniatura fixa.

**Vistas**
- Preview/Program (Qt6): uma barra entre as janelas e os itens permite aumentar ou diminuir as janelas PREVIEW / PROGRAM. A posição fica guardada.
- Layers: os espaços estão mais pequenos. Um output configurado como «Split output» mostra os espaços a cinza, sem aceitar itens nem cliques.

**Fechar a app**
- Interface Qt6: ao fechar, os programas auxiliares que a app abriu (ffmpeg, yt-dlp…) terminam com ela e o processo termina logo, como na interface clássica.

## English

**Moved or deleted files**
- Opening a show whose files are no longer where they were, the app says which ones and offers to look for them. You pick the folder and its subfolders are searched too. Every file found is linked again.
- Item context menu:
  - «Find missing files…»: looks for the selected files, or all of the show's, in a folder.
  - «Replace file…»: picks another file for the item and keeps its settings. Other missing files in that same folder are linked again too.

**Countdown**
- «Transparent background» works in every theme, the animated scenes included (Neon, Synthwave, Aurora…): the background goes away and, in a PiP or a layer, what is under it shows.
- New «Image at end» option: on reaching zero, a picture shows instead of the numbers and the text. It takes JPG, PNG with transparency, animated GIF or WEBM. It has an X / Y position and a «Size» slider from 0 to 100 % (percentage of the picture). It replaces the old «Logo at the end».
- «Tension at N seconds» becomes «Tension».

**Thumbnails**
- Video thumbnails (from the PC and from YouTube) only move while the item really plays on an output, and then show that output's picture. Stopped, they stay still.

**Views**
- Preview/Program (Qt6): a handle between the windows and the items makes the PREVIEW / PROGRAM windows bigger or smaller. The place is kept.
- Layers: the slots are smaller. An output set as «Split output» shows its slots in grey, taking no items and no clicks.

**Closing the app**
- Qt6 interface: on closing, the helper programs the app started (ffmpeg, yt-dlp…) end with it and the process ends at once, as in the classic interface.
