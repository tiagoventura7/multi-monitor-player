# Beta V0.21 (build v5.38.219)

## Português
**macOS**
- Câmara FaceTime HD: a app pergunta primeiro à câmara os modos que tem (tamanho e fps) e abre-a num modo real; se falhar, tenta outras formas (outro formato de pixel, sem tamanho, sem fps). O erro do ffmpeg passa a ficar no log, e se for falta de permissão a mensagem indica onde a dar (Preferências do Sistema › Segurança e Privacidade › Câmara).
- Browse YouTube: corrigido o erro do menu no pywebview 6 em Cocoa ('MenuAction' object has no attribute 'items'); no Mac a barra de botões aparece também dentro da página.
- Sobre: a descodificação por hardware é perguntada ao próprio macOS (VideoToolbox: H.264, HEVC, VP9, AV1) em vez de depender do nome da placa — deixa de aparecer «placa desconhecida» com Intel Iris. O processador passa a mostrar o nome real.

**Countdown**
- No painel «Posição e tamanho» a roda do rato já não muda o tamanho.
- Sliders novos para Tamanho (%), Posição X e Posição Y (com caixas numéricas sincronizadas).

**Outputs**
- Gravar com a Resolução e a Taxa de frames do output ambas em «Original» mostra uma mensagem de erro e não inicia a gravação.

Não testado aqui: câmara, VideoToolbox e o browser no Mac real (só em Linux/Xvfb).

## English
**macOS**
- FaceTime HD camera: the app first asks the camera for its own modes (size and fps) and opens it in a real mode; on failure it tries other ways (another pixel format, no size, no fps). The ffmpeg error is now logged, and a permission problem says where to grant it (System Preferences › Security & Privacy › Camera).
- Browse YouTube: fixed the menu error with pywebview 6 on Cocoa; on the Mac the button bar is shown inside the page too.
- About: hardware decoding is asked from macOS itself (VideoToolbox: H.264, HEVC, VP9, AV1) instead of guessed from the card name — no more «unknown card» with Intel Iris. The CPU shows its real name.

**Countdown**
- In «Position and size» the mouse wheel no longer changes the size.
- New sliders for Size (%), Position X and Position Y (synced with number boxes).

**Outputs**
- Recording with the output's Resolution and Frame rate both «Original» shows an error and doesn't start.

Not tested here: camera, VideoToolbox and the browser on a real Mac (Linux/Xvfb only).
