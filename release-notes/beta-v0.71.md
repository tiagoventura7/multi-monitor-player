# Beta V0.71 — Qt6 undo, redo and live action history / Anular, refazer e histórico de ações no Qt6

## PT
- **Anular e refazer no Qt6**: Ctrl+Z anula e Ctrl+Shift+Z ou Ctrl+Y refaz alterações na lista — adicionar/remover itens, reordenar, editar propriedades e gerir grupos. As alterações rápidas numa propriedade são agrupadas num único passo; o histórico mantém até 100 passos.
- **Histórico de ações**: o separador Histórico em Acerca de atualiza-se enquanto está aberto, mostra as ações mais recentes e inclui botões Anular, Refazer e Copiar. Os atalhos de edição próprios dos campos de texto continuam a funcionar quando um campo está focado.
- **Reprodução ativa**: mute, aspeto, transformação, opacidade, loop, cortes IN/OUT e aceleração são reaplicados às instâncias existentes; alterações de fonte recarregam apenas o item afetado, sem recriar os outputs. Itens removidos param nos outputs e pré-visualizações antes de saírem da lista.

## EN
- **Undo and redo in Qt6**: Ctrl+Z undoes and Ctrl+Shift+Z or Ctrl+Y redoes playlist changes — adding/removing items, reordering, editing properties and managing groups. Rapid edits to the same property coalesce into one step; up to 100 steps are retained.
- **Action history**: the History tab in About updates while open, lists recent actions and provides Undo, Redo and Copy buttons. Text fields keep their own editing shortcuts when focused.
- **Active playback**: mute, aspect, transform, opacity, loops, IN/OUT cuts and hardware acceleration are reapplied to existing instances; source changes reload only the affected item, not the outputs. Removed items stop in outputs and previews before leaving the list.
