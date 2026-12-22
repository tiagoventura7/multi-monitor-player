# Beta V0.74 (build v5.38.272)

## Português

Correções da interface Qt6, encontradas ao testá-la num PC com Windows. A interface clássica (Tk) continua a ser a interface por defeito.

- **Mudança de idioma:** todos os textos passam para o novo idioma, como na interface clássica. Antes ficavam no idioma de arranque, por exemplo nos cartões dos outputs (Estatísticas, Mostrar rato, Transmitir, Gravar, Filtro de redimensionamento, Transição, Áudio Out), nos botões dos Presets e na barra do Preview/Program.
- **Caixa «Áudio Out» do output:** o texto já não fica cortado na segunda linha.
- **Separadores** (Opções de Áudio, Acerca, etc.): passam a ter as cores do tema. No Windows apareciam brancos e sem texto legível.
- **Menu do item:** «Fade In» e «Fade Out» aparecem traduzidos (antes apareciam como «fade_in» / «fade_out»).
- **Painel de informação do item:** clicar no item já selecionado mostra os detalhes do item. Antes ficava em «Selecione um item da lista» depois de importar.
- **Título da janela** igual ao da interface clássica («Multi-Monitor Player — show»), incluindo [MAIN] / [BACKUP].
- **Mensagens de estado:** aparecem ao centro, em baixo, e já não tapam nem bloqueiam os botões de transporte.
- **Janelas e diálogos** abrem sempre dentro da área livre do ecrã, acima da barra de tarefas.
- **Encaminhamento de áudio:** deixa de registar um erro em cada arranque com o libmpv recente (formato de áudio «no»).

## English

Fixes to the Qt6 interface, found while testing it on a Windows PC. The classic (Tk) interface is still the default.

- **Language change:** every text switches to the new language, as in the classic interface. Before, some texts stayed in the start-up language, for example on the output cards (Statistics, Show Mouse, Live Stream, Record, Resize filter, Transition, Audio Out), on the Presets buttons and on the Preview/Program bar.
- **Output «Audio Out» box:** its text is no longer cut off on the second line.
- **Tabs** (Audio Options, About, etc.): they now use the theme colours. On Windows they were white, with text that could not be read.
- **Item menu:** «Fade In» and «Fade Out» are translated (they showed as «fade_in» / «fade_out»).
- **Item info panel:** clicking the item that is already selected now shows its details. Before, the panel stayed on «Select an item from the list» after an import.
- **Window title** is the same as in the classic interface («Multi-Monitor Player — show»), including [MAIN] / [BACKUP].
- **Status notes:** they show at the bottom centre and no longer cover or block the transport buttons.
- **Windows and dialogs** always open inside the screen's free area, above the taskbar.
- **Audio routing:** it no longer logs an error on every start with recent libmpv (audio format «no»).
