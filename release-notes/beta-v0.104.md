# Beta V0.104

## Português

**Fechar a app termina sempre o processo**
- Ao fechar, a interface desaparecia mas um output continuava em fullscreen. O processo só terminava no Gestor de Tarefas.
- A causa: um passo do fecho ficava à espera e nunca acabava. Por exemplo, destruir a janela de um output cujo desenho ficou preso no controlador gráfico.
- Agora o fecho tem um prazo. Se o processo ainda estiver a correr 10 s depois de fechar (20 s na interface Qt6), é terminado à força. O player.log regista em que passo estava.
- Se até o Python ficar parado, o crash.log recebe onde estava cada parte da app e o processo termina logo a seguir.
- Uma gravação em curso continua a ser guardada antes de o prazo começar a contar.
- Um output cujo desenho não termina em 4 s já não bloqueia o fecho: as janelas dele desaparecem com o processo.

## English

**Closing the app always ends the process**
- On closing, the interface disappeared but an output stayed in fullscreen. The process only ended in the Task Manager.
- The cause: a step of the close waited and never finished. For example, destroying the window of an output whose drawing was stuck in the graphics driver.
- Closing now has a deadline. If the process is still running 10 s after closing (20 s in the Qt6 interface), it is ended by force. player.log notes which step it was at.
- If even Python is stuck, crash.log gets where each part of the app was and the process ends right after.
- A recording in progress is still saved before the deadline starts counting.
- An output whose drawing does not end within 4 s no longer blocks the close: its windows go with the process.
