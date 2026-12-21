# Beta V0.70 — Qt6 countdown, startup and parity refinements / Melhorias de contagens, arranque e paridade Qt6

## PT
- **Contagem e pré-visualização**: corrigida a escala da posição X/Y para as coordenadas de referência 1280×720; o painel inclui uma pré-visualização interativa de 320×180, com arrastar para posicionar e cenas animadas Countdown Arena quando disponíveis.
- **Arranque Qt6**: adicionados o ecrã de verificação do computador, o menu de boas-vindas (Novo / Abrir / Último show), a configuração inicial pendente e os avisos de cópia duplicada e de OpenGL para cenas animadas. `--no-splash` continua a funcionar.
- **Layers e Presets**: o Main liga um output desligado e os PiPs de uma coluna começam após a inicialização; aplicar um preset reutiliza os PiPs que já correspondem aos itens de destino.
- **Remoção**: a ação Remover dos menus de contexto usa os IDs selecionados ao abrir o menu, evitando perder a seleção quando o menu recebe o foco; remover uma contagem também fecha o respetivo painel e liberta a pré-visualização.

## EN
- **Countdown and preview**: corrected X/Y position scaling to the 1280×720 reference coordinates; the settings panel now has an interactive 320×180 preview with drag-to-position and live Countdown Arena scenes when available.
- **Qt6 startup**: added the computer-check splash, a Welcome menu (New / Open / Last show), pending first-run setup, and duplicate-instance and animated-scene OpenGL notices. `--no-splash` remains supported.
- **Layers and Presets**: Main turns on a disabled output and column PiPs start after output initialization; applying a preset reuses live PiPs that already match target items.
- **Removal**: context-menu Remove uses the selected item IDs captured when the menu opened, so focus changes cannot lose the selection; removing a countdown also closes its panel and releases its preview feed.
