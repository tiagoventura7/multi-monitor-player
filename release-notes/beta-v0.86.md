# Beta V0.86

## Português

**Janela dos triggers**
- Ao abrir, a janela mostra o editor inteiro: a linha «Ação» já não fica cortada no fundo. A lista de triggers ocupa o espaço que sobra.
- Novo botão **Atualizar** (Update), que guarda no trigger selecionado as definições escolhidas no editor.
  - As alterações no editor já não são aplicadas logo; aparece «Alterações por aplicar» e o botão fica destacado.
- **Adicionar** cria um trigger novo com as definições que estão no editor.
- **Duplicar** (Duplicate) copia o trigger selecionado.
- O visto «Ativo» na lista continua a funcionar de imediato.

**Countdown e triggers**
- O countdown já não para quando um trigger lhe muda uma definição (fundo transparente, tema, texto no fim, resolução) enquanto está num PiP ou sozinho num output. Acontecia com os temas de cena (Countdown Arena).
  - Ao mudar a transparência, a cena muda de formato de imagem e fecha as ligações. A app voltava a ligar-se cedo demais, e o PiP ficava sem imagem e era desligado.
  - Agora espera pelo formato novo da cena antes de voltar a ligar.
- Vários triggers que mudam o mesmo countdown ao mesmo tempo são juntos numa só recarga. Antes, as recargas atropelavam-se e o output podia ficar a preto.
- Um PiP com um countdown nunca é desligado por ficar uns instantes sem imagem: a imagem do countdown volta a abrir sozinha.

## English

**Triggers window**
- When opened, the window shows the whole editor: the "Action" row is no longer cut off at the bottom. The trigger list takes the space that is left.
- New **Update** button, which stores the editor's settings in the selected trigger.
  - Changes in the editor are no longer applied straight away; "Unsaved changes" shows and the button is highlighted.
- **Add** makes a new trigger with the settings in the editor.
- **Duplicate** copies the selected trigger.
- The "On" tick in the list still works at once.

**Countdown and triggers**
- The countdown no longer stops when a trigger changes one of its settings (transparent background, theme, end text, resolution) while it is in a PiP or alone on an output. This happened with scene themes (Countdown Arena).
  - Changing transparency switches the scene's picture format and closes its connections. The app reconnected too early, and the PiP lost its picture and was switched off.
  - It now waits for the scene's new format before reconnecting.
- Several triggers that change the same countdown at the same moment are gathered into a single reload. Before, the reloads overlapped and the output could go black.
- A PiP with a countdown is never switched off for losing its picture for a moment: the countdown's picture reopens by itself.
