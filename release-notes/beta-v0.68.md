# Beta V0.68 — Qt6 becomes the default / Qt6 passa a interface principal

The Qt6 interface is now the default when starting `player.py`. The former Tk interface remains available with `--classic`; `--qt` is still accepted for compatibility.

## PT
- **Interface principal Qt6**: abre por defeito; a interface Tk fica disponível com `--classic`. O argumento `--qt` continua aceite.
- **Linha do tempo e marcadores**: comentários em marcadores, navegação para o marcador anterior/seguinte, menu de contexto, indicação visual do loop A/B e forma de onda no preview de ficheiros locais com áudio.
- **Presets**: a lista de fontes alterna entre itens e outputs; é possível arrastar um output para o Preview ou Program.
- **Companion**: a variável `outN_engine` identifica também o renderer Qt.
- **Instalação e builds**: Qt6 incluído nas dependências e nos pacotes; o atalho Windows «Classic Tk» abre a alternativa de compatibilidade.

## EN
- **Qt6 primary interface**: starts by default; the Tk interface remains available with `--classic`. The `--qt` argument is still accepted.
- **Timeline and markers**: marker comments, previous/next marker navigation, a context menu, an A/B loop indicator, and a waveform in the preview for local files with audio.
- **Presets**: the source list switches between items and outputs; outputs can be dragged to Preview or Program.
- **Companion**: the `outN_engine` variable now identifies the Qt renderer as well.
- **Installation and builds**: Qt6 is included in the dependencies and packages; the Windows «Classic Tk» shortcut opens the compatibility interface.
