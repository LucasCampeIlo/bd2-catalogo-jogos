"""Avaliações no MongoDB: cadastrar, listar, alterar e excluir documentos.

Cada avaliação guarda o jogo_id do PostgreSQL. Antes de cadastrar, a aplicação
confere no PostgreSQL se o jogo existe (o MongoDB não tem chave estrangeira).
"""
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError, WriteError

from jogos import buscar_jogo
from utils import ler_texto, ler_int, ler_float, confirmar

TAGS = ["divertido", "dificil", "historia", "graficos", "trilha_sonora",
        "multiplayer", "relaxante", "curto", "longo", "bugado"]


def pedir_jogo(pg):
    """Lê um id e confere no PostgreSQL se o jogo existe."""
    id_jogo = ler_int("Id do jogo: ", 1, 2_000_000_000)
    jogo = buscar_jogo(pg, id_jogo)
    if jogo is None:
        print("Esse jogo não existe no PostgreSQL.")
    else:
        print(f"Jogo: {jogo['nome']} ({jogo['plataforma']})")
    return jogo


def estrelas(nota):
    return "★" * nota + "☆" * (5 - nota)


def mostrar_avaliacoes(avaliacoes):
    if not avaliacoes:
        print("Nenhuma avaliação para esse jogo.")
        return
    print()
    for n, av in enumerate(avaliacoes, start=1):
        recomenda = "recomenda" if av["recomenda"] else "não recomenda"
        data = av["data"].strftime("%d/%m/%Y")
        print(f"{n:>2}. {av['nick']:<16} {estrelas(av['nota'])}  {recomenda:<13} {data}")
        if av.get("tags"):
            print(f"    tags: {', '.join(av['tags'])}")
        if av.get("comentario"):
            print(f"    \"{av['comentario']}\"")


def buscar_do_jogo(mongo, id_jogo):
    # usa o índice idx_jogo_id
    return list(mongo.avaliacoes.find({"jogo_id": id_jogo}).sort("data", -1))


def ler_tags(padrao=None):
    print("Tags permitidas: " + ", ".join(TAGS))
    texto = input("Tags separadas por vírgula (Enter para " + ("manter" if padrao is not None else "nenhuma") + "): ")
    if not texto.strip():
        return padrao if padrao is not None else []
    tags = []
    for tag in texto.split(","):
        tag = tag.strip().lower()
        if tag in TAGS and tag not in tags:
            tags.append(tag)
        elif tag:
            print(f"  '{tag}' ignorada (não está na lista ou repetida).")
    return tags[:5]


def mostrar_erro_validacao(erro):
    """Mostra por que o MongoDB recusou o documento ($jsonSchema)."""
    print("\nO MongoDB RECUSOU o documento (Document failed validation).")
    detalhes = (erro.details or {}).get("errInfo", {}).get("details", {})
    for regra in detalhes.get("schemaRulesNotSatisfied", []):
        if regra.get("operatorName") == "required":
            print(f"  - faltando campo obrigatório: {', '.join(regra.get('missingProperties', []))}")
        for prop in regra.get("propertiesNotSatisfied", []):
            motivos = [f"{d.get('operatorName')} ({d.get('reason', '')})" for d in prop.get("details", [])]
            print(f"  - campo '{prop.get('propertyName')}': " + "; ".join(motivos))


def cadastrar(pg, mongo):
    print("\n--- Cadastrar avaliação (MongoDB) ---")
    jogo = pedir_jogo(pg)
    if jogo is None:
        return
    nick = ler_texto("Nick (3 a 16 letras, números ou _): ")
    nota = ler_int("Nota (1 a 5): ", 1, 5)
    recomenda = confirmar("Recomenda o jogo?")
    horas = ler_float("Horas jogadas: ", 0, 100000)
    tags = ler_tags()
    comentario = ler_texto("Comentário (Enter para nenhum): ", obrigatorio=False)

    documento = {
        "jogo_id": jogo["id"],
        "nick": nick,
        "nota": nota,
        "recomenda": recomenda,
        "horas_jogadas": horas,
        "tags": tags,
        "data": datetime.now(timezone.utc),
    }
    if comentario:
        documento["comentario"] = comentario  # campo opcional: só grava se tiver

    try:
        resultado = mongo.avaliacoes.insert_one(documento)
        print(f"Avaliação gravada com _id {resultado.inserted_id}.")
    except DuplicateKeyError:
        print("Esse nick já avaliou esse jogo (índice único jogo_id + nick).")
    except WriteError as erro:
        mostrar_erro_validacao(erro)


def listar(pg, mongo):
    print("\n--- Avaliações de um jogo (MongoDB) ---")
    jogo = pedir_jogo(pg)
    if jogo:
        mostrar_avaliacoes(buscar_do_jogo(mongo, jogo["id"]))


def escolher_avaliacao(pg, mongo):
    jogo = pedir_jogo(pg)
    if jogo is None:
        return None
    avaliacoes = buscar_do_jogo(mongo, jogo["id"])
    mostrar_avaliacoes(avaliacoes)
    if not avaliacoes:
        return None
    numero = ler_int("Número da avaliação: ", 1, len(avaliacoes))
    return avaliacoes[numero - 1]


def alterar(pg, mongo):
    print("\n--- Alterar avaliação (MongoDB) ---")
    av = escolher_avaliacao(pg, mongo)
    if av is None:
        return
    print("Digite o novo valor ou Enter para manter.")
    nota = ler_int(f"Nota [{av['nota']}]: ", 1, 5, av["nota"])
    recomenda = av["recomenda"]
    resposta = input(f"Recomenda? (s/n) [{'s' if recomenda else 'n'}]: ").strip().lower()
    if resposta in ("s", "n"):
        recomenda = resposta == "s"
    tags = ler_tags(av.get("tags", []))
    comentario = ler_texto("Comentário [Enter mantém]: ", av.get("comentario", ""), obrigatorio=False)

    novos = {"nota": nota, "recomenda": recomenda, "tags": tags}
    operacao = {"$set": novos}
    if comentario:
        novos["comentario"] = comentario
    try:
        mongo.avaliacoes.update_one({"_id": av["_id"]}, operacao)
        print("Avaliação alterada.")
    except WriteError as erro:  # o $jsonSchema também vale para o update
        mostrar_erro_validacao(erro)


def excluir(pg, mongo):
    print("\n--- Excluir avaliação (MongoDB) ---")
    av = escolher_avaliacao(pg, mongo)
    if av is None:
        return
    if confirmar(f"Excluir a avaliação de {av['nick']}?"):
        mongo.avaliacoes.delete_one({"_id": av["_id"]})
        print("Avaliação excluída.")


def menu_avaliacoes(pg, mongo):
    while True:
        print("\n===== Avaliações (MongoDB) =====")
        print("1 - Listar avaliações de um jogo (find)")
        print("2 - Cadastrar avaliação (insert_one)")
        print("3 - Alterar avaliação (update_one)")
        print("4 - Excluir avaliação (delete_one)")
        print("0 - Voltar")
        opcao = input("Opção: ").strip()
        if opcao == "1":
            listar(pg, mongo)
        elif opcao == "2":
            cadastrar(pg, mongo)
        elif opcao == "3":
            alterar(pg, mongo)
        elif opcao == "4":
            excluir(pg, mongo)
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")
