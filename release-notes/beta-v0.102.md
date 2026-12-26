# Beta V0.102

## Português

**PiPs ligados mas invisíveis (opacidade 0)**
- O «fade in» de um PiP só arrancava quando o mpv indicava a posição ou o formato da imagem. Um countdown ou uma entrada ao vivo podem não indicar nenhum dos dois. O PiP ficava ligado (verde na lista) mas a 0 % de opacidade: invisível.
- Agora o «fade in» arranca também logo que o PiP tem a primeira imagem desenhada.
- A vigilância dos PiPs passa a contar um PiP desenhado quase sem opacidade como «não visível». Repara-o à mesma: força o «fade in» e repõe a opacidade do leitor se estiver a 0.
- Se a opacidade do próprio PiP nas Definições de PiP estiver a 0, isso é indicado no player.log.

## English

**PiPs on but invisible (0 opacity)**
- A PiP's fade in only started once mpv reported a position or the picture's aspect. A countdown or a live input may report neither. The PiP stayed on (green in the list) but at 0 % opacity: invisible.
- The fade in now also starts as soon as the PiP has drawn its first picture.
- The PiP watchdog now counts a PiP drawn at almost no opacity as «not visible». It fixes it all the same: forces the fade in and resets the player's opacity if it is 0.
- If the PiP's own opacity in PiP Settings is 0, player.log says so.
