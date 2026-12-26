# Beta V0.100

## Português

**PiPs que ficavam ligados sem aparecer (interface clássica)**
- Cada PiP passa a ser vigiado. Se estiver ligado e não for desenhado durante 4 segundos, ou for desenhado sem imagem, a app corrige sozinha:
  - volta a ligar o leitor do PiP ao compositor, se tiver sido desligado;
  - repõe a camada do PiP, se tiver sido perdida;
  - lê o formato da imagem diretamente do mpv, se não tiver chegado;
  - força o «fade in», se não tiver arrancado;
  - se nada disto resultar, volta a tocar o item nesse PiP uma vez. Um ficheiro carregado antes de o contexto de desenho do leitor estar pronto tem som mas nunca imagem, até ser carregado outra vez.
- Fica uma linha no player.log com o estado completo do PiP e o que foi corrigido, para diagnóstico.

## English

**PiPs that stayed on without showing (classic interface)**
- Each PiP is now watched. If it is on but not drawn for 4 seconds, or drawn with no picture, the app fixes it on its own:
  - puts the PiP's player back in the compositor, if it had been taken out;
  - sets the PiP layer again, if it had been lost;
  - reads the picture's aspect straight from mpv, if it had not arrived;
  - forces the fade in, if it had not started;
  - if none of that helps, plays the item again in that PiP once. A file loaded before the player's render context was ready has sound but never a picture until it is loaded again.
- A line in player.log records the PiP's full state and what was fixed, for diagnosis.
