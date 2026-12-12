# Beta V0.22 (build v5.38.220)

## Português
**NDI em Macs Intel (macOS 11 Big Sur e mais recentes)**
- A app passa a falar diretamente com a biblioteca do NDI Runtime (libndi.dylib, NDI 5 ou 6) através de uma ponte própria (ctypes), sem precisar do ndi-python (que não existe para Macs Intel). Funcionam: procurar fontes, receber NDI (vídeo + áudio) e a «Saída NDI» dos outputs.
- Procura a biblioteca em /usr/local/lib, ~/lib, nas pastas do NDI SDK em /Library e nas apps NDI Tools (ou na pasta indicada em NDI_RUNTIME_DIR_V5 / MMP_NDI_DIR).
- O «Sobre» mostra «runtime instalado · libndi.dylib (ctypes)» quando usa esta ponte. Se não a encontrar, a mensagem diz o que instalar.
- Em Windows / Linux sem o ndi-python, a app também usa o runtime NDI instalado, se existir.

**Câmara FaceTime HD (Mac)**
- A câmara chegava a arrancar e parava logo a seguir, em ciclo, sem registo. Agora cada paragem rápida conta como tentativa falhada e a app tenta outra forma de a abrir (formato de pixel uyvy422 / nv12, sondagem maior, sem tamanho, sem fps, relógio do sistema). O comando e o erro do ffmpeg ficam no player.log.

**Countdown**
- «Texto no fim»: Y passa a 50 % (centro). Shows guardados com o valor antigo (94 %) passam para 50 %; posições alteradas à mão mantêm-se.

Testado aqui (Linux, com a biblioteca NDI 6 real): ponte ctypes a receber vídeo + áudio de uma fonte externa e a enviar a saída de um output (1280x720) recebida por outro recetor. Não testado num Mac real: libndi.dylib 5.5.3 e a câmara FaceTime.

## English
**NDI on Intel Macs (macOS 11 Big Sur and later)**
- The app now talks to the NDI Runtime library itself (libndi.dylib, NDI 5 or 6) through its own bridge (ctypes), without ndi-python (which has no Intel Mac build). Source discovery, NDI input (video + audio) and the outputs' «NDI Out» work.
- The library is looked for in /usr/local/lib, ~/lib, the NDI SDK folders under /Library and the NDI Tools apps (or the folder in NDI_RUNTIME_DIR_V5 / MMP_NDI_DIR).
- About shows «runtime installed · libndi.dylib (ctypes)» with this bridge; when not found, the message says what to install.
- On Windows / Linux without ndi-python the app also uses an installed NDI runtime, if there is one.

**FaceTime HD camera (Mac)**
- The camera started and stopped at once, in a loop, with nothing logged. Each quick stop now counts as a failed try and the app opens it another way (uyvy422 / nv12 pixel format, bigger probe, no size, no fps, wall-clock timestamps). The ffmpeg command and error go to player.log.

**Countdown**
- «Text at the end»: Y is now 50 % (centre). Saved shows with the old value (94 %) move to 50 %; positions changed by hand are kept.

Tested here (Linux, real NDI 6 library): the ctypes bridge receiving video + audio from an external source and sending an output (1280x720) received by another receiver. Not tested on a real Mac: libndi.dylib 5.5.3 and the FaceTime camera.
