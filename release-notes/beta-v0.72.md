# Beta V0.72 — Tk default while the Qt6 migration continues / Tk predefinido durante a migração Qt6

## PT
- **Interface Tk estável predefinida**: `python player.py` abre agora a interface Tk. `python player.py --classic` continua disponível como alias compatível.
- **Qt6 experimental e opcional**: inicia com `python player.py --qt`. A migração continua; o monitor de pré-visualização, a contagem decrescente nos outputs e a verificação de hardware ao arrancar podem não funcionar de forma fiável. Usa Tk para essas funções.
- O motor multimédia e o formato de shows `.mmp` são partilhados pelas duas interfaces.

## EN
- **Stable Tk interface by default**: `python player.py` now opens Tk. `python player.py --classic` remains available as a backwards-compatible alias.
- **Experimental, opt-in Qt6**: launch with `python player.py --qt`. The migration is ongoing; the preview monitor, output countdown and start-up hardware check may be unreliable. Use Tk for these functions.
- Both interfaces share the media engine and `.mmp` show format.
