import sys
import time

import psycopg2
from psycopg2.extras import RealDictCursor
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import PG_CONFIG, MONGO_URL, MONGO_DB


def conectar_postgres(tentativas=15):
    for tentativa in range(1, tentativas + 1):
        try:
            return psycopg2.connect(**PG_CONFIG, cursor_factory=RealDictCursor)
        except psycopg2.OperationalError as erro:
            if tentativa == tentativas:
                print(f"Não foi possível conectar ao PostgreSQL: {erro}")
                print("Os containers estão rodando? (docker compose up -d)")
                sys.exit(1)
            if tentativa == 1:
                print("Aguardando o PostgreSQL ficar pronto...")
            time.sleep(1)


def conectar_mongo():
    try:
        cliente = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000)
        cliente.admin.command("ping")
    except PyMongoError as erro:
        print(f"Não foi possível conectar ao MongoDB: {erro}")
        print("Os containers estão rodando? (docker compose up -d)")
        sys.exit(1)
    return cliente[MONGO_DB]
