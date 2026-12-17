# Beta V0.65 — Qt6: Teleponto e Output Composto (fase 13) / Qt6: Teleprompter and Composite Output (phase 13)

## PT
Interface Qt6 (beta, `--qt` ou atalho «Multi-Monitor Player (Qt6 beta)»):
- **Teleponto** (Importar › Teleponto): janela igual à clássica — saída, texto com o aspeto da imagem, tipo de letra, tamanho, cores, importar documento (txt, md, pdf, docx, odt, rtf, srt), espelhos, iniciar de baixo, velocidade (negativa = para trás), rolagem automática ou manual (roda do rato / setas), Reproduzir / Parar. O texto da janela acompanha a rolagem do output. Menu do item: Painel do teleponto.
- **Output Composto**: editor com os ecrãs do canvas (marcar, rotação, bloqueio), outputs e inputs (duplo clique, botão ou arrastar para o canvas), canvas com zoom, mover a vista, cantos para redimensionar e Ctrl + canto para corner pin; propriedades do slice (posição, tamanho, recorte, fusão das margens, rotação, espelhos, ajuste da imagem, manter proporção, repor tamanho / corner pin). Ligar abre uma janela em ecrã inteiro por ecrã, com perspetiva (corner pin) e fusão suave das margens desenhadas na placa gráfica.
- Composto guardado no show no formato da interface clássica; Automações (ligar / desligar Composto) e Sincronização (o Backup segue o Composto do Main) passam a funcionar.

## EN
Qt6 interface (beta):
- **Teleprompter** (Import › Teleprompter): the classic window — output, text in the picture's look, font, size, colours, document import, mirrors, start from the bottom, speed (negative = backwards), automatic or manual scrolling, Play / Stop.
- **Composite Output**: editor with the canvas screens, outputs and inputs (double click, button or drag onto the canvas), zoomable canvas, corner resize and Ctrl + corner = corner pin, slice properties (position, size, crop, edge blend, rotation, mirrors, fit, keep aspect). On: one full-screen window per screen with perspective (corner pin) and soft edge blend drawn on the GPU.
- Composite saved in the show in the classic format; Automations and Sync now handle it.
