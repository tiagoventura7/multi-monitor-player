# Beta V0.44 (build v5.38.242)

## Português
**Interface mais rápida durante a reprodução** (medido com o medidor de lentidão da V0.42, com os vídeos 4K de teste a tocar em 2 outputs):
- **Registo de chamadas ao mpv** (`last_calls.log`): o ficheiro era aberto, verificado e fechado a cada comando enviado ao mpv, dezenas de vezes por segundo, e no Windows cada fecho é verificado pelo antivírus. Passa a ficar aberto e a escrever linha a linha (continua a sobreviver a uma falha da app).
- **Leituras ao mpv no ciclo de 30 ms de cada output** (posição, duração, pausa, fim): passam a usar os valores que o mpv comunica quando mudam (em vez de perguntar a cada ciclo e esperar pelo mpv ocupado a descodificar 4K). O fim do ficheiro continua a ser confirmado diretamente.
- **Consultas escondidas ao mpv**: as notas internas da app sobre cada player (`_yt_t0`, `_yt_tok`…) eram, quando ainda não existiam, enviadas como consulta ao mpv, uma por ciclo por output. Deixam de ser.
- **Filtro de redimensionamento**: lia duas propriedades do mpv sempre que o formato do output era aplicado, mesmo já sabendo os valores.
- **Barras de progresso na lista**: deixam de ser calculadas quando a lista não está visível (vistas Layers, Presets, Preview/Program) e reutilizam a posição durante 150 ms.
- **API / Companion / servidor web**: o estado (que lê o mpv) só é recalculado com frequência enquanto há um cliente ligado; sem clientes, 5 vezes menos.
- **Videochamada**: sem ninguém na sala e com a janela fechada, a câmara e o microfone do operador param (capturavam e codificavam 30 imagens por segundo para ninguém, a sessão toda). A sala, o link e o túnel mantêm-se; voltam a ligar-se quando entra alguém ou abres a janela.

## English
**Faster interface during playback** (measured with V0.42's slowness meter, with the 4K test videos playing on 2 outputs):
- **mpv call log** (`last_calls.log`): the file was opened, checked and closed for every command sent to mpv, dozens of times a second, and on Windows each close is checked by the antivirus. It now stays open and is written line by line (it still survives an app crash).
- **mpv reads in each output's 30 ms tick** (position, duration, pause, end): they now use the values mpv reports when they change (instead of asking on every tick and waiting for mpv busy decoding 4K). The end of file is still confirmed directly.
- **Hidden mpv queries**: the app's own notes on each player (`_yt_t0`, `_yt_tok`…) were, when not set yet, sent to mpv as a query, one per tick per output. Not any more.
- **Resize filter**: it read two mpv properties every time the output's format was applied, even when it already knew them.
- **Progress bars in the list**: no longer computed while the list is not on screen (Layers, Presets, Preview/Program views), and the position is reused for 150 ms.
- **API / Companion / web server**: the state (which reads mpv) is only rebuilt often while a client is connected; with none, 5 times less often.
- **Video-call**: with nobody in the room and its window closed, the operator's camera and microphone stop (they captured and encoded 30 pictures a second for nobody, all session long). The room, its link and the tunnel stay; they come back when someone joins or you open the window.
