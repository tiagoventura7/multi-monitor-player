# Beta V0.98

## Português

**Triggers com várias condições e várias ações (Tk e Qt6)**
- Por baixo da linha «Quando / Qual / Estado / Valor» há um botão «＋ E / OU». Cada clique acrescenta mais uma condição igual.
  - **E**: todas as condições ligadas têm de ser verdade.
  - **OU**: basta uma.
  - O E conta antes do OU (A E B OU C = (A E B) OU C).
- Por baixo da linha «Ação / Alvo / Valor / Atraso» há outro «＋ E / OU». Cada clique acrescenta mais uma ação.
  - **E**: a ação corre também.
  - **OU**: só corre se a anterior falhar.
  - O atraso de cada ação conta a partir da ação anterior.
- Cada linha extra tem um ✕ para a remover. A lista mostra quantas condições e ações extra cada trigger tem.
- Os momentos (hora, data, intervalo, arranque da app, outro trigger que disparou) contam só no instante em que acontecem; os estados (item, output, live, countdown) contam enquanto duram. O trigger dispara quando o conjunto passa a verdadeiro.

**Correções nos triggers**
- Com um trigger sem nome em «Outro trigger», a janela ficava presa numa descrição sem fim. Por isso o «Qual» não mostrava os outros triggers, e subir ou descer um trigger só se via ao fechar e voltar a abrir a janela. Corrigido nas duas interfaces.
- Os números dos triggers ficam sempre 1, 2, 3… pela ordem da lista; ao mover um trigger, é ele que muda de lugar.

**Countdown: uma só ação por opção**
- Os pares de ações ligado/desligado passam a ser uma só ação com o valor «on» ou «off»: fundo transparente, negativo, nome, hora, data, dia da semana, anel, Tension, vermelho no zero e começar ao reproduzir.
  - Também se aceita ligado/desligado, sim/não, 1/0 e «alternar».
- «Contar para baixo / cima» passa a ser uma ação com o valor «baixo» ou «cima».
- Os triggers guardados com as ações antigas são convertidos automaticamente.

**Ativar / desativar itens**
- A caixa ☑ e a opção do menu de contexto estão sincronizadas.
  - O menu mostra «Ativo» com ☑ quando o item está ativo e ☐ quando está desativado, como a caixa da lista; um clique troca.
  - A coluna do número fica alinhada à esquerda, para o clique na caixa acertar sempre.
  - Na Qt6, o clique na caixa usa a posição real do clique.

## English

**Triggers with several conditions and several actions (Tk and Qt6)**
- Under the «When / Which / State / Value» row there is a «＋ AND / OR» button. Each click adds one more condition like it.
  - **AND**: all joined conditions must be true.
  - **OR**: one is enough.
  - AND counts before OR (A AND B OR C = (A AND B) OR C).
- Under the «Action / Target / Value / Delay» row there is another «＋ AND / OR». Each click adds one more action.
  - **AND**: the action runs too.
  - **OR**: it runs only if the previous one failed.
  - Each action's delay counts from the previous action.
- Each extra row has a ✕ to remove it. The list shows how many extra conditions and actions each trigger has.
- Moments (time, date, interval, app start, another trigger fired) count only at the instant they happen; states (item, output, live, countdown) count while they last. The trigger fires when the whole becomes true.

**Trigger fixes**
- An unnamed trigger on «Another trigger» made the window loop forever on its description. That is why «Which» did not list the other triggers, and moving a trigger up or down only showed after closing and reopening the window. Fixed in both interfaces.
- Trigger numbers always stay 1, 2, 3… in list order; moving a trigger changes its place.

**Countdown: one action per option**
- The on/off action pairs are now one action each, with the value «on» or «off»: transparent background, negative, name, time of day, date, day of week, ring, Tension, red at zero and start on play.
  - ligado/desligado, sim/não, 1/0 and «toggle» are accepted too.
- «Count down / up» is now one action with the value «down» or «up».
- Triggers saved with the old actions are converted automatically.

**Enable / disable items**
- The ☑ box and the context-menu option are in sync.
  - The menu shows «Enabled» with ☑ when the item is on and ☐ when it is off, like the list's box; a click switches it.
  - The number column is left-aligned so a click on the box always hits it.
  - In Qt6, the click on the box uses the real click position.
