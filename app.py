
import os
import re

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

from db import conectar

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")


def email_valido(email):
    return re.fullmatch(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        email
    ) is not None


@app.route("/")
def inicio():
    if "usuario_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        confirmar_senha = request.form.get("confirmar_senha", "")

        if not nome or not email or not senha or not confirmar_senha:
            flash("Preencha todos os campos.", "erro")
            return redirect(url_for("cadastro"))

        if len(nome) > 100:
            flash("O nome deve ter no máximo 100 caracteres.", "erro")
            return redirect(url_for("cadastro"))

        if not email_valido(email) or len(email) > 150:
            flash("Informe um e-mail válido.", "erro")
            return redirect(url_for("cadastro"))

        if len(senha) < 8:
            flash("A senha precisa ter pelo menos 8 caracteres.", "erro")
            return redirect(url_for("cadastro"))

        if senha != confirmar_senha:
            flash("As senhas não são iguais.", "erro")
            return redirect(url_for("cadastro"))

        conexao = conectar()

        if conexao is None:
            flash("Não foi possível acessar o banco de dados.", "erro")
            return redirect(url_for("cadastro"))

        cursor = None

        try:
            cursor = conexao.cursor()

            cursor.execute(
                "SELECT id FROM usuarios WHERE email = %s",
                (email,)
            )

            if cursor.fetchone():
                flash("Este e-mail já está cadastrado.", "erro")
                return redirect(url_for("cadastro"))

            senha_hash = generate_password_hash(senha)

            cursor.execute(
                """
                INSERT INTO usuarios (nome, email, senha_hash)
                VALUES (%s, %s, %s)
                """,
                (nome, email, senha_hash)
            )

            conexao.commit()

            flash("Conta criada com sucesso! Faça seu login.", "sucesso")
            return redirect(url_for("login"))

        except Exception as erro:
            conexao.rollback()
            print("Erro no cadastro:", erro)
            flash("Ocorreu um erro ao criar sua conta.", "erro")
            return redirect(url_for("cadastro"))

        finally:
            if cursor:
                cursor.close()
            conexao.close()

    return render_template("cadastro.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")

        if not email or not senha:
            flash("Informe seu e-mail e sua senha.", "erro")
            return redirect(url_for("login"))

        conexao = conectar()

        if conexao is None:
            flash("Não foi possível acessar o banco de dados.", "erro")
            return redirect(url_for("login"))

        cursor = None

        try:
            cursor = conexao.cursor()

            cursor.execute(
                """
                SELECT id, nome, email, senha_hash
                FROM usuarios
                WHERE email = %s
                """,
                (email,)
            )

            usuario = cursor.fetchone()

            if usuario and check_password_hash(
                usuario["senha_hash"], senha
            ):
                session.clear()
                session["usuario_id"] = usuario["id"]
                session["usuario_nome"] = usuario["nome"]

                return redirect(url_for("dashboard"))

            flash("E-mail ou senha incorretos.", "erro")
            return redirect(url_for("login"))

        except Exception as erro:
            print("Erro no login:", erro)
            flash("Ocorreu um erro ao entrar.", "erro")
            return redirect(url_for("login"))

        finally:
            if cursor:
                cursor.close()
            conexao.close()

    return render_template("login.html")



@app.route("/dashboard")
def dashboard():

    if "usuario_id" not in session:
        flash("Faça login para acessar o sistema.", "erro")
        return redirect(url_for("login"))

    usuario_id = session["usuario_id"]

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("login"))

    cursor = None

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                COALESCE((
                    SELECT SUM(quantidade)
                    FROM usuario_figurinhas
                    WHERE usuario_id = %s
                      AND tipo = 'TENHO'
                ), 0) AS figurinhas_tenho,

                COALESCE((
                    SELECT SUM(quantidade)
                    FROM usuario_figurinhas
                    WHERE usuario_id = %s
                      AND tipo = 'PRECISO'
                ), 0) AS figurinhas_preciso,

                (
                    SELECT COUNT(*)
                    FROM trocas
                    WHERE usuario_destino = %s
                      AND status = 'PENDENTE'
                ) AS solicitacoes_pendentes,

                (
                    SELECT COUNT(*)
                    FROM trocas
                    WHERE (
                        usuario_solicitante = %s
                        OR usuario_destino = %s
                    )
                    AND status = 'ACEITA'
                ) AS trocas_aceitas
        """, (
            usuario_id,
            usuario_id,
            usuario_id,
            usuario_id,
            usuario_id
        ))

        resumo = cursor.fetchone()

        return render_template(
            "dashboard.html",
            nome=session.get("usuario_nome"),
            resumo=resumo
        )

    except Exception as erro:
        print("Erro ao carregar dashboard:", erro)
        flash("Não foi possível carregar o painel.", "erro")
        return redirect(url_for("login"))

    finally:
        if cursor:
            cursor.close()

        conexao.close()



@app.route("/logout")
def logout():
    session.clear()
    flash("Você saiu da sua conta.", "sucesso")
    return redirect(url_for("login"))


@app.route("/figurinhas", methods=["GET", "POST"])
def figurinhas():
    if "usuario_id" not in session:
        flash("Faça login para acessar suas figurinhas.", "erro")
        return redirect(url_for("login"))

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("dashboard"))

    cursor = None

    try:
        cursor = conexao.cursor()

        if request.method == "POST":
            figurinha_id = request.form.get("figurinha_id", type=int)
            tipo = request.form.get("tipo")
            quantidade = request.form.get("quantidade", type=int)

            if tipo not in ["TENHO", "PRECISO"]:
                flash("Selecione uma opção válida.", "erro")
                return redirect(url_for("figurinhas"))

            if not figurinha_id or not quantidade or quantidade < 1:
                flash("Informe uma figurinha e uma quantidade válida.", "erro")
                return redirect(url_for("figurinhas"))

            cursor.execute(
                "SELECT id FROM figurinhas WHERE id = %s",
                (figurinha_id,)
            )

            if not cursor.fetchone():
                flash("Figurinha não encontrada.", "erro")
                return redirect(url_for("figurinhas"))

            cursor.execute(
                """
                INSERT INTO usuario_figurinhas
                    (usuario_id, figurinha_id, tipo, quantidade)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (usuario_id, figurinha_id, tipo)
                DO UPDATE SET quantidade = EXCLUDED.quantidade
                """,
                (
                    session["usuario_id"],
                    figurinha_id,
                    tipo,
                    quantidade
                )
            )

            conexao.commit()
            flash("Figurinha registrada com sucesso!", "sucesso")
            return redirect(url_for("figurinhas"))

        cursor.execute("""
            SELECT f.id, f.codigo, f.descricao, a.nome AS album
            FROM figurinhas f
            INNER JOIN albuns a ON a.id = f.album_id
            ORDER BY a.nome, f.codigo
        """)

        lista_figurinhas = cursor.fetchall()

        cursor.execute("""
            SELECT uf.figurinha_id, uf.tipo, uf.quantidade
            FROM usuario_figurinhas uf
            WHERE uf.usuario_id = %s
        """, (session["usuario_id"],))

        registros = cursor.fetchall()

        return render_template(
            "figurinhas.html",
            figurinhas=lista_figurinhas,
            registros=registros
        )

    except Exception as erro:
        conexao.rollback()
        print("Erro nas figurinhas:", erro)
        flash("Ocorreu um erro ao carregar as figurinhas.", "erro")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()
        conexao.close()


@app.route("/trocas-sugeridas")
def trocas_sugeridas():
    if "usuario_id" not in session:
        flash("Faça login para acessar as sugestões.", "erro")
        return redirect(url_for("login"))

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("dashboard"))

    cursor = None

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                u.id AS usuario_id,
                SPLIT_PART(u.nome, ' ', 1) AS nome,
                f.id AS figurinha_id,
                f.codigo,
                f.descricao,
                a.nome AS album,
                minha.quantidade AS quantidade_precisa,
                deles.quantidade AS quantidade_disponivel

            FROM usuario_figurinhas AS minha

            INNER JOIN figurinhas AS f
                ON f.id = minha.figurinha_id

            INNER JOIN albuns AS a
                ON a.id = f.album_id

            INNER JOIN usuario_figurinhas AS deles
                ON deles.figurinha_id = minha.figurinha_id
                AND deles.tipo = 'TENHO'
                AND deles.usuario_id <> minha.usuario_id

            INNER JOIN usuarios AS u
                ON u.id = deles.usuario_id

            WHERE minha.usuario_id = %s
              AND minha.tipo = 'PRECISO'

            ORDER BY a.nome, f.codigo, u.nome
        """, (session["usuario_id"],))

        sugestoes = cursor.fetchall()

        return render_template(
            "trocas_sugeridas.html",
            sugestoes=sugestoes
        )

    except Exception as erro:
        print("Erro ao buscar sugestões:", erro)
        flash("Não foi possível carregar as sugestões.", "erro")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()
        conexao.close()


@app.route(
    "/solicitar-troca/<int:figurinha_id>/<int:usuario_destino>",
    methods=["POST"]
)
def solicitar_troca(figurinha_id, usuario_destino):

    if "usuario_id" not in session:
        flash("Faça login para solicitar uma troca.", "erro")
        return redirect(url_for("login"))

    usuario_solicitante = session["usuario_id"]

    if usuario_solicitante == usuario_destino:
        flash("Você não pode solicitar uma troca para si mesmo.", "erro")
        return redirect(url_for("trocas_sugeridas"))

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("trocas_sugeridas"))

    cursor = None

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT figurinha_id
            FROM usuario_figurinhas
            WHERE usuario_id = %s
              AND figurinha_id = %s
              AND tipo = 'TENHO'
              AND quantidade > 0
        """, (usuario_destino, figurinha_id))

        if not cursor.fetchone():
            flash("Essa figurinha não está mais disponível.", "erro")
            return redirect(url_for("trocas_sugeridas"))

        cursor.execute("""
            SELECT figurinha_id
            FROM usuario_figurinhas
            WHERE usuario_id = %s
              AND figurinha_id = %s
              AND tipo = 'PRECISO'
        """, (usuario_solicitante, figurinha_id))

        if not cursor.fetchone():
            flash("Você não precisa dessa figurinha.", "erro")
            return redirect(url_for("trocas_sugeridas"))

        cursor.execute("""
            SELECT id
            FROM trocas
            WHERE usuario_solicitante = %s
              AND usuario_destino = %s
              AND figurinha_id = %s
              AND status = 'PENDENTE'
        """, (usuario_solicitante, usuario_destino, figurinha_id))

        if cursor.fetchone():
            flash("Você já possui uma solicitação pendente.", "erro")
            return redirect(url_for("trocas_sugeridas"))

        cursor.execute("""
            INSERT INTO trocas (
                usuario_solicitante,
                usuario_destino,
                figurinha_id,
                status
            )
            VALUES (%s, %s, %s, 'PENDENTE')
        """, (usuario_solicitante, usuario_destino, figurinha_id))

        conexao.commit()

        flash("Solicitação enviada com sucesso!", "sucesso")

    except Exception as erro:
        conexao.rollback()
        print("Erro ao solicitar troca:", erro)
        flash("Não foi possível enviar a solicitação.", "erro")

    finally:
        if cursor:
            cursor.close()
        conexao.close()

    return redirect(url_for("trocas_sugeridas"))


@app.route("/minhas-solicitacoes")
def minhas_solicitacoes():

    if "usuario_id" not in session:
        flash("Faça login para acessar suas solicitações.", "erro")
        return redirect(url_for("login"))

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("dashboard"))

    cursor = None

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                t.id,
                t.status,
                t.criado_em,
                u.nome AS solicitante,
                f.codigo,
                a.nome AS album
            FROM trocas t
            INNER JOIN usuarios u
                ON u.id = t.usuario_solicitante
            INNER JOIN figurinhas f
                ON f.id = t.figurinha_id
            INNER JOIN albuns a
                ON a.id = f.album_id
            WHERE t.usuario_destino = %s
            ORDER BY t.criado_em DESC
        """, (session["usuario_id"],))

        recebidas = cursor.fetchall()

        cursor.execute("""
            SELECT
                t.id,
                t.status,
                t.criado_em,
                u.nome AS destinatario,
                f.codigo,
                a.nome AS album
            FROM trocas t
            INNER JOIN usuarios u
                ON u.id = t.usuario_destino
            INNER JOIN figurinhas f
                ON f.id = t.figurinha_id
            INNER JOIN albuns a
                ON a.id = f.album_id
            WHERE t.usuario_solicitante = %s
            ORDER BY t.criado_em DESC
        """, (session["usuario_id"],))

        enviadas = cursor.fetchall()

        return render_template(
            "minhas_solicitacoes.html",
            recebidas=recebidas,
            enviadas=enviadas
        )

    except Exception as erro:
        print("Erro nas solicitações:", erro)
        flash("Não foi possível carregar as solicitações.", "erro")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()
        conexao.close()


@app.route(
    "/responder-troca/<int:troca_id>/<acao>",
    methods=["POST"]
)
def responder_troca(troca_id, acao):

    if "usuario_id" not in session:
        flash("Faça login para continuar.", "erro")
        return redirect(url_for("login"))

    if acao not in ["aceitar", "recusar"]:
        flash("Ação inválida.", "erro")
        return redirect(url_for("minhas_solicitacoes"))

    novo_status = "ACEITA" if acao == "aceitar" else "RECUSADA"

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("minhas_solicitacoes"))

    cursor = None

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE trocas
            SET status = %s
            WHERE id = %s
              AND usuario_destino = %s
              AND status = 'PENDENTE'
        """, (
            novo_status,
            troca_id,
            session["usuario_id"]
        ))

        if cursor.rowcount == 0:
            conexao.rollback()
            flash(
                "Solicitação não encontrada ou já respondida.",
                "erro"
            )
        else:
            conexao.commit()

            if acao == "aceitar":
                flash("Solicitação aceita com sucesso!", "sucesso")
            else:
                flash("Solicitação recusada.", "sucesso")

    except Exception as erro:
        conexao.rollback()
        print("Erro ao responder solicitação:", erro)
        flash("Não foi possível responder à solicitação.", "erro")

    finally:
        if cursor:
            cursor.close()
        conexao.close()

    return redirect(url_for("minhas_solicitacoes"))


@app.route("/confirmar-troca/<int:troca_id>", methods=["POST"])
def confirmar_troca(troca_id):

    if "usuario_id" not in session:
        flash("Faça login para continuar.", "erro")
        return redirect(url_for("login"))

    usuario_id = session["usuario_id"]

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("minhas_solicitacoes"))

    cursor = None

    try:
        cursor = conexao.cursor()

        # Busca a troca e bloqueia o registro durante a confirmação.
        cursor.execute("""
            SELECT
                id,
                usuario_solicitante,
                usuario_destino,
                status,
                confirmacao_solicitante,
                confirmacao_destino
            FROM trocas
            WHERE id = %s
            FOR UPDATE
        """, (troca_id,))

        troca = cursor.fetchone()

        if not troca:
            flash("Troca não encontrada.", "erro")
            return redirect(url_for("minhas_solicitacoes"))

        # Verifica se o usuário participa dessa troca.
        if usuario_id not in (
            troca["usuario_solicitante"],
            troca["usuario_destino"]
        ):
            flash("Você não tem permissão para confirmar esta troca.", "erro")
            return redirect(url_for("minhas_solicitacoes"))

        if troca["status"] != "ACEITA":
            flash("Esta troca não está disponível para confirmação.", "erro")
            return redirect(url_for("minhas_solicitacoes"))

        # Registra a confirmação do participante.
        if usuario_id == troca["usuario_solicitante"]:

            if troca["confirmacao_solicitante"]:
                flash("Você já confirmou esta troca.", "erro")
                return redirect(url_for("minhas_solicitacoes"))

            cursor.execute("""
                UPDATE trocas
                SET confirmacao_solicitante = TRUE
                WHERE id = %s
            """, (troca_id,))

            confirmacao_solicitante = True
            confirmacao_destino = bool(troca["confirmacao_destino"])

        else:

            if troca["confirmacao_destino"]:
                flash("Você já confirmou esta troca.", "erro")
                return redirect(url_for("minhas_solicitacoes"))

            cursor.execute("""
                UPDATE trocas
                SET confirmacao_destino = TRUE
                WHERE id = %s
            """, (troca_id,))

            confirmacao_solicitante = bool(troca["confirmacao_solicitante"])
            confirmacao_destino = True

        # A troca só é concluída quando os dois confirmam.
        if confirmacao_solicitante and confirmacao_destino:

            cursor.execute("""
                UPDATE trocas
                SET status = 'CONCLUIDA'
                WHERE id = %s
            """, (troca_id,))

            flash("Troca concluída com sucesso!", "sucesso")

        else:
            flash(
                "Sua confirmação foi registrada. "
                "Aguardando a confirmação do outro participante.",
                "sucesso"
            )

        conexao.commit()

    except Exception as erro:
        conexao.rollback()
        print("Erro ao confirmar troca:", erro)
        flash("Não foi possível confirmar a troca.", "erro")

    finally:
        if cursor:
            cursor.close()

        conexao.close()

    return redirect(url_for("minhas_solicitacoes"))


@app.route("/chat")
def chat():

    if "usuario_id" not in session:
        flash("Faça login para acessar o chat.", "erro")
        return redirect(url_for("login"))

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("dashboard"))

    cursor = None

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                t.id AS troca_id,
                t.criado_em,
                CASE
                    WHEN t.usuario_solicitante = %s
                    THEN destino.nome
                    ELSE solicitante.nome
                END AS participante,
                f.codigo,
                a.nome AS album

            FROM trocas t

            INNER JOIN usuarios solicitante
                ON solicitante.id = t.usuario_solicitante

            INNER JOIN usuarios destino
                ON destino.id = t.usuario_destino

            INNER JOIN figurinhas f
                ON f.id = t.figurinha_id

            INNER JOIN albuns a
                ON a.id = f.album_id

            WHERE (
                t.usuario_solicitante = %s
                OR t.usuario_destino = %s
            )
            AND t.status = 'ACEITA'

            ORDER BY t.criado_em DESC
        """, (
            session["usuario_id"],
            session["usuario_id"],
            session["usuario_id"]
        ))

        conversas = cursor.fetchall()

        return render_template(
            "chat.html",
            conversas=conversas
        )

    except Exception as erro:
        print("Erro ao carregar conversas:", erro)
        flash("Não foi possível carregar o chat.", "erro")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()

        conexao.close()


@app.route("/conversa/<int:troca_id>", methods=["GET", "POST"])
def conversa(troca_id):

    if "usuario_id" not in session:
        flash("Faça login para acessar o chat.", "erro")
        return redirect(url_for("login"))

    usuario_id = session["usuario_id"]

    conexao = conectar()

    if conexao is None:
        flash("Não foi possível acessar o banco de dados.", "erro")
        return redirect(url_for("chat"))

    cursor = None

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                t.id,
                CASE
                    WHEN t.usuario_solicitante = %s
                    THEN destino.nome
                    ELSE solicitante.nome
                END AS participante,
                f.codigo,
                a.nome AS album

            FROM trocas t

            INNER JOIN usuarios solicitante
                ON solicitante.id = t.usuario_solicitante

            INNER JOIN usuarios destino
                ON destino.id = t.usuario_destino

            INNER JOIN figurinhas f
                ON f.id = t.figurinha_id

            INNER JOIN albuns a
                ON a.id = f.album_id

            WHERE t.id = %s
              AND t.status = 'ACEITA'
              AND (
                  t.usuario_solicitante = %s
                  OR t.usuario_destino = %s
              )
        """, (
            usuario_id,
            troca_id,
            usuario_id,
            usuario_id
        ))

        dados_conversa = cursor.fetchone()

        if not dados_conversa:
            flash(
                "Conversa não encontrada ou você não tem permissão.",
                "erro"
            )
            return redirect(url_for("chat"))

        if request.method == "POST":

            conteudo = request.form.get("conteudo", "").strip()

            if not conteudo:
                flash("Digite uma mensagem antes de enviar.", "erro")

            elif len(conteudo) > 2000:
                flash("A mensagem deve ter no máximo 2000 caracteres.", "erro")

            else:
                cursor.execute("""
                    INSERT INTO mensagens (
                        troca_id,
                        remetente_id,
                        conteudo
                    )
                    VALUES (%s, %s, %s)
                """, (
                    troca_id,
                    usuario_id,
                    conteudo
                ))

                conexao.commit()

                return redirect(
                    url_for("conversa", troca_id=troca_id)
                )

        cursor.execute("""
            SELECT
                m.id,
                m.remetente_id,
                m.conteudo,
                m.criado_em,
                u.nome AS remetente

            FROM mensagens m

            INNER JOIN usuarios u
                ON u.id = m.remetente_id

            WHERE m.troca_id = %s

            ORDER BY m.criado_em ASC, m.id ASC
        """, (troca_id,))

        mensagens = cursor.fetchall()

        return render_template(
            "conversa.html",
            conversa=dados_conversa,
            mensagens=mensagens,
            usuario_id=usuario_id
        )

    except Exception as erro:
        conexao.rollback()
        print("Erro na conversa:", erro)
        flash("Não foi possível carregar a conversa.", "erro")
        return redirect(url_for("chat"))

    finally:
        if cursor:
            cursor.close()

        conexao.close()


if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
