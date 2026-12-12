# Beta V0.23 (build v5.38.221)

## Português
**Atualização no Windows**
- A app fechava para atualizar mas não atualizava. O script .cmd foi substituído: agora é a própria versão nova (modo interno `--mmp-update`) que espera a app fechar, copia os ficheiros para a pasta de instalação (com novas tentativas para ficheiros ainda presos), abre a app e escreve cada passo no update.log, que aparece no player.log no arranque seguinte. Se falhar, mostra uma mensagem com o erro.
- **Importante:** esta correção só entra em ação a partir desta versão. Para passar da V0.22 para a V0.23 no Windows, descarrega o .zip e extrai-o por cima da pasta da app (uma única vez).

**NDI em Macs Intel mais antigos com macOS Big Sur**
- Os instaladores atuais do NDI já não suportam estes Macs. Instala o **[libNDI 5.5.3 para Mac](https://github.com/tiagoventura7/multi-monitor-player/raw/main/extras/macos/libNDI_5.5.3_for_Mac.pkg)** (também em `extras/macos/` no repositório) e reinicia a app. O «Sobre» deve mostrar «NDI: runtime instalado · libndi.dylib (ctypes)». A mensagem da app quando o NDI falta inclui este link.

## English
**Windows update**
- The app closed to update but didn't update. The .cmd script is gone: the new version itself (internal `--mmp-update` mode) waits for the app to close, copies the files into the installation folder (retrying files still held), opens the app and writes every step to update.log, shown in player.log at the next start. On failure it shows a message with the error.
- **Important:** the fix works from this version on. To go from V0.22 to V0.23 on Windows, download the .zip and extract it over the app's folder (once).

**NDI on older Intel Macs with macOS Big Sur**
- Current NDI installers no longer support these Macs. Install **[libNDI 5.5.3 for Mac](https://github.com/tiagoventura7/multi-monitor-player/raw/main/extras/macos/libNDI_5.5.3_for_Mac.pkg)** (also in `extras/macos/` in the repository) and restart the app. About should show «NDI: runtime installed · libndi.dylib (ctypes)». The app's message when NDI is missing includes this link.

NDI® is a registered trademark of Vizrt NV.
