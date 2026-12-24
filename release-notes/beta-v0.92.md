# Beta V0.92

## Português

**Videochamada no Windows: câmaras**
- **Câmara dos participantes:** a ligação direta (WebRTC) caía logo a seguir a ligar, e o participante ficava pela ligação de reserva, lenta e aos solavancos.
  - A causa era o aiortc 1.18, que mudou a forma como junta os pacotes de vídeo. A adaptação do app não aceitava a mudança, e cada pacote de vídeo do participante cortava a ligação segura.
  - A ligação direta agora mantém-se, com as imagens todas.
- **Câmara do operador:** em webcams USB 2.0 (por exemplo a Trust Webcam), 1280x720 sem compressão só sai a 5 fps. Nesse modo, a imagem ficava aos solavancos ou não chegava de todo, e a câmara reabria de 2 em 2 segundos.
  - Agora, quando a câmara dá menos de metade das imagens pedidas nesse tamanho, a app pede o mesmo tamanho em MJPEG (30 fps). Se isso não chegar, usa o tamanho próprio da câmara.
  - Se o formato próprio da câmara não der imagens, a câmara é reaberta com imagens convertidas e não volta a tentar esse formato.

## English

**Video-call on Windows: cameras**
- **Participants' cameras:** the direct (WebRTC) link dropped right after connecting, and the participant was left on the backup link, slow and jerky.
  - The cause was aiortc 1.18, which changed how it puts video packets together. The app's adaptation did not accept the change, and every video packet from a participant cut the secure link.
  - The direct link now stays up, with every picture.
- **Operator's camera:** on USB 2 webcams (for example the Trust Webcam), uncompressed 1280x720 only comes at 5 fps. In that mode the picture was jerky or did not arrive at all, and the camera reopened every 2 seconds.
  - Now, when the camera gives less than half the pictures asked for at that size, the app asks for the same size in MJPEG (30 fps). If that is not enough, it uses the camera's own size.
  - If the camera's own format gives no pictures, the camera is reopened with converted pictures and that format is not tried again.
