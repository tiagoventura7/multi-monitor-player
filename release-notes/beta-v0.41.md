# Beta V0.41 (build v5.38.239)

## Português
**Correções da versão instalada (instalador do Windows)**
- **Logs, miniaturas, câmara virtual e videochamada**: instalada em «C:\Programas», a app não tinha permissão para escrever na sua própria pasta. Por isso:
  - a pasta de logs não era criada;
  - as miniaturas dos vídeos não eram guardadas;
  - a instalação da «MMP - Virtual Camera» falhava;
  - o link da videochamada dava «Falta de permissões».

  A versão instalada passa a guardar logs, cache, câmara virtual e ferramentas em `%LOCALAPPDATA%\Multi-Monitor Player`. A versão Portable continua a guardar tudo ao lado do programa.
- **Desinstalação**:
  - remove as câmaras e microfones virtuais da app e a regra da firewall;
  - no fim, pergunta numa caixa de confirmação se também quer apagar os dados guardados noutras pastas do sistema (definições, cache, logs, contas, ferramentas), com a lista das pastas. Por defeito, mantém tudo.
- **Preview/Program**: o separador «Todos (n)» mostrava 0 itens com a lista cheia.

**Textos em português**
- «Predefinições» passa a «Presets», o termo usado em audiovisuais (vista, botões, mensagens; também o preset do codificador x264/x265).
- Vista Presets: «Novo preset a partir do Program» e «Substituir preset pelo Program».

## English
**Fixes for the installed version (Windows installer)**
- **Logs, thumbnails, virtual camera and video-call**: installed in «C:\Program Files», the app could not write to its own folder. As a result:
  - the logs folder was not created;
  - video thumbnails were not saved;
  - installing «MMP - Virtual Camera» failed;
  - the video-call link gave a «permission» error.

  The installed version now keeps logs, cache, the virtual camera and tools in `%LOCALAPPDATA%\Multi-Monitor Player`. The Portable version still keeps everything beside the program.
- **Uninstall**:
  - removes the app's virtual cameras and microphones and its firewall rule;
  - at the end, a confirmation box asks whether to also delete the data saved in other folders of the computer (settings, cache, logs, accounts, tools), listing those folders. By default everything is kept.
- **Preview/Program**: the «All (n)» tab showed 0 items with a full list.

**Portuguese texts**
- «Predefinições» becomes «Presets», the term used in AV work (view, buttons, messages; also the x264/x265 encoder preset).
- Presets view: «Novo preset a partir do Program» and «Substituir preset pelo Program».
