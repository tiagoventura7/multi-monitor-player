# Multi-Monitor Player

**English** · [Português](#português)

## English

A media player for Windows built for shows, events and AV installations: one control window and several independent fullscreen outputs on different screens.

The interface is available in Portuguese and English (switch live, remembered between sessions).

### Features

- **Several independent outputs**, each fullscreen on its own screen, with its own volume, resolution, FPS, output monitor and transport controls.
- **Playlist (show)** with per-item options: next item, repeat, fades, freeze first/last frame, IN/OUT marks, aspect, scheduling by time of day and weekday, groups and shuffle.
- **Sources**: video, audio, images, folders, YouTube (videos, playlists, lives), Spotify (played through YouTube), RTMP, NDI, capture devices, slideshows and countdowns.
- **Multiview** and **Composite Output**: crop, rotation, corner pin, edge blend and a single merged canvas.
- **Audio routing** in the style of Dante Controller (WASAPI, DirectSound, MME, WDM-KS and ASIO).
- **NDI output** for every output and **NDI input** with live preview.
- **Main/Backup synchronisation** between two computers, with file copy and automatic failover.
- **Preview/Program view** (vMix / OBS style) with CUT, mini-windows, drag to reorder and rubber-band selection.
- **Live captures through Media Foundation** (cameras, capture cards) with low latency, shared by every window.
- **ISF (Interactive Shader Format) input**: GLSL visual effects rendered on the graphics card, with a dedicated panel.
- **Live Stream**: RTMP (×3), SRT, MPEG2-TS and *Stream to LAN* (HLS page on the local network), with x264 / x265 / NVENC / AMF / QuickSync.
- **DMX / Art-Net pixel mapping**, including moving heads (Ayrton Diablo modes).
- **Google account** sign-in (YouTube and **Google Drive** input: play from the cloud or download).
- Recording, virtual camera, video call, undo / redo with action history, web control and a Bitfocus Companion API.

### Requirements

- Windows
- Python 3.12
- **libmpv**: put `mpv-2.dll` (or `libmpv-2.dll`) next to `player.py`. Get it from https://mpv.io/installation/ (libmpv builds for Windows).
- **ffmpeg**: `ffmpeg.exe` next to `player.py` or on your `PATH`. Get it from https://ffmpeg.org/download.html
- For NDI: the NDI runtime from NDI/Vizrt (https://ndi.video/tools/) and `ndi-python`.
- For current YouTube support: Deno or Node.js installed.

### Download

Ready-to-run builds are compiled automatically by GitHub Actions for every version — Windows x64 (.zip), macOS Intel (11 Big Sur or later) and Apple Silicon (.dmg), Ubuntu 22.04+ and Debian 12+ (.deb): see [Releases](https://github.com/tiagoventura7/multi-monitor-player/releases).

### Installation (from source)

```
git clone https://github.com/tiagoventura7/multi-monitor-player.git
cd multi-monitor-player
pip install -r requirements.txt
python player.py
```

To build a standalone `.exe`, run `criar_executavel.bat` (PyInstaller).

On start-up the app checks for missing Python libraries and offers to install them. The `PLAYER_AUTOINSTALL` environment variable accepts `yes` (install without asking) or `no` (never ask).

### Status

Under active development and tested by the author on Windows. Some features have not yet been verified on every kind of hardware (ASIO devices, edge blend and corner pin rendering, failover under real network failures). The full list is in section 17 of the documentation.

### Logs and issues

The app writes `player_logs/player.log` next to the program. When reporting a problem, please open a GitHub Issue and attach that file (check first that it contains nothing you do not want to share, such as IP addresses or file names).

### Licence and third-party components

The code in this repository is released under the MIT licence (see `LICENSE`). External components are **not** included and keep their own licences: libmpv, ffmpeg, the NDI runtime, yt-dlp and the Python libraries in `requirements.txt`. Spotify audio is never downloaded: the app reads track titles and looks the songs up on YouTube.

Created by Tiago Ventura.

---

## Português

Leitor multimédia para Windows pensado para espetáculos, eventos e instalações audiovisuais: uma janela de controlo e vários outputs independentes em ecrãs inteiros diferentes.

A interface está disponível em português e inglês (muda-se em qualquer momento e fica guardada entre sessões).

### Funcionalidades

- **Vários outputs independentes**, cada um em ecrã inteiro num ecrã próprio, com volume, resolução, FPS, monitor de saída e transporte próprios.
- **Lista de reprodução (show)** com opções por item: próximo, repetição, fades, congelar primeira/última imagem, marcas IN/OUT, aspeto, agendamento por hora e dia da semana, grupos e shuffle.
- **Fontes**: vídeo, áudio, imagem, pastas, YouTube (vídeos, playlists, lives), Spotify (tocado via YouTube), RTMP, NDI, dispositivos de captura, slideshows e contagens decrescentes.
- **Multiview** e **Output Composto**: recorte, rotação, corner pin, edge blend e canvas único.
- **Encaminhamento de áudio** estilo Dante Controller (WASAPI, DirectSound, MME, WDM-KS e ASIO).
- **Saída NDI** de cada output e **entrada NDI** com pré-visualização.
- **Sincronização Main/Backup** entre dois computadores, com cópia de ficheiros e failover automático.
- **Vista Preview/Program** (estilo vMix / OBS) com CUT, mini-janelas, arrastar para reordenar e seleção por retângulo.
- **Capturas em direto via Media Foundation** (câmaras, placas de captura) com baixa latência, partilhadas por todas as janelas.
- **Input ISF (Interactive Shader Format)**: efeitos visuais GLSL desenhados pela placa gráfica, com painel próprio.
- **Live Stream**: RTMP (×3), SRT, MPEG2-TS e *Stream to LAN* (página HLS na rede local), com x264 / x265 / NVENC / AMF / QuickSync.
- **Pixel mapping DMX / Art-Net**, incluindo robots (modos Ayrton Diablo).
- Sessão com a **Conta Google** (YouTube e input **Google Drive**: reproduzir da nuvem ou transferir).
- Gravação, câmara virtual, videochamada, anular / refazer com histórico de ações, controlo web e API para Bitfocus Companion.

### Requisitos

- Windows
- Python 3.12
- **libmpv**: coloca `mpv-2.dll` (ou `libmpv-2.dll`) na mesma pasta que `player.py`. Descarrega de https://mpv.io/installation/ (builds de libmpv para Windows).
- **ffmpeg**: `ffmpeg.exe` na mesma pasta ou no `PATH`. Descarrega de https://ffmpeg.org/download.html
- Para NDI: o runtime NDI da NDI/Vizrt (https://ndi.video/tools/) e `ndi-python`.
- Para o YouTube atual: Deno ou Node.js instalados.

### Transferir

As versões prontas a usar são compiladas automaticamente pelo GitHub Actions em cada versão — Windows x64 (.zip), macOS Intel (11 Big Sur ou mais recente) e Apple Silicon (.dmg), Ubuntu 22.04+ e Debian 12+ (.deb): ver [Releases](https://github.com/tiagoventura7/multi-monitor-player/releases).

### Instalação (a partir do código)

```
git clone https://github.com/tiagoventura7/multi-monitor-player.git
cd multi-monitor-player
pip install -r requirements.txt
python player.py
```

Para criar um `.exe` independente, executa `criar_executavel.bat` (PyInstaller).

No arranque, a app verifica as bibliotecas Python em falta e oferece instalá-las. A variável de ambiente `PLAYER_AUTOINSTALL` aceita `yes` (instala sem perguntar) ou `no` (nunca pergunta).

### Estado

Em desenvolvimento ativo e testado pelo autor em Windows. Algumas funcionalidades ainda não foram validadas em todo o tipo de equipamento (dispositivos ASIO, renderização de edge blend e corner pin, failover com falhas de rede reais). A lista completa está na secção 17 da documentação.

### Registos e problemas

A app escreve `player_logs/player.log` junto ao programa. Ao reportar um problema, abre um Issue no GitHub e anexa esse ficheiro (confirma antes que não contém nada que não queiras partilhar, como endereços IP ou nomes de ficheiros).

### Licença e componentes de terceiros

O código deste repositório está sob a licença MIT (ver `LICENSE`). Os componentes externos **não** estão incluídos e têm as suas próprias licenças: libmpv, ffmpeg, o runtime NDI, o yt-dlp e as bibliotecas Python do `requirements.txt`. O áudio do Spotify nunca é descarregado: a app lê os títulos e procura as músicas no YouTube.

Criado por Tiago Ventura.
