"""Conexão com os dois bancos: PostgreSQL (psycopg2) e MongoDB (pymongo)."""
import sys

import psycopg2
from psycopg2.extras import RealDictCursor
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import PG_CONFIG, MONGO_URL, MONGO_DB


def conectar_postgres():
    """Abre a conexão com o PostgreSQL. Cada linha do SELECT vem como dicionário."""
    try:
        return psycopg2.connect(**PG_CONFIG, cursor_factory=RealDictCursor)
    except psycopg2.OperationalError as erro:
        print(f"Não foi possível conectar ao PostgreSQL: {erro}")
        print("Os containers estão rodando? (docker compose up -d)")
        sys.exit(1)


def conectar_mongo():
    """Conecta ao MongoDB e devolve o banco 'catalogo'."""
    try:
        cliente = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000)
        cliente.admin.command("ping")  # testa a conexão de verdade
    except PyMongoError as erro:
        print(f"Não foi possível conectar ao MongoDB: {erro}")
        print("Os containers estão rodando? (docker compose up -d)")
        sys.exit(1)
    return cliente[MONGO_DB]
