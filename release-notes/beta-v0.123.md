# Beta V0.123

## Português

**Interface web: janelas que ficavam presas no computador**
- As janelas que esperam por uma resposta (YouTube, Stream ao vivo, ISF, Google Drive, capturas, Entrada RTMP/NDI, Apresentação de imagens, Contagem decrescente, Teleponto, Videochamada, Transformação da entrada, Atalhos, Sobre…) bloqueavam a interface web inteira enquanto estavam abertas. Agora aparecem no browser e a app continua a responder. Todas as entradas do menu Importar, da barra de cima e do menu de cada item foram testadas uma a uma.
- As janelas de ficheiros pedidas a partir do browser já não abrem no computador:
  - **Abrir / escolher ficheiros ou pastas:** o browser mostra a sua própria janela. Pode enviar ficheiros (ou uma pasta inteira) a partir do telemóvel/tablet, ou escolher diretamente nas pastas do computador. A ação continua com o que foi escolhido. Isto vale para Importar ficheiros de vídeo/áudio/imagem ou uma pasta, Abrir espetáculo, Substituir ficheiro, adicionar stems, carregar listas, etc.
  - **Guardar como / Exportar:** o browser pede o nome do ficheiro, que fica guardado no computador, na pasta da própria janela.
- Quando uma janela fechada no browser leva a outra (por exemplo «Guardar alterações?» e depois a escolha do espetáculo), a segunda também aparece no browser, em vez de abrir por trás no computador.
- A lista mostra a seta ▸ dos itens com forma de onda / stems: abre por baixo do item a forma de onda e as faixas, como na app. Pode clicar e arrastar o cursor de tempo e usar «＋ Adicionar stem».
- O servidor web volta a arrancar sem erro de «porta ocupada» quando é reiniciado logo a seguir a ser desligado.

## English

**Web interface: windows that stayed stuck on the computer**
- Windows that wait for an answer (YouTube, Live stream, ISF, Google Drive, captures, RTMP/NDI input, Slideshow, Countdown, Teleprompter, Video call, Input transform, Shortcuts, About…) used to lock the whole web interface while open. They now show in the browser and the app keeps responding. Every entry of the Import menu, of the top bar and of each item's menu was tested one by one.
- File windows asked for from the browser no longer open on the computer:
  - **Open / choose files or folders:** the browser shows its own window. You can send files (or a whole folder) from the phone/tablet, or choose directly in the computer's folders. The action goes on with what was chosen. This covers importing video/audio/image files or a folder, Open show, Replace file, adding stems, loading lists, etc.
  - **Save as / Export:** the browser asks for the file name, and the file is saved on the computer, in the window's own folder.
- When a window closed in the browser leads to another one (e.g. «Save changes?» and then choosing the show), the second one also shows in the browser instead of opening behind on the computer.
- The list shows the ▸ arrow of items with a waveform / stems: it opens the waveform and the stem lanes under the item, as in the app. You can click and drag the time cursor and use «＋ Add stem».
- The web server starts again without a «port busy» error when it is restarted right after being turned off.
