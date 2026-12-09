## Novidades da Beta V0.10

**PiPs — Chroma Key e Luma Key**
- Nova secção **Chave (keying)** nas PiP Settings: *Sem chave*, **Chroma Key** ou **Luma Key**.
- Chroma Key: cor da chave (seletor ou botões rápidos **G** verde / **B** azul), **Semelhança**, **Suavidade** (borda) e **Spill** (tira o reflexo da cor da chave nas bordas).
- Luma Key: **limiar** e **suavidade**; tira as partes escuras, ou as claras com «Luma invertido».
- Feito na GPU (shader), no compositor do motor de 2 decks; fica guardado no show.

**Lista de itens — coluna «Opacity»**
- Nova coluna **Opacity** (0–100 %), também com «Outro…» para um valor à escolha; aplica-se aos itens selecionados.
- O item é desenhado sobre preto com essa opacidade (no output principal e nos PiPs). Funciona com o motor de **2 decks**.

**Correções**
- **Fade in / Fade out deixavam o output a preto**: com 2 decks, o deck que acabava um fade out ficava com o brilho a -100 e esse valor era copiado para o deck seguinte — o próximo item tocava a preto. O brilho já não é copiado entre decks e é verificado em cada ciclo.

## What's new in Beta V0.10

**PiPs — Chroma Key and Luma Key**
- New **Keying** section in PiP Settings: *No key*, **Chroma Key** or **Luma Key**.
- Chroma Key: key colour (picker or quick **G** green / **B** blue buttons), **Similarity**, **Smoothness** (edge) and **Spill** (removes the key colour's cast on the edges).
- Luma Key: **threshold** and **softness**; removes the dark parts, or the bright ones with «Inverted luma».
- Done on the GPU (shader) in the 2-deck engine's compositor; saved in the show.

**Item list — «Opacity» column**
- New **Opacity** column (0–100 %), with «Other…» for any value; applies to the selected items.
- The item is drawn over black with that opacity (main output and PiPs). Works with the **2-deck** engine.

**Fixes**
- **Fade in / Fade out left the output black**: with 2 decks, the deck that ended a fade out kept its brightness at -100 and that value was copied to the next deck — the next item played black. Brightness is no longer copied between decks and is checked every cycle.
