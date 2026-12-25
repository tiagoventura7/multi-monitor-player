# Beta V0.95

## Português

**Videochamada: janela e sinal do participante (Tk e Qt6)**
- A janela da videochamada abre e funciona sem bloquear a app.
  - **Qt6:** em cada atualização (0,7 s), a janela voltava a aplicar o estilo do cartão do operador e de cada participante, e a desenhar ícones e textos iguais. Cada imagem nova de um participante também obrigava a recalcular o layout da janela inteira.
  - No teu PC, a interface chegou a estar parada 29,8 s em cada 30 s.
  - Agora só muda o que mudou, e as imagens dos participantes e do operador só voltam a pintar a etiqueta.
- **Interface clássica:** o código QR da sala passa a ser uma só imagem, em vez de centenas de retângulos desenhados um a um.
- **Participante:** com a interface parada, o WebRTC quase não tinha tempo para correr. Os pacotes do participante chegavam muito atrasados e fora de ordem («replay check failed»), com falhas na sequência e poucas imagens por segundo. Sem a interface bloqueada, o WebRTC volta a ter tempo.

## English

**Video-call: window and participant's signal (Tk and Qt6)**
- The video-call window opens and runs without blocking the app.
  - **Qt6:** on every refresh (0.7 s), the window re-applied the style of the operator's card and of every participant's card, and redrew identical icons and texts. Each new picture from a participant also made the whole window lay itself out again.
  - On the tester's PC, the interface stood still for up to 29.8 s of every 30 s.
  - Now only what changed is updated, and the participants' and operator's pictures only repaint their label.
- **Classic interface:** the room's QR code is now a single picture instead of hundreds of rectangles drawn one by one.
- **Participant:** with the interface stalled, WebRTC barely got time to run. The participant's packets arrived very late and out of order ("replay check failed"), with gaps in the sequence and few pictures per second. Without the interface blocking, WebRTC gets its time back.
