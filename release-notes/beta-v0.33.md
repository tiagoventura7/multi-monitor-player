# Beta V0.33 (build v5.38.231)

## Português
Testado no Windows (GTX 1060) com 2 outputs no ar (contagem e ISF) e NDI ligada, mudando de vista, de tema e de tamanho de janela e abrindo janelas enquanto tocavam. A NDI não perdeu nenhuma imagem, os outputs nunca pararam, os comandos da API responderam em 20–60 ms e não houve erros no log.

**Correções**
- **Duas cópias da app abertas**: no Windows as duas conseguiam ocupar a mesma porta da API, e o Companion podia estar a falar com a cópia errada (a vazia). A porta passa a ser exclusiva. Ao abrir uma segunda cópia, a app avisa que já está aberta (pode estar minimizada) e pergunta se quer mesmo abrir outra.
- **Vista Presets depois da vista Layers**: os ecrãs PROGRAM / PREVIEW ficavam reduzidos a uma tira estreita, porque a largura do painel dos presets era medida no layout da vista Layers. Larguras impossíveis passam a ser ignoradas.
- **Mudar de tema ou de idioma** com a vista Preview/Program, Presets ou Layers aberta: a vista ficava no tema / idioma antigo, com cores misturadas. Passa a ser refeita.
- **Ecrãs da vista Presets**: o nome dos conteúdos sem miniatura (contagem, ISF, capturas…) passa mesmo a aparecer. Na V0.32 a correção não tinha efeito, porque a app desenhava sempre um mosaico liso.

## English
Tested on Windows (GTX 1060) with 2 outputs on air (countdown and ISF) and NDI on, switching views, theme and window size and opening windows while they played. NDI lost no picture, the outputs never stopped, API commands answered in 20–60 ms and there were no errors in the log.

**Fixes**
- **Two copies of the app open**: on Windows both could take the control API's port, and Companion could be talking to the wrong (empty) copy. The port is now exclusive. Opening a second copy, the app says it is already open (maybe minimised) and asks whether to open another one anyway.
- **Presets view after the Layers view**: the PROGRAM / PREVIEW screens became a narrow strip, because the presets pane's width was measured on the Layers layout. Impossible widths are now ignored.
- **Changing theme or language** with the Preview/Program, Presets or Layers view open: the view kept the old theme / language, with mixed colours. It is now rebuilt.
- **Presets view screens**: the name of content with no thumbnail (countdown, ISF, captures…) now really shows. In V0.32 the fix had no effect, because the app always drew a plain tile.
