# Release Candidate 3

## Português

**PiP: Input Transform**
- O Input Transform de um item (rodar, espelhar, escalar, cortar) não se aplicava quando o item tocava num PiP: o PiP mostrava a imagem original. Agora o PiP mostra a imagem transformada, tal como um output.
- Mudar o Input Transform de um item que está num PiP aplica-se logo nesse PiP.
- O recorte, a rotação e o keying do próprio PiP aplicam-se depois, por cima do Input Transform.
- Vale também para o PiP em janela própria (computadores sem OpenGL). Na interface Qt 6 já funcionava.

## English

**PiP: Input Transform**
- An item's Input Transform (rotate, mirror, scale, cut) was not applied when the item played in a PiP: the PiP showed the original picture. The PiP now shows the transformed picture, as an output does.
- Changing the Input Transform of an item that is in a PiP takes effect at once in that PiP.
- The PiP's own crop, rotation and keying are applied afterwards, on top of the Input Transform.
- This also applies to the PiP in its own window (computers without OpenGL). The Qt 6 interface already did this.
