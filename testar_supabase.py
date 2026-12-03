
from db import conectar


conexao = conectar()

if conexao:
    print("Conexão com o banco de dados realizada com sucesso!")

    cursor = conexao.cursor()
    cursor.execute("SHOW TABLES")

    tabelas = cursor.fetchall()

    print("\nTabelas encontradas:")

    for tabela in tabelas:
        print("-", tabela[0])

    cursor.close()
    conexao.close()

else:
    print("Não foi possível conectar ao banco de dados.")
