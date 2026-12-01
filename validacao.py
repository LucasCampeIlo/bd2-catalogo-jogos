"""Demonstração das regras do MongoDB: tentar inserir documentos inválidos e ver regras e índices."""
import json
from datetime import datetime, timezone

from pymongo.errors import WriteError

from avaliacoes import mostrar_erro_validacao


def documento_valido():
    """Um documento correto, usado como base para os testes inválidos."""
    return {
        "jogo_id": 1,
        "nick": "teste_valido",
        "nota": 4,
        "recomenda": True,
        "tags": ["divertido"],
        "data": datetime.now(timezone.utc),
    }


def casos_invalidos():
    """Cada caso quebra uma regra diferente do $jsonSchema."""
    casos = []

    doc = documento_valido()
    doc["nota"] = 7
    casos.append(("Nota 7 (regra maximum: 5)", doc))

    doc = documento_valido()
    doc["nick"] = "joão silva!"
    casos.append(("Nick com acento, espaço e ! (regra pattern / regex)", doc))

    doc = documento_valido()
    del doc["nota"]
    casos.append(("Sem o campo nota (required)", doc))

    doc = documento_valido()
    doc["nota"] = "cinco"
    casos.append(("Nota como texto \"cinco\" (bsonType int)", doc))

    doc = documento_valido()
    doc["tags"] = ["chato"]
    casos.append(("Tag \"chato\" fora da lista (enum)", doc))

    doc = documento_valido()
    doc["comentario"] = "a" * 501
    casos.append(("Comentário com 501 caracteres (maxLength 500)", doc))

    return casos


def tentar_invalido(mongo):
    casos = casos_invalidos()
    print("\n===== Tentar inserir avaliação inválida =====")
    for n, (descricao, _) in enumerate(casos, start=1):
        print(f"{n} - {descricao}")
    opcao = input("Qual caso testar? ").strip()
    if not opcao.isdigit() or not 1 <= int(opcao) <= len(casos):
        print("Opção inválida.")
        return

    descricao, documento = casos[int(opcao) - 1]
    print(f"\nTentando inserir: {descricao}")
    print(json.dumps(documento, default=str, ensure_ascii=False)[:200])
    try:
        resultado = mongo.avaliacoes.insert_one(documento)
        # não deveria acontecer: se acontecer, a validação não está ativa
        print("ATENÇÃO: o documento foi aceito. Rode o mongo/criar_colecao.js para ativar a validação.")
        mongo.avaliacoes.delete_one({"_id": resultado.inserted_id})
    except WriteError as erro:
        mostrar_erro_validacao(erro)


def mostrar_regras_e_indices(mongo):
    info = mongo.command("listCollections", filter={"name": "avaliacoes"})
    colecoes = info["cursor"]["firstBatch"]
    if not colecoes:
        print("A coleção avaliacoes não existe.")
        return
    validador = colecoes[0].get("options", {}).get("validator", {})
    print("\n===== Regras $jsonSchema da coleção avaliacoes =====")
    print(json.dumps(validador, indent=2, ensure_ascii=False))

    print("\n===== Índices =====")
    for nome, dados in mongo.avaliacoes.index_information().items():
        unico = " (único)" if dados.get("unique") else ""
        print(f"{nome}: {dados['key']}{unico}")
    print("\nidx_jogo_id: todas as consultas da aplicação filtram ou agrupam por jogo_id.")
    print("idx_jogo_nick_unico: impede o mesmo nick de avaliar o mesmo jogo duas vezes.")
