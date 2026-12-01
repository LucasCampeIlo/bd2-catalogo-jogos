// =====================================================================
// Catálogo de Jogos - Banco de Dados II
// Banco não relacional: MongoDB
// Cria a coleção "avaliacoes" com validação $jsonSchema, os índices e dados de exemplo.
//
// No Docker este script roda sozinho na primeira vez que o container sobe.
// Para rodar à mão:  mongosh "mongodb://localhost:27018" mongo/criar_colecao.js
// =====================================================================

db = db.getSiblingDB("catalogo");

// ---------------------------------------------------------------------
// 1. Regras de validação ($jsonSchema)
// ---------------------------------------------------------------------
const TAGS = ["divertido", "dificil", "historia", "graficos", "trilha_sonora",
              "multiplayer", "relaxante", "curto", "longo", "bugado"];

const validador = {
  $jsonSchema: {
    bsonType: "object",
    title: "Avaliação de um jogo",
    // campos obrigatórios
    required: ["jogo_id", "nick", "nota", "recomenda", "data"],
    properties: {
      jogo_id: {
        bsonType: "int",
        minimum: 1,
        description: "id do jogo na tabela jogos do PostgreSQL (inteiro, obrigatório)"
      },
      nick: {
        bsonType: "string",
        // expressão regular: de 3 a 16 caracteres, só letras sem acento, números e _
        pattern: "^[A-Za-z0-9_]{3,16}$",
        description: "apelido do jogador: 3 a 16 letras, números ou _ (obrigatório)"
      },
      nota: {
        bsonType: "int",
        minimum: 1,
        maximum: 5,
        description: "nota inteira de 1 a 5 estrelas (obrigatório)"
      },
      comentario: {
        bsonType: "string",
        maxLength: 500,
        description: "texto livre, até 500 caracteres (opcional)"
      },
      tags: {
        bsonType: "array",
        maxItems: 5,
        uniqueItems: true,
        items: { bsonType: "string", enum: TAGS },
        description: "até 5 tags da lista permitida, sem repetir (opcional)"
      },
      horas_jogadas: {
        bsonType: ["int", "double"],
        minimum: 0,
        description: "horas jogadas, número maior ou igual a 0 (opcional)"
      },
      recomenda: {
        bsonType: "bool",
        description: "se o jogador recomenda o jogo (obrigatório)"
      },
      data: {
        bsonType: "date",
        description: "data da avaliação (obrigatório)"
      }
    }
  }
};

// cria a coleção com o validador; se ela já existir, só atualiza as regras (collMod)
if (db.getCollectionNames().includes("avaliacoes")) {
  db.runCommand({ collMod: "avaliacoes", validator: validador,
                  validationLevel: "strict", validationAction: "error" });
  print("Coleção avaliacoes já existia: regras de validação atualizadas.");
} else {
  db.createCollection("avaliacoes", { validator: validador,
                                      validationLevel: "strict", validationAction: "error" });
  print("Coleção avaliacoes criada com validação $jsonSchema.");
}

// ---------------------------------------------------------------------
// 2. Índices
// ---------------------------------------------------------------------
// jogo_id: toda consulta da aplicação filtra ou agrupa as avaliações por jogo
// (listar avaliações de um jogo, média por jogo, excluir as avaliações de um jogo).
// Sem o índice o MongoDB lê a coleção inteira (COLLSCAN); com ele vai direto (IXSCAN).
db.avaliacoes.createIndex({ jogo_id: 1 }, { name: "idx_jogo_id" });

// jogo_id + nick único: o mesmo jogador não pode avaliar o mesmo jogo duas vezes.
db.avaliacoes.createIndex({ jogo_id: 1, nick: 1 }, { name: "idx_jogo_nick_unico", unique: true });

print("Índices: " + db.avaliacoes.getIndexes().map(i => i.name).join(", "));

// ---------------------------------------------------------------------
// 3. Dados de exemplo (só se a coleção estiver vazia)
//    NumberInt(...) grava como inteiro: no mongosh um número puro vira double
//    e seria recusado pela regra bsonType "int".
// ---------------------------------------------------------------------
if (db.avaliacoes.countDocuments() === 0) {
  // [jogo_id, nick, nota, recomenda, tags, horas, comentario]
  const exemplos = [
    [1,  "geralt_fan",   5, true,  ["historia", "longo", "graficos"], 160, "Melhor RPG que já joguei."],
    [1,  "kardz",        5, true,  ["historia", "trilha_sonora"],     120, "As side quests são melhores que muitos jogos inteiros."],
    [1,  "noobmaster",   4, true,  ["longo"],                          40, "Combate meio travado no começo."],
    [2,  "tarnished_br", 5, true,  ["dificil", "graficos"],           200, "Difícil, mas justo."],
    [2,  "casual_gamer", 2, false, ["dificil"],                         8, "Morri 50 vezes no primeiro chefe."],
    [3,  "dado20",       5, true,  ["historia", "multiplayer", "longo"], 150, "Joguei tudo em coop com os amigos."],
    [3,  "kardz",        4, true,  ["historia", "bugado"],             90, "Ato 3 ainda tem uns bugs."],
    [4,  "detetive_ze",  5, true,  ["historia"],                       35, "Um livro que se joga."],
    [5,  "nightcity",    4, true,  ["graficos", "historia"],           70, "Depois dos patches ficou ótimo."],
    [5,  "v_merc",       3, false, ["bugado"],                         25, null],
    [6,  "determinado",  5, true,  ["trilha_sonora", "curto"],          7, "Não mate ninguém."],
    [7,  "cowboy_rs",    5, true,  ["historia", "graficos", "longo"], 110, "O mundo mais vivo dos games."],
    [7,  "arthur_m",     4, true,  ["longo"],                          60, "Lento no começo, mas vale."],
    [8,  "minerador",    5, true,  ["multiplayer", "relaxante"],      300, null],
    [9,  "trevor_pp",    4, true,  ["multiplayer", "divertido"],       95, "O online é caótico."],
    [10, "kratos_pai",   5, true,  ["historia", "graficos"],           30, "Plano-sequência do início ao fim."],
    [11, "shinobi",      4, true,  ["dificil"],                        45, "Aparar, aparar, aparar."],
    [12, "git_gud",      4, true,  ["dificil", "trilha_sonora"],       60, null],
    [13, "cavaleiro",    5, true,  ["dificil", "trilha_sonora"],       55, "Mapa enorme para um indie."],
    [13, "kardz",        5, true,  ["dificil", "graficos"],            48, "Arte linda."],
    [14, "madeline",     5, true,  ["dificil", "trilha_sonora", "curto"], 12, "Sobre ansiedade, de um jeito lindo."],
    [15, "mug_man",      4, true,  ["dificil", "graficos"],            15, "Parece um desenho dos anos 30."],
    [16, "zagreus",      5, true,  ["divertido", "historia"],          80, "Morrer faz parte da história."],
    [17, "fazendeiro",   5, true,  ["relaxante", "multiplayer"],      150, "Joguei com a namorada."],
    [17, "pescador_rs",  4, true,  ["relaxante"],                      60, null],
    [18, "glados_fan",   5, true,  ["divertido", "curto"],             10, "O coop é genial."],
    [19, "piloto_br",    4, true,  ["graficos", "relaxante"],          40, "Paisagens do México incríveis."],
    [20, "carro_bola",   4, true,  ["multiplayer", "divertido"],      250, null],
    [20, "casual_gamer", 3, true,  ["multiplayer"],                    20, "Difícil subir de rank."],
    [21, "awp_master",   3, false, ["multiplayer", "bugado"],         500, "Muito cheater no competitivo."]
  ];

  const documentos = exemplos.map(([jogo, nick, nota, recomenda, tags, horas, comentario], i) => {
    const doc = {
      jogo_id: NumberInt(jogo),
      nick: nick,
      nota: NumberInt(nota),
      recomenda: recomenda,
      tags: tags,
      horas_jogadas: NumberInt(horas),
      data: new Date(Date.UTC(2026, 8, 1 + i))   // setembro a outubro de 2026
    };
    if (comentario) doc.comentario = comentario;   // comentário é opcional
    return doc;
  });

  db.avaliacoes.insertMany(documentos);
  print(documentos.length + " avaliações de exemplo inseridas.");
} else {
  print("A coleção já tem dados; nada foi inserido.");
}
