# Catálogo de Jogos: Atividade Final de Banco de Dados II

Aplicação de terminal que usa **dois bancos de dados** ao mesmo tempo: o catálogo de jogos fica no **PostgreSQL** e as avaliações dos jogadores ficam no **MongoDB**.

| | |
|---|---|
| **Integrante** | Lucas Campello Cardozo |
| **Disciplina** | Banco de Dados II, ADS, UniSenac Pelotas, 2026/2 |
| **Tema** | Catálogo de jogos com avaliações dos jogadores |
| **Linguagem** | Python 3 (`psycopg2` e `pymongo`) |
| **SGBD relacional** | PostgreSQL 16 |
| **SGBD não relacional** | MongoDB 8 |

## Estrutura

```
├── main.py              menu principal
├── conexoes.py          conexão com o PostgreSQL e o MongoDB
├── config.py            lê o arquivo .env
├── jogos.py             CRUD de jogos no PostgreSQL (SELECT com JOIN)
├── cadastros.py         gêneros e plataformas no PostgreSQL
├── avaliacoes.py        CRUD de avaliações no MongoDB
├── integracao.py        ranking e ficha do jogo (usa os dois bancos)
├── validacao.py         teste de documentos inválidos, regras e índices
├── utils.py             leitura do teclado com validação
├── sql/criar_banco.sql        script do banco relacional (tabelas + dados)
├── mongo/criar_colecao.js     script do MongoDB (coleção + $jsonSchema + índices + dados)
├── modelo-er/                 modelo ER (modelo_er.png e modelo_er.mmd)
├── docker-compose.yml         sobe o PostgreSQL e o MongoDB
├── env.exemplo                modelo do arquivo .env
└── requirements.txt
```

## Como executar

Pré-requisitos: Docker com Docker Compose e Python 3.

```bash
# 1. configuração (troque a senha dentro do .env)
cp env.exemplo .env

# 2. sobe os dois bancos; na primeira vez os scripts de sql/ e mongo/ rodam sozinhos
docker compose up -d

# 3. ambiente Python
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 4. aplicação
python main.py
```

Para recriar os bancos do zero: `docker compose down -v` e depois `docker compose up -d`.

Sem Docker, os scripts também rodam à mão:
`psql -h localhost -p 5433 -U bd2 -d catalogo -f sql/criar_banco.sql` e
`mongosh "mongodb://localhost:27018" mongo/criar_colecao.js`.

Acesso direto aos bancos:
- PostgreSQL: `docker exec -it bd2-postgres psql -U bd2 -d catalogo`, ou um cliente gráfico em `localhost:5433`
- MongoDB: MongoDB Compass em `mongodb://localhost:27018`, ou `docker exec -it bd2-mongo mongosh catalogo`

## Menu

```
1 - Jogos (PostgreSQL): listar, cadastrar, alterar, excluir
2 - Gêneros e plataformas (PostgreSQL)
3 - Avaliações (MongoDB): listar, cadastrar, alterar, excluir
4 - Ranking: jogos + avaliação média (PostgreSQL + MongoDB)
5 - Ficha de um jogo (PostgreSQL + MongoDB)
6 - Tentar inserir avaliação inválida ($jsonSchema)
7 - Ver regras de validação e índices do MongoDB
0 - Sair
```

## Parte 1: banco relacional (PostgreSQL)

![Modelo ER](modelo-er/modelo_er.png)

- **3 tabelas relacionadas:** `generos`, `plataformas` e `jogos`.
- **Chaves:** `id SERIAL PRIMARY KEY` nas três; em `jogos`, as chaves estrangeiras `genero_id → generos.id` e `plataforma_id → plataformas.id`, com `ON DELETE RESTRICT`, que impede apagar um gênero ou plataforma que ainda tem jogos.
- **Outras restrições:** `UNIQUE` no nome do gênero e da plataforma, `CHECK` no ano (1950 a 2100) e no preço (>= 0), `NOT NULL`.
- **CRUD:** `INSERT`, `SELECT`, `UPDATE` e `DELETE` em `jogos.py` e `cadastros.py`, sempre com consultas parametrizadas (`%s`) e `commit()`.
- **JOIN:** a listagem de jogos junta as três tabelas:
  ```sql
  SELECT j.id, j.nome, j.ano_lancamento, j.preco, g.nome AS genero, p.nome AS plataforma
    FROM jogos j
    JOIN generos g     ON g.id = j.genero_id
    JOIN plataformas p ON p.id = j.plataforma_id;
  ```
  A lista de gêneros e plataformas usa `LEFT JOIN` + `GROUP BY` para contar quantos jogos cada um tem.

## Parte 2: MongoDB

Coleção `avaliacoes`, com um documento por avaliação de um jogador:

```json
{
  "jogo_id": 1,
  "nick": "kardz",
  "nota": 5,
  "recomenda": true,
  "tags": ["historia", "trilha_sonora"],
  "horas_jogadas": 120,
  "comentario": "As side quests são melhores que muitos jogos inteiros.",
  "data": ISODate("2026-09-02T00:00:00Z")
}
```

- **CRUD:** `find`, `insert_one`, `update_one`, `delete_one` e `delete_many`, em `avaliacoes.py` e `jogos.py`.
- **Validação `$jsonSchema`** (`validationLevel: strict`, `validationAction: error`):

| Regra | Onde |
|---|---|
| Campos obrigatórios (`required`) | `jogo_id`, `nick`, `nota`, `recomenda`, `data` |
| Tipos (`bsonType`) | `int`, `string`, `bool`, `date`, `array` |
| `minimum` / `maximum` | `nota` de 1 a 5; `jogo_id` e `horas_jogadas` a partir de 0 ou 1 |
| `maxLength` | `comentario` com até 500 caracteres |
| `enum` | cada tag tem que estar na lista permitida |
| `maxItems` / `uniqueItems` | até 5 tags, sem repetir |
| **`pattern` (expressão regular)** | `nick`: `^[A-Za-z0-9_]{3,16}$` |

A expressão regular do nick significa: do início (`^`) ao fim (`$`), de 3 a 16 caracteres (`{3,16}`), só letras sem acento, números ou `_` (`[A-Za-z0-9_]`). `kardz` e `geralt_fan` passam; `jo` (curto demais) e `joão silva!` (acento, espaço e `!`) são recusados.

**Índices:**

| Índice | Campos | Por quê |
|---|---|---|
| `idx_jogo_id` | `{ jogo_id: 1 }` | Toda consulta da aplicação filtra ou agrupa as avaliações por jogo: listar as avaliações de um jogo, calcular a média por jogo no ranking, excluir as avaliações quando o jogo é excluído. Sem índice, o MongoDB lê a coleção inteira (COLLSCAN); com ele, vai direto aos documentos do jogo (IXSCAN). |
| `idx_jogo_nick_unico` | `{ jogo_id: 1, nick: 1 }`, `unique` | Regra de negócio: o mesmo jogador não pode avaliar o mesmo jogo duas vezes. |

## Parte 3: integração dos dois bancos

O `jogo_id` de cada avaliação no MongoDB é o `id` da tabela `jogos` no PostgreSQL.

```text
PostgreSQL                         MongoDB
jogo, gênero, plataforma, preço  + avaliações (média, quantidade, tags)
                 ↓
            aplicação (junta pelo id do jogo)
                 ↓
ranking: jogo + gênero + plataforma + preço + avaliação média
```

- **Ranking (opção 4):** busca os jogos com `JOIN` no PostgreSQL, calcula média e quantidade de avaliações com `aggregate` (`$group` por `jogo_id`) no MongoDB e junta os dois pelo id.
- **Ficha do jogo (opção 5):** dados do jogo no PostgreSQL mais média, recomendações, tags mais citadas (`$unwind` + `$group`) e comentários do MongoDB.
- **Cadastro de avaliação:** antes de gravar no MongoDB, a aplicação confere no PostgreSQL se o jogo existe, porque o MongoDB não tem chave estrangeira.
- **Exclusão de jogo:** apaga o jogo no PostgreSQL e as avaliações dele no MongoDB (`delete_many`).

## Por que cada dado está em cada banco

**PostgreSQL (jogos, gêneros, plataformas):** são dados estruturados, com formato fixo e relações entre si. Cada jogo precisa ter um gênero e uma plataforma que existam, e quem garante isso são as chaves estrangeiras. Preço e ano precisam de tipos e `CHECK` rígidos, e o `JOIN` monta o catálogo completo.

**MongoDB (avaliações):** cada avaliação é um documento independente e de formato variável. Comentário e horas jogadas são opcionais, as tags são uma lista de tamanho variável, e no futuro dá para acrescentar campos (prints, conquistas) sem alterar uma tabela. É o tipo de dado que cresce muito (muitas avaliações por jogo), é gravado com frequência e é lido agrupado por jogo, o que combina com documentos, índice em `jogo_id` e o `aggregate`. Mesmo flexível, o `$jsonSchema` garante o mínimo de qualidade: campos obrigatórios, tipos, faixa da nota e formato do nick.
