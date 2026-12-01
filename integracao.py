"""Funcionalidades que usam os DOIS bancos ao mesmo tempo.

PostgreSQL: jogo, gênero, plataforma e preço (JOIN)
        +
MongoDB:    avaliações (média, quantidade, tags)
        ↓
Aplicação junta tudo pelo id do jogo
"""
from avaliacoes import buscar_do_jogo, mostrar_avaliacoes, estrelas
from jogos import buscar_jogos, buscar_jogo, mostrar_jogos
from utils import ler_int, moeda


def medias_por_jogo(mongo):
    """Aggregate no MongoDB: agrupa por jogo_id e calcula média e quantidade.

    Devolve um dicionário {jogo_id: {"media": ..., "qtd": ..., "recomendam": ...}}.
    """
    pipeline = [
        {"$group": {
            "_id": "$jogo_id",
            "media": {"$avg": "$nota"},
            "qtd": {"$sum": 1},
            "recomendam": {"$sum": {"$cond": ["$recomenda", 1, 0]}},
        }}
    ]
    resultado = {}
    for doc in mongo.avaliacoes.aggregate(pipeline):
        resultado[doc["_id"]] = doc
    return resultado


def ranking(pg, mongo):
    """Ranking dos jogos: dados do PostgreSQL + avaliação média do MongoDB."""
    jogos = buscar_jogos(pg)       # PostgreSQL (SELECT com JOIN)
    medias = medias_por_jogo(mongo)  # MongoDB (aggregate)

    linhas = []
    for jogo in jogos:
        dados = medias.get(jogo["id"])
        media = dados["media"] if dados else None
        qtd = dados["qtd"] if dados else 0
        linhas.append((jogo, media, qtd))

    # maior média primeiro; jogos sem avaliação vão para o fim
    linhas.sort(key=lambda linha: (linha[1] is None, -(linha[1] or 0), -linha[2]))

    print("\n===== Ranking: PostgreSQL + MongoDB =====")
    print(f"{'Nome':<28} {'Gênero':<11} {'Plataforma':<16} {'Preço':>11}  {'Média':<11} {'Aval.':>5}")
    print("-" * 90)
    for jogo, media, qtd in linhas:
        texto_media = f"{media:.1f} {estrelas(round(media))}" if media is not None else "sem notas"
        print(f"{jogo['nome'][:28]:<28} {jogo['genero'][:11]:<11} {jogo['plataforma'][:16]:<16} "
              f"{moeda(jogo['preco']):>11}  {texto_media:<11} {qtd:>5}")
    print("-" * 90)
    print("Nome, gênero, plataforma e preço: PostgreSQL | média e quantidade: MongoDB")


def tags_mais_citadas(mongo, id_jogo):
    pipeline = [
        {"$match": {"jogo_id": id_jogo}},
        {"$unwind": "$tags"},
        {"$group": {"_id": "$tags", "vezes": {"$sum": 1}}},
        {"$sort": {"vezes": -1, "_id": 1}},
        {"$limit": 3},
    ]
    return [(doc["_id"], doc["vezes"]) for doc in mongo.avaliacoes.aggregate(pipeline)]


def detalhes(pg, mongo):
    """Ficha completa de um jogo: cadastro (PostgreSQL) + avaliações (MongoDB)."""
    id_jogo = ler_int("\nId do jogo: ", 1, 2_000_000_000)
    jogo = buscar_jogo(pg, id_jogo)
    if jogo is None:
        print("Jogo não encontrado.")
        return

    print("\n--- Do PostgreSQL ---")
    mostrar_jogos([jogo])
    print(f"Fabricante da plataforma: {jogo['fabricante']}")

    print("\n--- Do MongoDB ---")
    avaliacoes = buscar_do_jogo(mongo, id_jogo)
    if avaliacoes:
        notas = [av["nota"] for av in avaliacoes]
        recomendam = sum(1 for av in avaliacoes if av["recomenda"])
        print(f"Média: {sum(notas) / len(notas):.1f} de 5 em {len(notas)} avaliação(ões); "
              f"{recomendam} recomendam")
        tags = tags_mais_citadas(mongo, id_jogo)
        if tags:
            print("Tags mais citadas: " + ", ".join(f"{tag} ({vezes})" for tag, vezes in tags))
    mostrar_avaliacoes(avaliacoes)
