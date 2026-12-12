## Novidades da Beta V0.17

**Atualizações**
- **Sobre › Atualizar app**: a app procura versões novas no GitHub (20 s depois de abrir e de 6 em 6 horas). Quando há uma, o botão **Sobre pisca**; em «Atualizar app» a versão nova é transferida, a app fecha, é instalada no lugar desta e abre de novo sozinha (Windows: .zip; macOS: .dmg; Linux: .deb com a permissão de administrador; a correr com Python: o player.py).
- Checkbox **«Receber Pré-Releases para testes»** (ligada por defeito nas versões Beta).

**Outputs**
- Monitor do output e «Janela maior»: no Windows a janela OpenGL dentro da app passa a ser apresentada ao ritmo do compositor do ambiente de trabalho (DwmFlush) em vez do vsync do driver, que numa janela-filha não acerta com o ecrã. Quando o monitor é mostrado por imagens do Tk, o pequeno segue o fps do output (até 30) e o log diz qual dos dois modos está a ser usado.
- Corrigido um erro do compositor (divisão por zero) quando o monitor fechava a meio de uma leitura.

**Gravação**
- A gravação já não começa atrasada e depois «acelera»: quando o codificador atrasa (ao arrancar), as frames em falta levam a imagem mais recente em vez das antigas em fila. O relógio só começa com a primeira imagem real (sem preto no início). Com o compositor grava ao fps escolhido até 60 (era no máximo 30 imagens novas por segundo).

**Countdown**
- **Passagem de ano**: o fundo começa sem fogo de artifício; os fogos aparecem só ao chegar a 00:00.
- As cenas são desenhadas ao fps do output (até 60) e o desenho por cima deixou de ser refeito várias vezes por segundo (mpv redesenhava sem necessidade).

## What's new in Beta V0.17

**Updates**
- **About › Update app**: the app looks for new versions on GitHub (20 s after opening and every 6 hours). When there is one, the **About button blinks**; «Update app» downloads it, the app closes, the new version is installed in place of this one and the app opens again by itself (Windows: .zip; macOS: .dmg; Linux: .deb with administrator permission; run with Python: player.py).
- **«Receive Pre-Releases for testing»** checkbox (on by default in Beta versions).

**Outputs**
- Output monitor and «Bigger window»: on Windows the OpenGL window inside the app is now presented at the desktop compositor's pace (DwmFlush) instead of the driver's vsync, which in a child window is out of step with the screen. When the monitor is shown through Tk pictures, the small one follows the output's fps (up to 30), and the log says which mode is in use.
- Fixed a compositor error (division by zero) when the monitor closed in the middle of a read-back.

**Recording**
- Recording no longer starts late and then «speeds up»: when the encoder falls behind (while starting), the missing frames get the newest picture instead of the old queued ones. The clock only starts with the first real picture (no black at the start). With the compositor it records at the chosen fps up to 60 (it was at most 30 new pictures a second).

**Countdown**
- **New Year's Eve**: the background starts without fireworks; they only appear when 00:00 is reached.
- The scenes are drawn at the output's fps (up to 60) and the overlay is no longer redrawn several times a second (mpv was redrawing for nothing).
