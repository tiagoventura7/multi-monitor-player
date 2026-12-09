## Novidades da Beta V0.11

**Correções**
- **Input ISF num PiP ficava vazio** (e por isso o Chroma / Luma Key não tinha onde atuar): um ISF — ou uma câmara partilhada — que só arrancava ao ser posto no PiP ainda não tinha as portas de vídeo abertas, e o PiP desistia com a mensagem «that input started before PiPs had ports of their own». Agora o PiP espera pelo sinal, como para qualquer input ao vivo.
- **Gravação com poucos KB**: com uma imagem (ou slideshow) no output, a gravação ficava a 1 fps (a taxa que a imagem indica) e não incluía os PiPs. Agora uma taxa abaixo de 10 fps é ignorada (fica 25 fps, ou 30 com PiPs) e, no motor de 2 decks com PiPs, grava-se a imagem completa do compositor (item + PiPs, keying, opacidade), como o NDI.

## What's new in Beta V0.11

**Fixes**
- **An ISF input in a PiP stayed empty** (so Chroma / Luma Key had nothing to act on): an ISF input — or a shared camera — that was only started by being put in the PiP had not opened its video ports yet, and the PiP gave up with «that input started before PiPs had ports of their own». The PiP now waits for the signal, as for any live input.
- **Recordings of a few KB**: with an image (or slideshow) on the output, recording ran at 1 fps (the rate the image reports) and left the PiPs out. A rate below 10 fps is now ignored (25 fps, or 30 with PiPs) and, on the 2-deck engine with PiPs, the compositor's whole picture is recorded (item + PiPs, keying, opacity), like NDI.
