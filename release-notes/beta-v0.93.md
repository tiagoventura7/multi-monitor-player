# Beta V0.93

## Português

**Videochamada: o sinal do participante**
- A ligação direta (WebRTC) com o navegador do participante fechava ao fim de ~30 s («Consent to send expired»), mesmo com as imagens do participante ainda a chegar. O participante caía para a ligação de reserva, quase parada.
  - O app deixa de fechar a ligação por causa dessas verificações do ICE.
  - Um participante que sai de facto continua a ser retirado da sala quando deixa de haver contacto.
- O participante enviava só ~150 kbit/s e 7 a 12 imagens/s.
  - O estimador de débito do aiortc lia os pequenos atrasos do próprio app como uma rede congestionada e mandava o navegador baixar a qualidade.
  - O pedido ao navegador passa a ter um mínimo de 1,5 Mbit/s. O navegador continua a baixar sozinho se houver perdas reais na rede.
- A janela da videochamada (interface clássica) deixou de reconfigurar botões, ícones e rótulos que não mudaram em cada atualização.

## English

**Video-call: the participant's signal**
- The direct (WebRTC) link with the participant's browser closed after ~30 s ("Consent to send expired"), even while the participant's pictures were still arriving. The participant fell back to the backup link, which was almost frozen.
  - The app no longer closes the link because of those ICE checks.
  - A participant who really leaves is still taken out of the room when contact stops.
- The participant only sent ~150 kbit/s and 7 to 12 pictures/s.
  - aiortc's rate estimator read the app's own small delays as a congested network and told the browser to lower its quality.
  - The rate asked of the browser now has a floor of 1.5 Mbit/s. The browser still lowers it by itself on real network loss.
- The video-call window (classic interface) no longer re-configures buttons, icons and labels that have not changed on every refresh.
