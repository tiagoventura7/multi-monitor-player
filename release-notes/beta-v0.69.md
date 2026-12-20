# Beta V0.69 — Qt6 parity and playback refinements / Paridade Qt6 e melhorias de reprodução

This release continues the Qt6 parity work, with expanded source controls and more complete cleanup/reload behavior across outputs, PiP, Preview and Composite.

## PT
- **Controlos Qt6**: menus de contexto e ações em lote ampliados, incluindo atribuição de PiP, encaminhamento para outputs e opções de descodificação.
- **Fontes**: configuração e ações melhoradas para capturas, streams, NDI e shaders ISF; opções de qualidade e legendas YouTube também disponíveis.
- **Reprodução e imagem**: ajustes de opacidade e transformação aplicados às instâncias ativas, com recarregamento sem disparar ações de reprodução simultânea.
- **Remoção e feeds**: ao remover itens, o Qt6 limpa instâncias ativas e referências guardadas; a gestão de feeds cobre Composite e Preview/inspector e protege a reprodução direta de câmaras.

## EN
- **Qt6 controls**: expanded context menus and bulk actions, including PiP assignment, output routing, and decoder options.
- **Sources**: improved setup and actions for captures, streams, NDI, and ISF shaders; YouTube quality and subtitle controls are also available.
- **Playback and image**: opacity and transform updates reach active instances, with reloads that avoid firing simultaneous-playback actions.
- **Removal and feeds**: deleting items cleans up active Qt instances and saved references; feed handling covers Composite and Preview/inspector while protecting direct-camera playback.
