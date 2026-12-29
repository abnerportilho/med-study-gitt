# FORMATO — JSON que o motor de vídeo lê

Responda SOMENTE com JSON válido (UTF-8, sem comentários, sem markdown).

## 1. Bíblia do herói — `herois/<id>/bible.json`
```json
{
  "id": "slug_sem_acento",
  "serie": "NOME DO HERÓI",
  "slogan": "frase curta",
  "poder": "descrição do poder e da limitação",
  "cast": {
    "<id_personagem>": {
      "nome": "Nome",
      "descricao": "quem é, personalidade, bordão",
      "visual": { ... ver tabela VISUAL ... },
      "voz": 140
    }
  },
  "episodios": [ {"n": 1, "titulo": "TÍTULO", "sinopse": "2 frases"} ]
}
```
O herói deve ter `"heroi": true` dentro do seu objeto do cast.

### VISUAL (todas as chaves opcionais exceto body/skin/top)
| chave | valores |
|---|---|
| body | "m" ou "f" |
| skin, top, bottom, hc (cor do cabelo), feetc, lips, cape_color, emblem_color, emblem_ink, tie, apron, shadow | cor `[r,g,b]` |
| sleeve | "long", "short", "none" |
| hair | "messy", "slick", "bob", "long", "bun", "cap", "short" |
| feet | "chinelo", "sandal", "heel", "shoe" |
| cape | true/false (capa) |
| emblem | true/false; `emblem_text`: 1 a 3 letras |
| belly, stubble, earrings, shorts, dress, lashes, glasses, shades, gold, flowers | true/false |
`voz` = tom do balbucio em Hz (homens 110–160, mulheres 190–260, idosos +20).

## 2. Episódio — `herois/<id>/ep01.json` … `ep08.json`
```json
{
  "n": 1,
  "titulo": "TÍTULO DO EPISÓDIO",
  "proximo": "TÍTULO DO PRÓXIMO EPISÓDIO",
  "cenas": [ CENA, CENA, ... ]
}
```
Abertura (título) e encerramento ("CONTINUA...") são automáticos — não escreva.

### CENA
```json
{
  "shot": "wide",
  "local": "rua",
  "placa": "TEXTO DE PLACA/LETREIRO (opcional)",
  "musica": "funk",
  "elenco": [ {"id": "heroi", "pos": "L", "pose": "down", "expr": "normal"} ],
  "beats": [ BEAT, BEAT, ... ]
}
```
- `shot`:
  - `"wide"` cenário + até 3 personagens (`pos`: "L", "C", "R");
  - `"close"` um personagem em close (elenco com 1 item); `cor` opcional `[r,g,b]` do fundo;
  - `"split"` 2 ou 3 closes lado a lado/empilhados (reação, "Amor?/Amor?");
  - `"celular"` tela de celular; campo `tela`: `{"tipo":"chat","de":"NOME","texto":"..."}` | `{"tipo":"banco","saldo":"R$ 0,37"}` | `{"tipo":"chamada","de":"NOME"}`;
  - `"fantasia"` fundo de raios dourados (sonho/delírio), aceita elenco e `"chuva": "dinheiro"|"confete"`;
  - `"mapa"` mapa-múndi com cadeados; campo `"pinos"`: lista de nomes de lugares, `"desbloqueado"`: nome.
- `local` (para wide): "rua", "laje", "quarto", "salao", "lanchonete", "onibus", "praia", "escritorio", "bar", "hospital", "banco", "mercado", "delegacia", "praca".
- `musica`: "funk", "epic", "sad", "novela", "fantasia", "onibus", "none".

### BEAT (executados em sequência; o tempo é calculado sozinho)
| beat | efeito |
|---|---|
| `{"fala": "id", "texto": "...", "expr": "...", "pose": "...", "estilo": "normal"/"grito"}` | balão de fala (expr/pose opcionais mudam o personagem) |
| `{"fala": "telefone", "texto": "..."}` | voz saindo do celular (balão eletrônico) |
| `{"narrador": "..."}` | caixa amarela do narrador |
| `{"muda": "id", "expr": "...", "pose": "..."}` | muda expressão/pose sem fala |
| `{"puf": "id", "acao": "some"/"aparece"}` | teletransporte/efeito mágico com explosão PUF! (use para o poder de cada herói também; `"palavra"` opcional troca o PUF! por outra onomatopeia curta, ex. "ZAP!", "VUPT!") |
| `{"falha": "id"}` | poder falha: faisquinha de isqueiro |
| `{"notificacao": ["TÍTULO", "texto"], "cor": "verde"/"vermelho"}` | notificação de banco/app no topo |
| `{"som": "nome"}` | efeito sonoro |
| `{"onomatopeia": "TEXTO!"}` | letreiro gigante de HQ |
| `{"conquista": "TEXTO"}` | tela de videogame "DESBLOQUEADO: TEXTO" |
| `{"pausa": 1.2}` | silêncio constrangedor (segundos) |
| `{"zoom": "id"}` | câmera fecha no personagem (drama) |
| `{"congela": true}` | congela a imagem (use só no fim do episódio) |

- `pose`: "down", "hips", "up" (punho pro alto), "up2" (comemora), "phone", "point", "hold", "give", "shrug", "nails", "cross", "face" (mão na cara), "strain" (força), "kneel" (de joelhos).
- `expr`: "normal", "smug", "shock", "happy", "sad", "cry", "angry", "closed", "panic", "suspicious", "sly", "strain", "starry", "deflated", "furious".
- `som`: "ring", "ping", "pix", "cash", "bankfail", "scratch", "hit", "fanfare", "lock", "violin", "door", "whoosh", "cricket", "rimshot", "bulb", "thud", "levelup", "novela", "sting", "heartbeat", "siren", "trombone", "charge".
