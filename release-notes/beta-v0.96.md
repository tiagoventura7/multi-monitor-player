# Beta V0.96

## Português

**Videochamada no Windows: imagens ao vivo como no Mac (Tk e Qt6)**
- No Windows, as imagens ao vivo da janela da videochamada (operador e participantes) passam a ser mostradas por um leitor mpv embutido em cada quadrado.
  - Cada leitor recebe o vídeo H.264 tal como chega e descodifica-o com a placa gráfica, como já acontecia no Mac com o descodificador do sistema.
  - Antes, cada imagem de cada participante passava por JPEG, PIL e imagem Tk/Qt dentro do processo da app. A janela ficava lenta, e as ligações dos participantes, que correm no mesmo processo, recebiam os pacotes tarde: a imagem engasgava e congelava, e vários participantes eram impossíveis.
- Os descodificadores das miniaturas de cada participante passam a 5 imagens/s no Windows, como no Mac. Já só servem para saber se está a chegar imagem.
- Se for preciso, o modo anterior pode ser reposto com a variável de ambiente `MMP_VC_VIEWS=0`.
- A versão para Mac não mudou.

## English

**Video-call on Windows: live pictures as on the Mac (Tk and Qt6)**
- On Windows, the video-call window's live pictures (operator and participants) are now shown by an mpv player embedded in each picture box.
  - Each player gets the H.264 exactly as it arrives and decodes it on the graphics card, as the Mac already did with its system decoder.
  - Before, every picture of every participant went JPEG, PIL and Tk/Qt picture inside the app's process. The window crawled, and the participants' links, which run in the same process, got their packets late: the picture stuttered and froze, and several participants were impossible.
- The per-participant thumbnail decoders now run at 5 pictures/s on Windows, as on the Mac. They only tell whether a picture is arriving.
- If needed, the previous mode can be brought back with the environment variable `MMP_VC_VIEWS=0`.
- The Mac version is unchanged.
