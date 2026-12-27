# Beta V0.105

## Português

**A reprodução nos outputs tem prioridade sobre a interface (sem engasgos ao fazer scroll ou abrir janelas)**
- Cada imagem de um output são centenas de chamadas curtas de OpenGL. Antes, cada uma largava o "cadeado" do Python e esperava por ele de novo (até 5 ms) sempre que a interface estava a trabalhar: o output engasgava enquanto se fazia scroll ou se abria uma janela.
- Agora as chamadas de OpenGL mantêm o cadeado e cada imagem é desenhada de seguida. Num teste com a interface sempre ocupada, o output passou de metade das imagens para quase todas.
- O cadeado do Python passa entre partes da app a cada 1 ms (antes 5 ms).
- Em Windows, as partes que desenham os outputs têm prioridade alta no processador e ficam registadas no agendador multimédia do Windows ("Playback").
- A recolha de memória já não pára a app meio segundo de minuto a minuto. No registo de um PC com Windows isso causava um engasgo de 0,55 s em todos os outputs, a cada minuto. Os objetos de longa duração ficam de fora da recolha, que passa a ser curta.
- Ao fazer scroll na lista (interface clássica), os elementos de cada linha são reposicionados no máximo cerca de 25 vezes por segundo, e não a cada passo da roda do rato.
- Nas duas interfaces (Tk e Qt6).

## English

**Playback on the outputs takes priority over the interface (no stutters when scrolling or opening windows)**
- Each picture of an output is hundreds of short OpenGL calls. Before, each one let go of Python's lock and waited for it again (up to 5 ms) whenever the interface was working: the output stuttered while scrolling or opening a window.
- OpenGL calls now keep the lock and each picture is drawn in one go. In a test with the interface always busy, the output went from half its pictures to nearly all of them.
- Python's lock passes between parts of the app every 1 ms (was 5 ms).
- On Windows, the parts that draw the outputs get high processor priority and are registered with Windows' multimedia scheduler ("Playback").
- Memory collection no longer stops the app for half a second every minute. In the log of a Windows PC that caused a 0.55 s stutter on every output, every minute. Long-lived objects are left out of the collection, which is now short.
- When scrolling the list (classic interface), each row's widgets are placed at most about 25 times a second, not on every step of the mouse wheel.
- In both interfaces (Tk and Qt6).
