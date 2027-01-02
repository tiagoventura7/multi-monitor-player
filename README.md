# Multi-Monitor Player

**English** · [Português](#português) · 🌐 [Website](https://tiagoventura7.github.io/multi-monitor-player/)

## English

A media player for Windows, macOS and Linux built for shows, events and AV installations: one control window and several independent fullscreen outputs on different screens.

Current version: **Release Candidate 13** (build v5.38.334).

The app has two desktop interfaces with the same features: the classic one (Tk, the default) and a new Qt 6 one, still being finished (the Windows «…-qt6.zip» package starts in Qt 6). Both use the same media engine and the same `.mmp` show files, and both are in Portuguese and English. The whole app can also be used from a browser on a phone, tablet or another computer (**web interface**).

### Screenshots

![Main window: playlist (thumbnails view) and two outputs playing](docs/img/en/app.webp)

| Web interface (phone / tablet / browser) | Composite input |
|---|---|
| ![Web interface](docs/img/en/web.webp) | ![Composite input settings](docs/img/en/composite-input.webp) |
| **Output context menu**: return to the original audio / video | **Preview / Program** |
| ![Output context menu](docs/img/en/output-menu.webp) | ![Preview / Program](docs/img/en/pp.webp) |
| **Multiview** | **Composite Output** |
| ![Multiview](docs/img/en/multiview.webp) | ![Composite Output](docs/img/en/composite.webp) |
| **Live Stream** | **Audio routing** |
| ![Live Stream](docs/img/en/stream.webp) | ![Audio routing](docs/img/en/audio.webp) |

### Features

- **Several independent outputs**, each fullscreen on its own screen, with its own volume, resolution, FPS, output monitor and transport controls.
- **Playlist (show)** with per-item options: next item, repeat, fades, freeze first/last frame, IN/OUT marks, aspect, scheduling by time of day and weekday, groups and shuffle.
- **Sources**: video, audio, images, folders, YouTube (videos, playlists, lives), Spotify (played through YouTube), live streams (HLS, DASH, RTSP, SRT, RTMP, UDP), RTMP and NDI inputs, capture devices, screen / window capture, another output as an input («Output as Input»), slideshows, countdowns and teleprompter.
- **Composite input**: one input that shows the video of one source and plays the audio of another (each one an item of the list or a file / address that is not in it); both can be changed while it is on air.
- **Audio only / video only** of an item on its output, and a context menu on the output windows to **return to the original audio or video**.
- **Picture-in-Picture**: 4 PiP layers per output, fullscreen or with their own size and position, opacity, fades, crop, rotation and keying.
- **Multiview** and **Composite Output**: crop, rotation, corner pin, edge blend and a single merged canvas.
- **Audio routing** in the style of Dante Controller (WASAPI, DirectSound, MME, WDM-KS and ASIO).
- **NDI output** for every output and **NDI input** with live preview.
- **LEDWALL**: control of NovaStar LED processors (brightness, picture, input source, test patterns, presets), also from triggers.
- **Single Audio Source** per output and per-item gain, EQ, AGC and VST effects.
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
- **Web interface**: the app's own list, outputs, menus and windows in a browser (also at `mmp.local`), with uploads from the phone or tablet; a window opened in the browser stays in the browser and one opened in the app stays in the app.
- Recording (with your own file name), virtual camera ("MMP - Virtual Camera", Windows), video call, test patterns, undo / redo with action history, and an HTTP API with its own [Bitfocus Companion module](companion-module/).
- Background helper processes (ffmpeg, yt-dlp…) are closed together with the app.

### Download

Ready-to-run builds are compiled automatically by GitHub Actions for every new build and published in [Releases](https://github.com/tiagoventura7/multi-monitor-player/releases):

| System | File |
|---|---|
| Windows 10/11 x64 — installer | `…-windows-x64-installer.zip` (setup .exe: Start menu, desktop shortcut, uninstaller) |
| Windows 10/11 x64 — portable | `Multi-Monitor-Player-Portable-…-windows-x64.zip` (unzip and run; libmpv, ffmpeg and yt-dlp included) |
| Windows 10/11 x64 — portable, Qt 6 interface | `Multi-Monitor-Player-Portable-…-windows-x64-qt6.zip` (the same app, starting in the Qt 6 interface) |
| macOS Intel, 11 Big Sur or later | `…-macos-intel.dmg` |
| macOS Apple Silicon | `…-macos-apple-silicon.dmg` |
| Ubuntu 22.04 or later | `…-ubuntu-amd64.deb` |
| Debian 12 or later | `…-debian-amd64.deb` |

- **macOS**: the apps are not signed with an Apple developer account. The first time, right-click the app → Open. On macOS 11–13 drag & drop of files is not available and video call may not work.
- **Linux**: install with `sudo apt install ./file.deb` — this also installs libmpv and ffmpeg from the system.

### Source code

The app's source code is not public. This repository holds the releases, the website (`docs/`), the release notes (`release-notes/`), the Windows installer script and the Companion module. Use the builds published under **Releases** (Windows installer or portable, macOS .dmg, Linux .deb).

### Status

**Release Candidate 1**: the features are complete for the first release and are now being tested. Tested by the author on Windows; the macOS and Linux builds are still being tested. Media Foundation capture, screen/window capture, the virtual camera and the NVENC / AMF / QuickSync encoders are Windows-only for now. Some features have not yet been verified on every kind of hardware (ASIO devices, edge blend and corner pin rendering, failover under real network failures). The changes of each version are in [release-notes/](release-notes/) and in each release.

### Logs and issues

The app writes `player_logs/player.log`: on Windows next to the program, on macOS in `~/Library/Application Support/Multi-Monitor Player/player_logs`, on Linux (installed .deb) in `~/.local/share/multi-monitor-player/player_logs`. When reporting a problem, please open a GitHub Issue and attach that file (check first that it contains nothing you do not want to share, such as IP addresses or file names).

### Licence and third-party components

The files in this repository (website, installer script, Companion module) are released under the MIT licence (see `LICENSE`). External components are not part of the app's code and keep their own licences: libmpv, ffmpeg, the NDI runtime, yt-dlp and the Python libraries in `requirements.txt` (the Windows and macOS builds bundle libmpv and ffmpeg, the Linux packages use the system ones; every build includes yt-dlp; the NDI runtime is not bundled in the app; `extras/macos/libNDI_5.5.3_for_Mac.pkg` is NDI's own unmodified installer, under NDI's licence shown by the installer). NDI® is a registered trademark of Vizrt NV. Spotify audio is never downloaded: the app reads track titles and looks the songs up on YouTube.

Created by Tiago Ventura.

---

## Português

Leitor multimédia para Windows, macOS e Linux pensado para espetáculos, eventos e instalações audiovisuais: uma janela de controlo e vários outputs independentes em ecrãs inteiros diferentes.

Versão atual: **Release Candidate 13** (build v5.38.334).

A app tem duas interfaces com as mesmas funcionalidades: a clássica (Tk, a principal) e uma nova em Qt 6, ainda em acabamento (o pacote Windows «…-qt6.zip» arranca em Qt 6). As duas usam o mesmo motor multimédia e os mesmos ficheiros de show `.mmp`, em português e inglês. A app inteira também pode ser usada num browser, no telemóvel, tablet ou noutro computador (**interface web**).

### Imagens

![Janela principal: lista (vista de miniaturas) e dois outputs a tocar](docs/img/pt/app.webp)

| Interface web (telemóvel / tablet / browser) | Composite input |
|---|---|
| ![Interface web](docs/img/pt/web.webp) | ![Definições do Composite input](docs/img/pt/composite-input.webp) |
| **Menu de contexto do output**: voltar ao áudio / vídeo original | **Preview / Program** |
| ![Menu de contexto do output](docs/img/pt/output-menu.webp) | ![Preview / Program](docs/img/pt/pp.webp) |
| **Multiview** | **Output Composto** |
| ![Multiview](docs/img/pt/multiview.webp) | ![Output Composto](docs/img/pt/composite.webp) |
| **Live Stream** | **Encaminhamento de áudio** |
| ![Live Stream](docs/img/pt/stream.webp) | ![Encaminhamento de áudio](docs/img/pt/audio.webp) |

### Funcionalidades

- **Vários outputs independentes**, cada um em ecrã inteiro num ecrã próprio, com volume, resolução, FPS, monitor de saída e transporte próprios.
- **Lista de reprodução (show)** com opções por item: próximo, repetição, fades, congelar primeira/última imagem, marcas IN/OUT, aspeto, agendamento por hora e dia da semana, grupos e shuffle.
- **Fontes**: vídeo, áudio, imagem, pastas, YouTube (vídeos, playlists, lives), Spotify (tocado via YouTube), streams ao vivo (HLS, DASH, RTSP, SRT, RTMP, UDP), entradas RTMP e NDI, dispositivos de captura, captura de ecrã / janela, um output como input («Output as Input»), slideshows, contagens decrescentes e teleponto.
- **Composite input**: um input que mostra o vídeo de uma fonte e toca o áudio de outra (cada uma um item da lista ou um ficheiro / endereço que não está nela); as duas podem ser trocadas com ele no ar.
- **Só o áudio / só o vídeo** de um item no seu output e menu de contexto nas janelas de output para **voltar ao áudio ou ao vídeo original**.
- **Picture-in-Picture**: 4 camadas de PiP por output, em ecrã inteiro ou com tamanho e posição próprios, opacidade, fades, recorte, rotação e chave (keying).
- **Multiview** e **Output Composto**: recorte, rotação, corner pin, edge blend e canvas único.
- **Encaminhamento de áudio** estilo Dante Controller (WASAPI, DirectSound, MME, WDM-KS e ASIO).
- **Saída NDI** de cada output e **entrada NDI** com pré-visualização.
- **LEDWALL**: controlo de processadores LED NovaStar (brilho, imagem, fonte de entrada, padrões de teste, presets), também pelos triggers.
- **Single Audio Source** por output e, por item, ganho, EQ, AGC e efeitos VST.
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
- **Interface web**: a lista, os outputs, os menus e as janelas da própria app num browser (também em `mmp.local`), com envio de ficheiros a partir do telemóvel ou tablet; uma janela aberta no browser fica no browser e uma aberta na app fica na app.
- Gravação (com o nome de ficheiro que escolheres), câmara virtual ("MMP - Virtual Camera", Windows), videochamada, padrões de teste, anular / refazer com histórico de ações e uma API HTTP com [módulo próprio para Bitfocus Companion](companion-module/).
- Os processos auxiliares (ffmpeg, yt-dlp…) fecham juntamente com a app.

### Transferir

As versões prontas a usar são compiladas automaticamente pelo GitHub Actions em cada novo build e publicadas em [Releases](https://github.com/tiagoventura7/multi-monitor-player/releases):

| Sistema | Ficheiro |
|---|---|
| Windows 10/11 x64 — instalador | `…-windows-x64-installer.zip` (setup .exe: menu Iniciar, atalho no ambiente de trabalho, desinstalador) |
| Windows 10/11 x64 — portable | `Multi-Monitor-Player-Portable-…-windows-x64.zip` (descompactar e abrir; inclui libmpv, ffmpeg e yt-dlp) |
| Windows 10/11 x64 — portable, interface Qt 6 | `Multi-Monitor-Player-Portable-…-windows-x64-qt6.zip` (a mesma app, a arrancar na interface Qt 6) |
| macOS Intel, 11 Big Sur ou mais recente | `…-macos-intel.dmg` |
| macOS Apple Silicon | `…-macos-apple-silicon.dmg` |
| Ubuntu 22.04 ou mais recente | `…-ubuntu-amd64.deb` |
| Debian 12 ou mais recente | `…-debian-amd64.deb` |

- **macOS**: as apps não estão assinadas com conta de programador Apple. Da primeira vez, botão direito na app → Abrir. No macOS 11–13 o arrastar e largar de ficheiros não está disponível e a videochamada pode não funcionar.
- **Linux**: instala com `sudo apt install ./ficheiro.deb` — instala também a libmpv e o ffmpeg do sistema.

### Código-fonte

O código-fonte da app não é público. Este repositório tem as releases, o site (`docs/`), as notas de cada versão (`release-notes/`), o script do instalador Windows e o módulo do Companion. Usa as versões publicadas em **Releases** (instalador ou portátil para Windows, .dmg para macOS e .deb para Linux).

### Estado

**Release Candidate 1**: as funcionalidades da primeira versão estão completas e agora em teste. Testado pelo autor em Windows; as versões macOS e Linux ainda estão a ser testadas. A captura por Media Foundation, a captura de ecrã e de janela, a câmara virtual e os codificadores NVENC / AMF / QuickSync são, por agora, só de Windows. Algumas funcionalidades ainda não foram validadas em todo o tipo de equipamento (dispositivos ASIO, renderização de edge blend e corner pin, failover com falhas de rede reais). As alterações de cada versão estão em [release-notes/](release-notes/) e em cada release.

### Registos e problemas

A app escreve `player_logs/player.log`: no Windows junto ao programa, no macOS em `~/Library/Application Support/Multi-Monitor Player/player_logs`, no Linux (.deb instalado) em `~/.local/share/multi-monitor-player/player_logs`. Ao reportar um problema, abre um Issue no GitHub e anexa esse ficheiro (confirma antes que não contém nada que não queiras partilhar, como endereços IP ou nomes de ficheiros).

### Licença e componentes de terceiros

Os ficheiros deste repositório (site, script do instalador, módulo do Companion) estão sob a licença MIT (ver `LICENSE`). Os componentes externos não fazem parte do código da app e têm as suas próprias licenças: libmpv, ffmpeg, o runtime NDI, o yt-dlp e as bibliotecas Python do `requirements.txt` (as versões Windows e macOS incluem a libmpv e o ffmpeg, os pacotes Linux usam os do sistema; todas incluem o yt-dlp; o runtime NDI não vem dentro da app; `extras/macos/libNDI_5.5.3_for_Mac.pkg` é o instalador original da NDI, sem alterações, com a licença da NDI mostrada pelo instalador). NDI® é uma marca registada da Vizrt NV. O áudio do Spotify nunca é descarregado: a app lê os títulos e procura as músicas no YouTube.

Criado por Tiago Ventura.
