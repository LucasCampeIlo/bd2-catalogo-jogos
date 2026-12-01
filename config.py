"""Configurações: lê usuário, senha e endereços dos bancos do arquivo .env."""
import os

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))


def carregar_env(caminho):
    """Lê as linhas CHAVE=valor do .env e coloca nas variáveis de ambiente."""
    if not os.path.exists(caminho):
        return
    with open(caminho, encoding="utf-8") as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if not linha or linha.startswith("#") or "=" not in linha:
                continue
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))


carregar_env(os.path.join(PASTA_PROJETO, ".env"))

# PostgreSQL
PG_CONFIG = {
    "host": os.getenv("PG_HOST", "localhost"),
    "port": int(os.getenv("PG_PORT", "5433")),
    "dbname": os.getenv("POSTGRES_DB", "catalogo"),
    "user": os.getenv("POSTGRES_USER", "bd2"),
    "password": os.getenv("POSTGRES_PASSWORD", ""),
}

# MongoDB
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27018")
MONGO_DB = os.getenv("MONGO_DB", "catalogo")
