# Beta V0.90

## Português

**Captura de ecrã no Mac**
- A app lê o ecrã diretamente e passa as imagens ao leitor na memória. Antes eram codificadas em H.264 e enviadas pela rede local, e os pacotes perdidos apareciam como falhas na imagem.
- É capturado o ecrã escolhido na lista. Antes era sempre o primeiro.

**Captura de áudio**
- Mac: a app lê o dispositivo diretamente pelo CoreAudio, sem perder blocos de som. A leitura anterior perdia-os quando chegavam depressa demais, o que se ouvia como estalidos e ruído.
- VU meter (L/R, em dB) na janela de captura de áudio.
- Opções de frequência (44.1 a 192 kHz) e de buffer (64 a 4096 samples). No Mac aparecem só os valores que o dispositivo aceita.
- Os outputs guardam um pouco de som de reserva nas capturas de áudio, para uma demora do computador não se ouvir.

**Botão direito no Mac**
- O menu de contexto volta a abrir sobre o nome de um item que está a tocar. A barra de progresso por cima do nome não reconhecia o botão direito do Mac.
- Colar com o botão direito funciona na janela do YouTube e em todos os campos de texto da app (também no Windows e no Linux): cortar, copiar, colar e selecionar tudo.
- Os outros menus que só respondiam ao botão direito do Windows respondem agora também no Mac, com o botão direito ou Control + clique.
- Os submenus do menu de contexto deixam de se acumular em memória a cada clique direito.

## English

**Screen capture on the Mac**
- The app reads the screen directly and hands the pictures to the player in memory. They used to be encoded in H.264 and sent over the local network, and lost packets showed as faults in the picture.
- The screen chosen in the list is captured. It used to be always the first one.

**Audio capture**
- Mac: the app reads the device directly through CoreAudio, without losing blocks of sound. The previous reading lost them when they came too quickly, which was heard as clicks and noise.
- VU meter (L/R, in dB) in the audio capture window.
- Sample rate (44.1 to 192 kHz) and buffer (64 to 4096 samples) options. On the Mac only the values the device accepts are listed.
- Outputs keep a little sound in reserve for audio captures, so a hiccup of the computer is not heard.

**Right click on the Mac**
- The context menu opens again over the name of an item that is playing. The progress bar over the name did not recognise the Mac's right button.
- Pasting with the right button works in the YouTube window and in every text field of the app (on Windows and Linux too): cut, copy, paste and select all.
- The other menus that only answered to the Windows right button now answer on the Mac too, with the right button or Control + click.
- The context menu's submenus no longer pile up in memory at each right click.
