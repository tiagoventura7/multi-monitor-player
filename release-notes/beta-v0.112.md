# Beta V0.112

## Português

**Engasgos no output: encontrar a parte da app que os provoca**
- O registo da V0.111 mostrou onde está o tempo perdido. Em cada engasgo, o motor de 2 decks fica cerca de 14 ms parado fora do próprio trabalho: está à espera do "cadeado" do Python, que outra parte da app segura de uma só vez durante esse tempo, cerca de 4 vezes por segundo.
- Novo vigia na app: sempre que o cadeado fica preso mais de 6 ms, regista em que linha estava cada parte da app nesse momento. A cada 30 s, o player.log recebe os sítios mais frequentes e o tempo máximo de cada um. Assim fica a saber-se exatamente que parte da app causa os engasgos, para a corrigir na versão seguinte.
- Nas duas interfaces.

## English

**Output stutters: finding the part of the app that causes them**
- The V0.111 log showed where the time goes. In every stutter, the 2-deck engine stands still for about 14 ms outside its own work: it is waiting for Python's lock, which another part of the app holds in one go for that long, about 4 times a second.
- New watcher in the app: whenever the lock is held for more than 6 ms, it notes which line each part of the app was at that moment. Every 30 s, player.log gets the most frequent places and the longest time of each. That shows exactly which part of the app causes the stutters, so the next version can fix it.
- In both interfaces.
