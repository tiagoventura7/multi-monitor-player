# Multi-Monitor Player

**English** · [Português](#português) · 🌐 [Website](https://tiagoventura7.github.io/multi-monitor-player/)

## English

A media player for Windows, macOS and Linux built for shows, events and AV installations: one control window and several independent fullscreen outputs on different screens.

Current version: **Beta V0.74** (build v5.38.272).

The stable Tk desktop interface is the default while the Qt 6 interface is being migrated. In Qt6, the preview monitor, output countdown and start-up hardware check may be unreliable; use Tk for the stable path. Test the Qt6 interface with `python player.py --qt`; both interfaces share the media engine and `.mmp` show format and are available in Portuguese and English.

### Features

- **Several independent outputs**, each fullscreen on its own screen, with its own volume, resolution, FPS, output monitor and transport controls.
- **Playlist (show)** with per-item options: next item, repeat, fades, freeze first/last frame, IN/OUT marks, aspect, scheduling by time of day and weekday, groups and shuffle.
- **Sources**: video, audio, images, folders, YouTube (videos, playlists, lives), Spotify (played through YouTube), RTMP, NDI, capture devices, slideshows and countdowns.
- **Multiview** and **Composite Output**: crop, rotation, corner pin, edge blend and a single merged canvas.
- **Audio routing** in the style of Dante Controller (WASAPI, DirectSound, MME, WDM-KS and ASIO).
- **NDI output** for every output and **NDI input** with live preview.
- **Main/Backup synchronisation** between two computers, with file copy and automatic failover.
- **Preview/Program view** (vMix / OBS style) with CUT, mini-windows, drag to reorder and rubber-band selection.
- **Output Presets**: build Preview layouts from playlist items and existing outputs, then send them to Program with TAKE.
- **Live captures through Media Foundation** (cameras, capture cards) with low latency, shared by every window (Windows).
- **Screen and window capture** with low latency (Windows; GDI capture fed through the same low-latency path).
- **ISF (Interactive Shader Format) input**: GLSL visual effects rendered on the graphics card, with a dedicated panel.
- **Live Stream**: RTMP (×3), SRT, MPEG2-TS (MPEG-2 video) and *Stream to LAN* (HLS page on the local network), each tab with an editable name and its own Start/Stop; one Start All / Stop All button. Encoders: x264 / x265, plus NVENC / AMF / QuickSync on Windows.
- **DMX / Art-Net pixel mapping**, including moving heads (Ayrton Diablo modes).
- **Triggers**: vMix-style automations (When → State → Action: time, date, interval, app start, items, outputs, live inputs; play, stop, outputs, recording, Live Stream, NDI, Multiview, run a program, HTTP…), saved with the show or as a list of their own.
- **Stems input**: several files of any kind (video, audio, pictures) on coloured lanes, each starting when you choose, played together as one item.
- **Timeline markers with comments**: add them on Preview or output timelines, jump between them and loop between two. The selected-item preview shows a waveform for local files with audio.
- **Google account** sign-in (YouTube and **Google Drive** input: play from the cloud or download).
- Recording, virtual camera ("MMP - Virtual Camera", Windows), video call, undo / redo with action history, web control and a Bitfocus Companion API.
- Background helper processes (ffmpeg, yt-dlp…) are closed together with the app.

### Download

Ready-to-run builds are compiled automatically by GitHub Actions for every new build and published in [Releases](https://github.com/tiagoventura7/multi-monitor-player/releases):

| System | File |
|---|---|
| Windows 10/11 x64 — installer | `…-windows-x64-installer.zip` (setup .exe: Start menu, desktop shortcut, uninstaller) |
| Windows 10/11 x64 — portable | `Multi-Monitor-Player-Portable-…-windows-x64.zip` (unzip and run; libmpv, ffmpeg and yt-dlp included) |
| macOS Intel, 11 Big Sur or later | `…-macos-intel.dmg` |
| macOS Apple Silicon | `…-macos-apple-silicon.dmg` |
| Ubuntu 22.04 or later | `…-ubuntu-amd64.deb` |
| Debian 12 or later | `…-debian-amd64.deb` |

- **macOS**: the apps are not signed with an Apple developer account. The first time, right-click the app → Open. On macOS 11–13 drag & drop of files is not available and video call may not work.
- **Linux**: install with `sudo apt install ./file.deb` — this also installs libmpv and ffmpeg from the system.

### Requirements (running from source)

- Windows, macOS 11+ or Linux
- Python 3.12 with its **Tkinter module** (the default stable interface)
- **PySide6 6.7.3** for the experimental Qt6 interface (`python player.py --qt`). It is listed in `requirements.txt`; the default Tk interface does not use it, and the app can offer to install it if needed.
- On Linux, the Qt6 test path also needs Qt's native X11/GL libraries; the Debian/Ubuntu `.deb` declares those system dependencies, so it is the simplest option.
- **libmpv**: on Windows put `mpv-2.dll` (or `libmpv-2.dll`) next to `player.py` (https://mpv.io/installation/); on Linux install `libmpv2` (or `libmpv1`); on macOS install mpv/IINA (Homebrew `brew install mpv` also works).
- **ffmpeg**: next to `player.py` or on your `PATH` (https://ffmpeg.org/download.html; `apt install ffmpeg` / `brew install ffmpeg`).
- For NDI: the NDI runtime from NDI/Vizrt (https://ndi.video/tools/). `ndi-python` is optional: without it the app uses the runtime's own library directly.
- **NDI on older Intel Macs with macOS 11 Big Sur**: the current NDI installers no longer support them. Install **[libNDI 5.5.3 for Mac](https://github.com/tiagoventura7/multi-monitor-player/raw/main/extras/macos/libNDI_5.5.3_for_Mac.pkg)** (`extras/macos/libNDI_5.5.3_for_Mac.pkg`) for NDI to work; then restart the app (About should show «NDI: runtime installed · libndi.dylib (ctypes)»).
- For current YouTube support: Deno or Node.js installed.

### Installation (from source)

```
git clone https://github.com/tiagoventura7/multi-monitor-player.git
cd multi-monitor-player
pip install -r requirements.txt
python player.py          # stable Tk interface (default)
python player.py --qt     # experimental Qt6 migration interface
```

To build a standalone `.exe` on Windows, run `criar_executavel.bat` (PyInstaller). The macOS and Linux packages are built by the workflow in `.github/workflows/build.yml`.

On start-up the app checks for missing Python libraries and offers to install them. The `PLAYER_AUTOINSTALL` environment variable accepts `yes` (install without asking) or `no` (never ask).

### Status

Beta, under active development. Tested by the author on Windows; the macOS and Linux builds are new and still being tested. Media Foundation capture, screen/window capture, the virtual camera and the NVENC / AMF / QuickSync encoders are Windows-only for now. Some features have not yet been verified on every kind of hardware (ASIO devices, edge blend and corner pin rendering, failover under real network failures). The full list is in section 17 of the documentation.

### Logs and issues

The app writes `player_logs/player.log`: on Windows next to the program, on macOS in `~/Library/Application Support/Multi-Monitor Player/player_logs`, on Linux (installed .deb) in `~/.local/share/multi-monitor-player/player_logs`. When reporting a problem, please open a GitHub Issue and attach that file (check first that it contains nothing you do not want to share, such as IP addresses or file names).

### Licence and third-party components

The code in this repository is released under the MIT licence (see `LICENSE`). External components are not part of the source code and keep their own licences: libmpv, ffmpeg, the NDI runtime, yt-dlp and the Python libraries in `requirements.txt` (the Windows and macOS builds bundle libmpv and ffmpeg, the Linux packages use the system ones; every build includes yt-dlp; the NDI runtime is not bundled in the app; `extras/macos/libNDI_5.5.3_for_Mac.pkg` is NDI's own unmodified installer, under NDI's licence shown by the installer). NDI® is a registered trademark of Vizrt NV. Spotify audio is never downloaded: the app reads track titles and looks the songs up on YouTube.

Created by Tiago Ventura.

---

## Português

Leitor multimédia para Windows, macOS e Linux pensado para espetáculos, eventos e instalações audiovisuais: uma janela de controlo e vários outputs independentes em ecrãs inteiros diferentes.

Versão atual: **Beta V0.74** (build v5.38.272).

A interface Tk estável é a principal enquanto a interface Qt 6 continua em migração. No Qt6, o monitor de pré-visualização, a contagem decrescente nos outputs e a verificação de hardware ao arrancar podem não funcionar de forma fiável; usa Tk para uma utilização estável. Para testar o Qt6, executa `python player.py --qt`; as duas interfaces partilham o motor multimédia e o formato de shows `.mmp` e estão disponíveis em português e inglês.

### Funcionalidades

- **Vários outputs independentes**, cada um em ecrã inteiro num ecrã próprio, com volume, resolução, FPS, monitor de saída e transporte próprios.
- **Lista de reprodução (show)** com opções por item: próximo, repetição, fades, congelar primeira/última imagem, marcas IN/OUT, aspeto, agendamento por hora e dia da semana, grupos e shuffle.
- **Fontes**: vídeo, áudio, imagem, pastas, YouTube (vídeos, playlists, lives), Spotify (tocado via YouTube), RTMP, NDI, dispositivos de captura, slideshows e contagens decrescentes.
- **Multiview** e **Output Composto**: recorte, rotação, corner pin, edge blend e canvas único.
- **Encaminhamento de áudio** estilo Dante Controller (WASAPI, DirectSound, MME, WDM-KS e ASIO).
- **Saída NDI** de cada output e **entrada NDI** com pré-visualização.
- **Sincronização Main/Backup** entre dois computadores, com cópia de ficheiros e failover automático.
- **Vista Preview/Program** (estilo vMix / OBS) com CUT, mini-janelas, arrastar para reordenar e seleção por retângulo.
- **Presets por output**: compõe layouts de Preview com itens da lista e outputs existentes e envia-os para Program com TAKE.
- **Capturas em direto via Media Foundation** (câmaras, placas de captura) com baixa latência, partilhadas por todas as janelas (Windows).
- **Captura de ecrã e de janela** com baixa latência (Windows; captura GDI pelo mesmo caminho de baixa latência).
- **Input ISF (Interactive Shader Format)**: efeitos visuais GLSL desenhados pela placa gráfica, com painel próprio.
- **Live Stream**: RTMP (×3), SRT, MPEG2-TS (vídeo MPEG-2) e *Stream to LAN* (página HLS na rede local), cada separador com nome editável e Start/Stop próprio; um só botão Start All / Stop All. Codificadores: x264 / x265 e, no Windows, NVENC / AMF / QuickSync.
- **Pixel mapping DMX / Art-Net**, incluindo robots (modos Ayrton Diablo).
- **Triggers**: automações estilo vMix (Quando → Estado → Ação: hora, data, intervalo, arranque, itens, outputs, inputs em direto; reproduzir, parar, outputs, gravação, Live Stream, NDI, Multiview, executar um programa, HTTP…), guardados com o show ou numa lista à parte.
- **Input Stems**: vários ficheiros de qualquer tipo (vídeo, áudio, imagem) em linhas coloridas, cada um a começar quando quiseres, tocados juntos como um só item.
- **Marcadores na linha do tempo, com comentários**: adiciona-os no Preview ou nos outputs, salta entre eles e faz loop entre dois. A pré-visualização do item mostra uma waveform para ficheiros locais com áudio.
- Sessão com a **Conta Google** (YouTube e input **Google Drive**: reproduzir da nuvem ou transferir).
- Gravação, câmara virtual ("MMP - Virtual Camera", Windows), videochamada, anular / refazer com histórico de ações, controlo web e API para Bitfocus Companion.
- Os processos auxiliares (ffmpeg, yt-dlp…) fecham juntamente com a app.

### Transferir

As versões prontas a usar são compiladas automaticamente pelo GitHub Actions em cada novo build e publicadas em [Releases](https://github.com/tiagoventura7/multi-monitor-player/releases):

| Sistema | Ficheiro |
|---|---|
| Windows 10/11 x64 — instalador | `…-windows-x64-installer.zip` (setup .exe: menu Iniciar, atalho no ambiente de trabalho, desinstalador) |
| Windows 10/11 x64 — portable | `Multi-Monitor-Player-Portable-…-windows-x64.zip` (descompactar e abrir; inclui libmpv, ffmpeg e yt-dlp) |
| macOS Intel, 11 Big Sur ou mais recente | `…-macos-intel.dmg` |
| macOS Apple Silicon | `…-macos-apple-silicon.dmg` |
| Ubuntu 22.04 ou mais recente | `…-ubuntu-amd64.deb` |
| Debian 12 ou mais recente | `…-debian-amd64.deb` |

- **macOS**: as apps não estão assinadas com conta de programador Apple. Da primeira vez, botão direito na app → Abrir. No macOS 11–13 o arrastar e largar de ficheiros não está disponível e a videochamada pode não funcionar.
- **Linux**: instala com `sudo apt install ./ficheiro.deb` — instala também a libmpv e o ffmpeg do sistema.

### Requisitos (a partir do código)

- Windows, macOS 11+ ou Linux
- Python 3.12 com o módulo **Tkinter** (a interface estável predefinida)
- **PySide6 6.7.3** para a interface Qt6 experimental (`python player.py --qt`). Está incluído em `requirements.txt`; a interface Tk predefinida não o usa e a app pode oferecer-se para o instalar se for preciso.
- No Linux, o teste Qt6 também precisa das bibliotecas nativas de Qt para X11/GL; o `.deb` de Debian/Ubuntu declara essas dependências do sistema, por isso é a opção mais simples.
- **libmpv**: no Windows coloca `mpv-2.dll` (ou `libmpv-2.dll`) na mesma pasta que `player.py` (https://mpv.io/installation/); no Linux instala `libmpv2` (ou `libmpv1`); no macOS instala o mpv/IINA (também serve `brew install mpv`).
- **ffmpeg**: na mesma pasta que `player.py` ou no `PATH` (https://ffmpeg.org/download.html; `apt install ffmpeg` / `brew install ffmpeg`).
- Para NDI: o runtime NDI da NDI/Vizrt (https://ndi.video/tools/). O `ndi-python` é opcional: sem ele a app usa diretamente a biblioteca do runtime.
- **NDI em Macs Intel mais antigos com macOS 11 Big Sur**: os instaladores atuais do NDI já não os suportam. Para o NDI funcionar instala o **[libNDI 5.5.3 para Mac](https://github.com/tiagoventura7/multi-monitor-player/raw/main/extras/macos/libNDI_5.5.3_for_Mac.pkg)** (`extras/macos/libNDI_5.5.3_for_Mac.pkg`) e reinicia a app (o «Sobre» deve mostrar «NDI: runtime instalado · libndi.dylib (ctypes)»).
- Para o YouTube atual: Deno ou Node.js instalados.

### Instalação (a partir do código)

```
git clone https://github.com/tiagoventura7/multi-monitor-player.git
cd multi-monitor-player
pip install -r requirements.txt
python player.py          # interface Tk estável (predefinida)
python player.py --qt     # interface Qt6 experimental em migração
```

Para criar um `.exe` independente no Windows, executa `criar_executavel.bat` (PyInstaller). Os pacotes de macOS e Linux são criados pelo workflow `.github/workflows/build.yml`.

No arranque, a app verifica as bibliotecas Python em falta e oferece instalá-las. A variável de ambiente `PLAYER_AUTOINSTALL` aceita `yes` (instala sem perguntar) ou `no` (nunca pergunta).

### Estado

Beta, em desenvolvimento ativo. Testado pelo autor em Windows; as versões macOS e Linux são novas e ainda estão a ser testadas. A captura por Media Foundation, a captura de ecrã e de janela, a câmara virtual e os codificadores NVENC / AMF / QuickSync são, por agora, só de Windows. Algumas funcionalidades ainda não foram validadas em todo o tipo de equipamento (dispositivos ASIO, renderização de edge blend e corner pin, failover com falhas de rede reais). A lista completa está na secção 17 da documentação.

### Registos e problemas

A app escreve `player_logs/player.log`: no Windows junto ao programa, no macOS em `~/Library/Application Support/Multi-Monitor Player/player_logs`, no Linux (.deb instalado) em `~/.local/share/multi-monitor-player/player_logs`. Ao reportar um problema, abre um Issue no GitHub e anexa esse ficheiro (confirma antes que não contém nada que não queiras partilhar, como endereços IP ou nomes de ficheiros).

### Licença e componentes de terceiros

O código deste repositório está sob a licença MIT (ver `LICENSE`). Os componentes externos não fazem parte do código-fonte e têm as suas próprias licenças: libmpv, ffmpeg, o runtime NDI, o yt-dlp e as bibliotecas Python do `requirements.txt` (as versões Windows e macOS incluem a libmpv e o ffmpeg, os pacotes Linux usam os do sistema; todas incluem o yt-dlp; o runtime NDI não vem dentro da app; `extras/macos/libNDI_5.5.3_for_Mac.pkg` é o instalador original da NDI, sem alterações, com a licença da NDI mostrada pelo instalador). NDI® é uma marca registada da Vizrt NV. O áudio do Spotify nunca é descarregado: a app lê os títulos e procura as músicas no YouTube.

Criado por Tiago Ventura.
