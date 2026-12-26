# Beta V0.101

## Português

**Gravação sem engasgos num output sem janela**
- Com o output desligado do ecrã («Turn on» desligado), o compositor marcava o ritmo pelo monitor pequeno dentro da app, que se atualiza muito menos vezes. A gravação, o NDI e a câmara virtual recebiam só cerca de 30–40 imagens novas por segundo. Num ficheiro a 60 fps isso dava imagens repetidas sem padrão regular: engasgos, e um movimento que não batia certo com a taxa de frames.
- Agora o monitor dentro da app nunca marca o ritmo do compositor; só um ecrã verdadeiro o faz. Sem ecrã, o compositor segue o seu próprio relógio.

**Janela de gravação (Tk e Qt6)**
- Novo campo «Nome do ficheiro», com a extensão ao lado.
  - Por omissão é o nome do output mais a data e a hora em que a gravação começa (e acompanha o relógio enquanto não for alterado).
  - Pode ser mudado à mão; o nome escrito fica para esse output.
  - Um ficheiro que já exista nunca é substituído: o novo fica «nome (2)».
- Novo controlo de taxa «Quantizador constante (CQP)», com quantizador de 0 a 51 (menor = melhor qualidade). Funciona com o processador (libx264 / libx265), NVENC, AMF, Quick Sync e VideoToolbox.
- A taxa de bits de vídeo passa a ser editável: além dos valores da lista, aceita qualquer valor de 0,5 a 400 Mbps.

## English

**Recording without stutters on an output with no window**
- With the output off its screen («Turn on» off), the compositor took its pace from the small monitor inside the app, which refreshes much less often. The recording, NDI and the virtual camera got only about 30–40 new pictures a second. In a 60 fps file that meant repeated pictures with no regular pattern: stutters, and motion that did not match the frame rate.
- The monitor inside the app now never paces the compositor; only a real screen does. With no screen, the compositor follows its own clock.

**Recording window (Tk and Qt6)**
- New «File name» field, with the extension next to it.
  - By default it is the output's name plus the date and time the recording starts (it follows the clock until it is changed).
  - It can be changed by hand; a typed name is kept for that output.
  - An existing file is never overwritten: the new one becomes «name (2)».
- New rate control «Constant quantizer (CQP)», with a quantizer from 0 to 51 (lower = better quality). It works with the processor (libx264 / libx265), NVENC, AMF, Quick Sync and VideoToolbox.
- The video bit rate is now editable: besides the list's values, it accepts any value from 0.5 to 400 Mbps.
