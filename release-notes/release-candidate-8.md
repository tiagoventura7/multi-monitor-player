# Release Candidate 8

## Português

**Interface web (Basic Settings): waveform**
- Vídeos do YouTube passam a ter waveform. Usa a cópia já descarregada, se existir; senão, vai buscar uma pequena cópia só de áudio (a de menor qualidade), lê-a e apaga-a.
  - A waveform fica guardada e é a mesma que a linha do tempo da interface clássica usa, por isso só é calculada uma vez.
- Ficheiros longos (mais de 15 minutos) mostram uma waveform aproximada ao fim de poucos segundos, lida em 240 pontos do ficheiro em paralelo.
  - A waveform completa substitui-a automaticamente quando fica pronta.
  - Antes, num vídeo de 11 horas, era preciso esperar que o ficheiro inteiro fosse lido.

## English

**Web interface (Basic Settings): waveform**
- YouTube videos now have a waveform. It uses the downloaded copy when there is one; otherwise it fetches a small audio-only copy (the lowest quality), reads it and deletes it.
  - The waveform is kept and is the same one the classic interface's timeline uses, so it is only computed once.
- Long files (over 15 minutes) show a rough waveform within a few seconds, read at 240 points of the file in parallel.
  - The full waveform replaces it automatically when it is ready.
  - Before, on an 11-hour video, you had to wait for the whole file to be read.
