## Novidades da Beta V0.13

**Correções**
- **ISF parado depois de mudar a resolução ou a taxa de frames.** Ao mudar o tamanho da imagem, o input ISF reinicia (novas portas), mas os **PiPs** que o mostravam continuavam ligados ao input antigo e a imagem ficava parada. Agora, sempre que um input ao vivo reinicia ou muda de opções, os PiPs que o mostram voltam a abri-lo, tal como os outputs. Ao mudar só a taxa de frames, o shader continua a correr sem reiniciar e os outputs / PiPs reabrem-no com a nova taxa.

## What's new in Beta V0.13

**Fixes**
- **ISF frozen after changing its resolution or frame rate.** Changing the picture size restarts the ISF input (new ports), but the **PiPs** showing it stayed on the old input and froze. Now, whenever a live input restarts or its options change, the PiPs showing it re-open it, like the outputs. When only the frame rate changes, the shader keeps running without a restart and the outputs / PiPs re-open it at the new rate.
