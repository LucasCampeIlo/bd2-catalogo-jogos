"""Gêneros e plataformas no PostgreSQL (as tabelas referenciadas pela chave estrangeira de jogos)."""
import psycopg2

from utils import ler_texto, ler_int, confirmar

# nome da tabela -> colunas mostradas e pedidas no cadastro
TABELAS = {
    "generos": ["nome"],
    "plataformas": ["nome", "fabricante"],
}


def listar(pg, tabela):
    # JOIN + GROUP BY: quantos jogos usam cada gênero/plataforma
    coluna_fk = "genero_id" if tabela == "generos" else "plataforma_id"
    colunas = ", ".join(f"t.{c}" for c in TABELAS[tabela])
    sql = f"""SELECT t.id, {colunas}, COUNT(j.id) AS qtd_jogos
                FROM {tabela} t
                LEFT JOIN jogos j ON j.{coluna_fk} = t.id
               GROUP BY t.id
               ORDER BY t.id"""
    with pg.cursor() as cursor:
        cursor.execute(sql)
        linhas = cursor.fetchall()
    print()
    for linha in linhas:
        extras = " | ".join(str(linha[c]) for c in TABELAS[tabela])
        print(f"{linha['id']:>3} - {extras}  ({linha['qtd_jogos']} jogo(s))")


def incluir(pg, tabela):
    valores = [ler_texto(f"{coluna.capitalize()}: ") for coluna in TABELAS[tabela]]
    colunas = ", ".join(TABELAS[tabela])
    marcadores = ", ".join(["%s"] * len(valores))
    try:
        with pg.cursor() as cursor:
            cursor.execute(f"INSERT INTO {tabela} ({colunas}) VALUES ({marcadores})", valores)
        pg.commit()
        print("Incluído.")
    except psycopg2.errors.UniqueViolation:
        pg.rollback()
        print("Já existe um registro com esse nome (UNIQUE).")


def excluir(pg, tabela):
    id_registro = ler_int("Id para excluir: ", 1, 2_000_000_000)
    if not confirmar("Confirma a exclusão?"):
        return
    try:
        with pg.cursor() as cursor:
            cursor.execute(f"DELETE FROM {tabela} WHERE id = %s", (id_registro,))
            apagados = cursor.rowcount
        pg.commit()
        print("Excluído." if apagados else "Id não encontrado.")
    except psycopg2.errors.ForeignKeyViolation:
        # a chave estrangeira (ON DELETE RESTRICT) impede apagar o que ainda tem jogos
        pg.rollback()
        print("Não pode excluir: ainda existem jogos ligados a esse registro (chave estrangeira).")


def menu_cadastros(pg):
    while True:
        print("\n===== Gêneros e plataformas (PostgreSQL) =====")
        print("1 - Listar gêneros        2 - Incluir gênero        3 - Excluir gênero")
        print("4 - Listar plataformas    5 - Incluir plataforma    6 - Excluir plataforma")
        print("0 - Voltar")
        opcao = input("Opção: ").strip()
        acoes = {
            "1": (listar, "generos"), "2": (incluir, "generos"), "3": (excluir, "generos"),
            "4": (listar, "plataformas"), "5": (incluir, "plataformas"), "6": (excluir, "plataformas"),
        }
        if opcao == "0":
            break
        if opcao in acoes:
            funcao, tabela = acoes[opcao]
            funcao(pg, tabela)
        else:
            print("Opção inválida.")
