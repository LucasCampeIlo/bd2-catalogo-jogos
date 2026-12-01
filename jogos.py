"""Jogos no PostgreSQL: cadastrar, listar (com JOIN), alterar e excluir.

As queries são parametrizadas (%s) e toda alteração termina com commit().
"""
from datetime import date

from utils import ler_texto, ler_int, ler_float, confirmar, moeda

ANO_MAXIMO = date.today().year + 2

# JOIN: junta cada jogo com o nome do gênero e o nome da plataforma
SQL_JOGOS = """
    SELECT j.id, j.nome, j.ano_lancamento, j.preco,
           j.genero_id, g.nome AS genero,
           j.plataforma_id, p.nome AS plataforma, p.fabricante
      FROM jogos j
      JOIN generos g     ON g.id = j.genero_id
      JOIN plataformas p ON p.id = j.plataforma_id
"""


def buscar_jogos(pg):
    with pg.cursor() as cursor:
        cursor.execute(SQL_JOGOS + " ORDER BY j.id")
        return cursor.fetchall()


def buscar_jogo(pg, id_jogo):
    """Devolve o jogo (com gênero e plataforma) ou None."""
    with pg.cursor() as cursor:
        cursor.execute(SQL_JOGOS + " WHERE j.id = %s", (id_jogo,))
        return cursor.fetchone()


def mostrar_jogos(jogos):
    if not jogos:
        print("\nNenhum jogo encontrado.")
        return
    print()
    print(f"{'ID':>3} {'Nome':<28} {'Gênero':<11} {'Plataforma':<16} {'Ano':>4} {'Preço':>11}")
    print("-" * 78)
    for jogo in jogos:
        print(f"{jogo['id']:>3} {jogo['nome'][:28]:<28} {jogo['genero'][:11]:<11} "
              f"{jogo['plataforma'][:16]:<16} {jogo['ano_lancamento']:>4} {moeda(jogo['preco']):>11}")
    print("-" * 78)
    print(f"Total: {len(jogos)} jogo(s)")


def escolher(pg, tabela, titulo, padrao=None):
    """Mostra os gêneros ou as plataformas e lê um id que exista (chave estrangeira)."""
    with pg.cursor() as cursor:
        cursor.execute(f"SELECT id, nome FROM {tabela} ORDER BY id")  # tabela vem do código, não do usuário
        linhas = cursor.fetchall()
    ids = [linha["id"] for linha in linhas]
    print(f"{titulo}: " + ", ".join(f"{linha['id']}-{linha['nome']}" for linha in linhas))
    while True:
        rotulo = f"Id do(a) {titulo.lower()}" + (f" [{padrao}]" if padrao else "") + ": "
        escolhido = ler_int(rotulo, 1, 2_000_000_000, padrao)
        if escolhido in ids:
            return escolhido
        print("  Esse id não existe.")


def listar(pg):
    mostrar_jogos(buscar_jogos(pg))


def cadastrar(pg):
    print("\n--- Cadastrar jogo (PostgreSQL) ---")
    nome = ler_texto("Nome: ")
    ano = ler_int("Ano de lançamento: ", 1950, ANO_MAXIMO)
    preco = ler_float("Preço (R$): ", 0, 99999)
    genero_id = escolher(pg, "generos", "Gênero")
    plataforma_id = escolher(pg, "plataformas", "Plataforma")

    sql = """INSERT INTO jogos (nome, ano_lancamento, preco, genero_id, plataforma_id)
             VALUES (%s, %s, %s, %s, %s) RETURNING id"""
    with pg.cursor() as cursor:
        cursor.execute(sql, (nome, ano, preco, genero_id, plataforma_id))
        novo_id = cursor.fetchone()["id"]
    pg.commit()
    print(f"Jogo cadastrado com id {novo_id}.")


def alterar(pg):
    print("\n--- Alterar jogo (PostgreSQL) ---")
    id_jogo = ler_int("Id do jogo: ", 1, 2_000_000_000)
    jogo = buscar_jogo(pg, id_jogo)
    if jogo is None:
        print("Jogo não encontrado.")
        return
    mostrar_jogos([jogo])
    print("Digite o novo valor ou Enter para manter.")
    nome = ler_texto(f"Nome [{jogo['nome']}]: ", jogo["nome"])
    ano = ler_int(f"Ano [{jogo['ano_lancamento']}]: ", 1950, ANO_MAXIMO, jogo["ano_lancamento"])
    preco = ler_float(f"Preço [{jogo['preco']}]: ", 0, 99999, float(jogo["preco"]))
    genero_id = escolher(pg, "generos", "Gênero", jogo["genero_id"])
    plataforma_id = escolher(pg, "plataformas", "Plataforma", jogo["plataforma_id"])

    sql = """UPDATE jogos
                SET nome = %s, ano_lancamento = %s, preco = %s, genero_id = %s, plataforma_id = %s
              WHERE id = %s"""
    with pg.cursor() as cursor:
        cursor.execute(sql, (nome, ano, preco, genero_id, plataforma_id, id_jogo))
    pg.commit()
    print("Jogo alterado.")


def excluir(pg, mongo):
    """Exclui o jogo no PostgreSQL e as avaliações dele no MongoDB (os dois bancos juntos)."""
    print("\n--- Excluir jogo ---")
    id_jogo = ler_int("Id do jogo: ", 1, 2_000_000_000)
    jogo = buscar_jogo(pg, id_jogo)
    if jogo is None:
        print("Jogo não encontrado.")
        return
    mostrar_jogos([jogo])
    qtd = mongo.avaliacoes.count_documents({"jogo_id": id_jogo})
    if not confirmar(f"Excluir o jogo e as {qtd} avaliação(ões) dele no MongoDB?"):
        print("Exclusão cancelada.")
        return

    with pg.cursor() as cursor:
        cursor.execute("DELETE FROM jogos WHERE id = %s", (id_jogo,))
    pg.commit()
    resultado = mongo.avaliacoes.delete_many({"jogo_id": id_jogo})
    print(f"Jogo excluído do PostgreSQL e {resultado.deleted_count} avaliação(ões) do MongoDB.")


def menu_jogos(pg, mongo):
    while True:
        print("\n===== Jogos (PostgreSQL) =====")
        print("1 - Listar (SELECT com JOIN)")
        print("2 - Cadastrar (INSERT)")
        print("3 - Alterar (UPDATE)")
        print("4 - Excluir (DELETE)")
        print("0 - Voltar")
        opcao = input("Opção: ").strip()
        if opcao == "1":
            listar(pg)
        elif opcao == "2":
            cadastrar(pg)
        elif opcao == "3":
            alterar(pg)
        elif opcao == "4":
            excluir(pg, mongo)
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")
