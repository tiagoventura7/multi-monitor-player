# Beta V0.117

## Português

- Engasgos no vídeo quando entra um PiP de contagem decrescente (cenas Countdown Arena):
  - a imagem da contagem passa a ser lida da placa gráfica diretamente para um buffer próprio e virada pelo OpenCV, fora do bloqueio do Python;
  - deixou de ser copiada mais duas vezes antes de seguir para o PiP.
  - Antes eram cerca de quatro cópias de 6 MB por imagem, 30 vezes por segundo, feitas com o bloqueio do Python ativo. O thread que desenha o output tinha de esperar por elas e algumas imagens chegavam atrasadas.
- O registo dos engasgos (player.log) passa a dizer quanto tempo levou cada camada (principal e cada PiP), para se ver logo qual delas atrasa uma imagem.
- Nas duas interfaces.

## English

- Video stutters when a countdown PiP (Countdown Arena scenes) comes in:
  - the countdown picture is now read from the graphics card straight into a buffer of its own and turned the right way up by OpenCV, outside the Python lock;
  - it is no longer copied twice more before going to the PiP.
  - Before, there were about four 6 MB copies per picture, 30 times a second, made while holding the Python lock. The thread that draws the output had to wait for them, and some pictures came late.
- The stutter log (player.log) now says how long each layer took (main and each PiP), so it shows at once which one makes a picture late.
- In both interfaces.
