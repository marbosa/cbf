"""Interface gráfica (web) do banco de dados do futebol brasileiro.

Este arquivo cuida só das telas: lê o formulário, chama as funções de db.py
(a camada de persistência) e mostra o resultado. Nenhum SQL é escrito aqui.

Para rodar:  python app.py   e abrir http://127.0.0.1:5000
"""

from datetime import date, datetime, time

from flask import Flask, Response, flash, redirect, render_template, request

import db
from tabelas import MENU, TABELAS

app = Flask(__name__)
app.secret_key = "projeto-bd-cbf"   # necessário para as mensagens de aviso (flash)


# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------

@app.context_processor
def dados_do_menu():
    # deixa o menu disponível em todas as páginas
    return {"menu": [(nome, TABELAS[nome]["titulo"]) for nome in MENU]}


def mensagem_de_erro(erro):
    """Transforma o erro do PostgreSQL em uma frase para o usuário."""
    codigo = getattr(erro, "sqlstate", None)
    if codigo == "23503":   # violação de chave estrangeira
        return ("Operação recusada pelo banco: existem registros ligados a este "
                "(integridade referencial).")
    if codigo == "23505":   # violação de UNIQUE / chave primária
        return "Já existe um registro com esse valor."
    if codigo == "23514":   # violação de CHECK
        return "Os dados não passaram em uma regra do banco (ex.: mandante igual ao visitante)."
    if codigo == "23502":   # NOT NULL
        return "Um campo obrigatório ficou vazio."
    if codigo == "P0001":   # RAISE EXCEPTION da procedure
        return erro.diag.message_primary
    return "Erro do banco de dados: " + str(erro)


def ler_formulario(tabela):
    """Lê os campos do formulário na ordem de tabelas.py. Campo vazio vira NULL."""
    valores = []
    for campo in TABELAS[tabela]["campos"]:
        nome = campo["nome"]
        if campo["tipo"] == "sim_nao":
            valores.append(nome in request.form)          # checkbox marcado ou não
        elif campo["tipo"] == "arquivo":
            arquivo = request.files.get(nome)
            if arquivo and arquivo.filename:
                valores.append(arquivo.read())             # bytes da imagem -> BYTEA
            else:
                valores.append(None)
        else:
            texto = request.form.get(nome, "").strip()
            valores.append(texto if texto != "" else None)
    return valores


def para_o_formulario(valor):
    """Formata o valor do banco do jeito que o campo HTML espera."""
    if valor is None:
        return ""
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%dT%H:%M")
    if isinstance(valor, date):
        return valor.strftime("%Y-%m-%d")
    if isinstance(valor, time):
        return valor.strftime("%H:%M:%S")
    return valor


def para_a_tela(valor):
    """Formata o valor do banco para mostrar na lista."""
    if valor is None:
        return ""
    if valor is True:
        return "Sim"
    if valor is False:
        return "Não"
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y %H:%M")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    if isinstance(valor, time):
        return valor.strftime("%H:%M:%S")
    return valor


app.jinja_env.filters["tela"] = para_a_tela


def mostrar_formulario(tabela, valores, id_registro=None):
    opcoes = {}
    for campo in TABELAS[tabela]["campos"]:
        if campo["tipo"] == "fk":
            opcoes[campo["nome"]] = db.opcoes(campo["ref"])
    return render_template("formulario.html", tabela=tabela, config=TABELAS[tabela],
                           valores=valores, opcoes=opcoes, id_registro=id_registro)


# ---------------------------------------------------------------------------
# CRUD: as mesmas rotas servem para todas as tabelas de tabelas.py
# ---------------------------------------------------------------------------

@app.route("/")
def inicio():
    return render_template("inicio.html")


# READ: listar e pesquisar
@app.route("/<tabela>")
def lista(tabela):
    if tabela not in TABELAS:
        return "Página não encontrada", 404
    busca = request.args.get("busca", "").strip()
    registros = db.listar(tabela, busca)
    return render_template("lista.html", tabela=tabela, config=TABELAS[tabela],
                           registros=registros, busca=busca)


# CREATE: cadastrar
@app.route("/<tabela>/novo", methods=["GET", "POST"])
def novo(tabela):
    if request.method == "POST":
        try:
            db.inserir(tabela, ler_formulario(tabela))
            flash("Cadastro salvo.", "ok")
            return redirect("/" + tabela)
        except Exception as erro:
            flash(mensagem_de_erro(erro), "erro")
            return mostrar_formulario(tabela, request.form)
    return mostrar_formulario(tabela, {})


# UPDATE: editar
@app.route("/<tabela>/<int:id_registro>/editar", methods=["GET", "POST"])
def editar(tabela, id_registro):
    if request.method == "POST":
        valores = ler_formulario(tabela)
        comando = "alterar"
        # time sem brasão novo: usa o UPDATE que não mexe na coluna brasao
        if tabela == "time" and valores[-1] is None:
            valores = valores[:-1]
            comando = "alterar_sem_brasao"
        try:
            db.alterar(tabela, id_registro, valores, comando)
            flash("Alteração salva.", "ok")
            return redirect("/" + tabela)
        except Exception as erro:
            flash(mensagem_de_erro(erro), "erro")
            return mostrar_formulario(tabela, request.form, id_registro)

    registro = db.buscar(tabela, id_registro)
    valores = {}
    for campo in TABELAS[tabela]["campos"]:
        valores[campo["nome"]] = para_o_formulario(registro.get(campo["nome"]))
    return mostrar_formulario(tabela, valores, id_registro)


# DELETE: excluir
@app.route("/<tabela>/<int:id_registro>/excluir", methods=["POST"])
def excluir(tabela, id_registro):
    try:
        db.excluir(tabela, id_registro)
        flash("Registro excluído.", "ok")
    except Exception as erro:
        flash(mensagem_de_erro(erro), "erro")
    return redirect("/" + tabela)


# ---------------------------------------------------------------------------
# Dado binário: devolve a imagem do brasão guardada no banco
# ---------------------------------------------------------------------------

@app.route("/time/<int:id_time>/brasao")
def brasao(id_time):
    dados = db.ler_brasao(id_time)
    if dados is None:
        return "Sem brasão", 404
    dados = bytes(dados)
    if dados.startswith(b"\x89PNG"):
        tipo = "image/png"
    elif dados.startswith(b"\xff\xd8"):
        tipo = "image/jpeg"
    elif b"<svg" in dados[:200]:
        tipo = "image/svg+xml"
    else:
        tipo = "application/octet-stream"
    return Response(dados, mimetype=tipo)


# ---------------------------------------------------------------------------
# VIEW: artilharia
# ---------------------------------------------------------------------------

@app.route("/artilharia")
def artilharia():
    return render_template("artilharia.html", linhas=db.artilharia())


# ---------------------------------------------------------------------------
# Partida: várias tabelas relacionadas + PROCEDURE registrar_gol
# ---------------------------------------------------------------------------

@app.route("/partida/<int:id_partida>")
def partida(id_partida):
    return render_template("partida.html",
                           p=db.detalhe_partida(id_partida),
                           gols=db.gols_da_partida(id_partida),
                           faltas=db.faltas_da_partida(id_partida),
                           arbitragem=db.arbitragem_da_partida(id_partida),
                           oficiais=db.opcoes("oficial_arbitragem"),
                           jogadores=db.jogadores_da_partida(id_partida))


@app.route("/partida/<int:id_partida>/gol", methods=["POST"])
def registrar_gol(id_partida):
    try:
        db.registrar_gol(id_partida, request.form["id_jogador"],
                         request.form["minutagem"], request.form.get("tipo_gol") or None)
        flash("Gol registrado pela procedure registrar_gol.", "ok")
    except Exception as erro:
        flash(mensagem_de_erro(erro), "erro")
    return redirect(f"/partida/{id_partida}")


@app.route("/partida/<int:id_partida>/arbitragem", methods=["POST"])
def escalar(id_partida):
    try:
        db.escalar_oficial(id_partida, request.form["id_oficial"], request.form["funcao"])
        flash("Oficial escalado.", "ok")
    except Exception as erro:
        flash(mensagem_de_erro(erro), "erro")
    return redirect(f"/partida/{id_partida}")


@app.route("/partida/<int:id_partida>/arbitragem/<int:id_oficial>/remover", methods=["POST"])
def desescalar(id_partida, id_oficial):
    db.remover_oficial(id_partida, id_oficial)
    flash("Oficial retirado da partida.", "ok")
    return redirect(f"/partida/{id_partida}")


# ---------------------------------------------------------------------------
# Time: elenco (N:N entre time e jogador)
# ---------------------------------------------------------------------------

@app.route("/time/<int:id_time>")
def time_detalhe(id_time):
    return render_template("time.html", t=db.buscar("time", id_time),
                           elenco=db.elenco_do_time(id_time),
                           jogadores=db.opcoes("jogador"),
                           hoje=date.today().strftime("%Y-%m-%d"))


@app.route("/time/<int:id_time>/elenco", methods=["POST"])
def contratar(id_time):
    try:
        db.adicionar_ao_elenco(id_time, request.form["id_jogador"], request.form["data_inicio"])
        flash("Jogador adicionado ao elenco.", "ok")
    except Exception as erro:
        flash(mensagem_de_erro(erro), "erro")
    return redirect(f"/time/{id_time}")


@app.route("/time/<int:id_time>/elenco/<int:id_jogador>/remover", methods=["POST"])
def dispensar(id_time, id_jogador):
    db.remover_do_elenco(id_time, id_jogador)
    flash("Jogador retirado do elenco.", "ok")
    return redirect(f"/time/{id_time}")


if __name__ == "__main__":
    app.run(debug=True)
