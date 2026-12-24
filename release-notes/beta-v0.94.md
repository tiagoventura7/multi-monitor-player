# Beta V0.94

## Português

**Videochamada no Windows: o sinal do participante**
- O WebRTC passa a correr num ciclo «selector» no Windows.
  - O ciclo que o Windows usa por defeito («proactor») lê os pacotes UDP um a um. Com a app ocupada, perdiam-se ou atrasavam-se pacotes do participante e as respostas às verificações do ICE.
  - O navegador do participante recebia só 5 de 16 respostas, dava «ice disconnected» e via falhas na sequência de pacotes, e do participante chegavam 3 a 7 imagens/s.
- Os sockets UDP da videochamada já não falham com o erro 10054 do Windows.
  - Uma verificação enviada para um endereço que não responde (os pares IPv6) fazia falhar a receção seguinte nesse socket, e com ela perdiam-se pacotes do par que funcionava.

## English

**Video-call on Windows: the participant's signal**
- WebRTC now runs on a selector loop on Windows.
  - The loop Windows uses by default (proactor) reads UDP packets one by one. With the app busy, the participant's packets and the answers to the ICE checks were lost or late.
  - The participant's browser got only 5 of 16 answers, showed "ice disconnected" and saw gaps in the packet sequence, and 3 to 7 pictures/s arrived from the participant.
- The video-call's UDP sockets no longer fail with Windows error 10054.
  - A check sent to an address that does not answer (the IPv6 pairs) made the next receive on that socket fail, and packets of the working pair were lost with it.
