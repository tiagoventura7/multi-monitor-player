# Beta V0.114

## Português

**LEDWALL: controlo de processadores de LED NovaStar em cada output**
- Cada output tem um botão novo, «LEDWALL», que abre a janela do processador de LED ligado a esse output.
- Ligação:
  - campo para o IP do processador, porta (vazio = automática) e modelo: VX Pro (VX400 / VX600 / VX1000 / VX2000 Pro), VX1000 / VX600, MCTRL660 / 600 / 300 / 4K, ou Automático (deteta o modelo);
  - «Procurar na rede»: procura processadores NovaStar (portas TCP 5200 e 15200) em todas as redes do computador e no IP de fábrica 192.168.0.10. Escolher um da lista liga a ele. Se só houver um, liga sozinho.
- «Obter do processador» lê o modelo, o firmware, o brilho, o modo de imagem, a fonte e o PiP.
- «Gravar no processador» envia de uma vez o brilho, a fonte, o modo de imagem, o padrão de teste e o PiP.
- Controlos diretos (são enviados logo):
  - Brilho (0–100 %);
  - Fonte (HDMI, DVI, SDI, OPT nos VX; DVI, HDMI e DP nos MCTRL);
  - Imagem: Normal / Congelar / Preto;
  - Padrão de teste;
  - PiP (camada 2 dos VX): ligado ou desligado, fonte, posição, tamanho e opacidade;
  - Presets do processador 1 a 10 (VX).
- «Configurações guardadas no show»: guarda a configuração atual com um nome, aplica-a ao processador ou apaga-a. A configuração de cada output (IP, modelo e valores) fica guardada no show.
- Triggers novos (Ação → LEDWALL):
  - brilho;
  - imagem (normal / congelar / preto);
  - fonte;
  - padrão de teste;
  - carregar preset do processador;
  - PiP ligado ou desligado;
  - aplicar configuração guardada;
  - gravar configuração no processador.
- A comunicação corre em segundo plano: a interface e a reprodução nunca esperam pelo processador.
- O MCTRL660 só tem USB: para o controlar pela rede é preciso um conversor série‑Ethernet ou ligá-lo através de um VX.
- Os comandos seguem o protocolo NovaStar publicado e o módulo NovaStar do Bitfocus Companion. Foram testados com um processador simulado, ainda não com equipamento real.
- Nas duas interfaces.

## English

**LEDWALL: control NovaStar LED processors from each output**
- Every output has a new «LEDWALL» button that opens the window of the LED processor that output feeds.
- Connection:
  - fields for the processor IP, port (empty = automatic) and model: VX Pro (VX400 / VX600 / VX1000 / VX2000 Pro), VX1000 / VX600, MCTRL660 / 600 / 300 / 4K, or Automatic (detects the model);
  - «Search the network»: looks for NovaStar processors (TCP ports 5200 and 15200) on every network of the computer and at the factory IP 192.168.0.10. Picking one in the list connects to it. If only one is found, it connects by itself.
- «Get from processor» reads the model, firmware, brightness, picture mode, source and PiP.
- «Save to processor» sends the brightness, source, picture mode, test pattern and PiP in one go.
- Direct controls (sent at once):
  - Brightness (0–100 %);
  - Source (HDMI, DVI, SDI, OPT on the VX; DVI, HDMI and DP on the MCTRL);
  - Picture: Normal / Freeze / Black;
  - Test pattern;
  - PiP (layer 2 of the VX): on or off, source, position, size and opacity;
  - Processor presets 1 to 10 (VX).
- «Settings saved in the show»: saves the current settings under a name, applies them to the processor or deletes them. Each output's settings (IP, model and values) are kept in the show.
- New triggers (Action → LEDWALL):
  - brightness;
  - picture (normal / freeze / black);
  - source;
  - test pattern;
  - load processor preset;
  - PiP on or off;
  - apply saved settings;
  - save settings to the processor.
- Communication runs in the background: the interface and playback never wait for the processor.
- The MCTRL660 only has USB: to control it over the network it needs a serial‑to‑Ethernet adapter or a connection through a VX.
- The commands follow NovaStar's published protocol and Bitfocus Companion's NovaStar module. They were tested against a simulated processor, not yet on real hardware.
- In both interfaces.
