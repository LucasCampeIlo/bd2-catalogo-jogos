"""Catálogo de Jogos - Atividade Final de Banco de Dados II.

PostgreSQL: jogos, gêneros e plataformas (relacional)
MongoDB:    avaliações dos jogadores (não relacional)
Execute com: python main.py
"""
import psycopg2
from pymongo.errors import PyMongoError

from conexoes import conectar_postgres, conectar_mongo
from jogos import menu_jogos
from cadastros import menu_cadastros
from avaliacoes import menu_avaliacoes
from integracao import ranking, detalhes
from validacao import tentar_invalido, mostrar_regras_e_indices


def menu():
    print("\n============ CATÁLOGO DE JOGOS - BD II ============")
    print("1 - Jogos (PostgreSQL): listar, cadastrar, alterar, excluir")
    print("2 - Gêneros e plataformas (PostgreSQL)")
    print("3 - Avaliações (MongoDB): listar, cadastrar, alterar, excluir")
    print("4 - Ranking: jogos + avaliação média (PostgreSQL + MongoDB)")
    print("5 - Ficha de um jogo (PostgreSQL + MongoDB)")
    print("6 - Tentar inserir avaliação inválida ($jsonSchema)")
    print("7 - Ver regras de validação e índices do MongoDB")
    print("0 - Sair")
    return input("Escolha uma opção: ").strip()


def main():
    pg = conectar_postgres()
    mongo = conectar_mongo()
    print("Conectado ao PostgreSQL e ao MongoDB.")

    while True:
        opcao = menu()
        try:
            if opcao == "1":
                menu_jogos(pg, mongo)
            elif opcao == "2":
                menu_cadastros(pg)
            elif opcao == "3":
                menu_avaliacoes(pg, mongo)
            elif opcao == "4":
                ranking(pg, mongo)
            elif opcao == "5":
                detalhes(pg, mongo)
            elif opcao == "6":
                tentar_invalido(mongo)
            elif opcao == "7":
                mostrar_regras_e_indices(mongo)
            elif opcao == "0":
                break
            else:
                print("Opção inválida.")
        except psycopg2.Error as erro:
            pg.rollback()  # desfaz a operação que falhou
            print(f"Erro no PostgreSQL: {erro}")
        except PyMongoError as erro:
            print(f"Erro no MongoDB: {erro}")

    pg.close()
    print("Até logo!")


if __name__ == "__main__":
    main()
