# Beta V0.75 (build v5.38.273)

## Português

Ajustes pedidos para as duas interfaces (clássica e Qt6). A interface clássica continua a ser a interface por defeito.

**Vista Camadas**
- O que um output já está a reproduzir ocupa os espaços da sua camada. O item principal vai para a linha Main e cada PiP para a linha do seu PiP, no primeiro espaço livre (com uma coluna nova se estiverem todos ocupados). Isto vale para o que foi lançado da lista, de outra vista ou do Companion.
- As miniaturas reproduzem o seu conteúdo:
  - um vídeo mostra imagens espalhadas ao longo dele, umas atrás das outras, e um clip no ar mostra o ponto onde o output vai;
  - um slideshow mostra os seus slides;
  - o countdown, o teleponto, o ISF, as câmaras e o NDI mostram a imagem ao vivo.
- As miniaturas animadas são criadas uma vez, em segundo plano, e ficam em cache.

**Vista Preview/Program**
- Os recursos do computador (CPU, GPU, RAM, rede, disco) aparecem em baixo, logo por baixo das opções Saída NDI, MMP - Virtual Camera, etc.

**Countdown, Teleponto, ISF e Slideshow**
- Cada um tem agora um campo Resolução com resoluções predefinidas (1920x1080, 1280x720, 2560x1440, 3840x2160, 854x480, 1080x1920, 720x1280, 1080x1080, 1024x1024).
- A resolução é totalmente personalizável, como nos outputs: escreve-se qualquer largura x altura (por exemplo 1366x768, 1000x1000, 2048x858 ou 1080x1350, de 1 a 16384) e carrega-se em Enter, e fica guardada tal como foi escrita. Um texto que não seja largura x altura é recusado.
- 1920x1080 é a resolução predefinida dos novos itens.

**Interface Qt6**
- A caixa «Áudio Out» dos outputs mostra o texto todo.

## English

Requested adjustments for both interfaces (classic and Qt6). The classic interface is still the default.

**Layers view**
- What an output is already playing fills its layer's slots. The main item goes to the Main row and each PiP to its PiP row, in the first free slot (with a new column when they are all taken). This applies to items played from the list, from another view or from Companion.
- The thumbnails play their content:
  - a video shows pictures spread over it, one after the other, and a clip on air shows the point its output has reached;
  - a slideshow shows its slides;
  - the countdown, teleprompter, ISF, cameras and NDI show their live picture.
- The animated thumbnails are made once, in the background, and cached.

**Preview/Program view**
- The computer's resources (CPU, GPU, RAM, network, disk) show at the bottom, right under the NDI output, MMP - Virtual Camera, etc. options.

**Countdown, Teleprompter, ISF and Slideshow**
- Each now has a Resolution box with preset resolutions (1920x1080, 1280x720, 2560x1440, 3840x2160, 854x480, 1080x1920, 720x1280, 1080x1080, 1024x1024).
- The resolution is fully customisable, as for the outputs: type any width x height (for example 1366x768, 1000x1000, 2048x858 or 1080x1350, from 1 to 16384) and press Enter, and it is kept exactly as typed. A text that is not width x height is refused.
- 1920x1080 is the default resolution for new items.

**Qt6 interface**
- The outputs' «Audio Out» box shows its whole text.
