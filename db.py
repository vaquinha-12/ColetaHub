
import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()



def conectar():
    try:
        database_url = os.getenv("DATABASE_URL")

        if not database_url:
            print("Erro: DATABASE_URL não encontrada.")
            return None

        conexao = psycopg.connect(
            database_url,
            row_factory=dict_row,
            sslmode="require",
            connect_timeout=10
        )

        return conexao

    except psycopg.Error as erro:
        print(f"Erro ao conectar ao Supabase: {erro}")
        return None
