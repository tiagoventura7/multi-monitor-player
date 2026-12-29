# Release Candidate 2

## Português

**Interface web**
- Os campos com lista e valor escrito à mão (Resolução e FPS nas definições do output, Vídeo / Áudio do Composite input…) têm agora um botão ▾ com todas as opções, como na app. Continuam a aceitar valores escritos à mão.
- Depois de remover um output e adicionar outro, os itens da lista voltavam a não reproduzir até sair e voltar a entrar na página. A causa: as imagens dos monitores dos painéis que se fechavam ou redesenhavam deixavam a ligação aberta, e o browser só abre 6 ligações à app. Agora essas ligações fecham-se logo e a interface continua a responder.
- O painel de definições de um output que foi removido fecha-se sozinho.
- Interface Qt 6: os botões só com ícone (por exemplo o ✕ de remover um output) aparecem na web com o seu símbolo.

**Companion**
- A API de controlo tem um comando novo, `/api/trigger`, que corre qualquer ação da janela de Triggers: Composite input (mudar o vídeo / o áudio), só o áudio / só o vídeo de um item, voltar ao áudio / vídeo original, PiP mostrar / esconder e Fullscreen / Manual, LEDWALL, etc.
- O estado da API indica a separação áudio / vídeo de cada output, os PiPs escondidos e os Composite inputs, e mostra o build certo.
- Módulo do Companion 2.1.0 (pasta `companion-module`): ações, feedbacks, variável `outN_split` e botões para tudo isto.

**Interface Qt 6**
- Remover um output: o leitor desse output é parado logo e fechado um momento depois; as cópias da imagem desse output (monitor web, miniaturas) param antes.

## English

**Web interface**
- Fields with a list and a typed value (Resolution and FPS in the output settings, Video / Audio of the Composite input…) now have a ▾ button with every option, as in the app. Typing a value still works.
- After removing an output and adding another, the list's items no longer played until the page was left and opened again. The cause: the monitor pictures of panels that were closed or redrawn left their connection open, and the browser opens only 6 connections to the app. These connections now close at once and the interface keeps responding.
- The settings panel of an output that was removed closes by itself.
- Qt 6 interface: icon-only buttons (e.g. the ✕ that removes an output) show their symbol in the web.

**Companion**
- The control API has a new command, `/api/trigger`, which runs any action of the Triggers window: Composite input (change the video / the audio), audio only / video only of an item, return to original audio / video, PiP show / hide and Fullscreen / Manual, LEDWALL, etc.
- The API state reports each output's audio / video split, the hidden PiPs and the Composite inputs, and shows the right build.
- Companion module 2.1.0 (`companion-module` folder): actions, feedbacks, the `outN_split` variable and buttons for all of this.

**Qt 6 interface**
- Removing an output: that output's player stops at once and is closed a moment later; the copies of that output's picture (web monitor, thumbnails) stop first.
