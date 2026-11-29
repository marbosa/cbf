"""Camada de persistência: o único arquivo que conversa com o PostgreSQL.

Cada tabela tem os seus comandos SQL escritos por extenso no dicionário SQL.
As telas (app.py) nunca escrevem SQL: elas chamam as funções deste arquivo.

Os valores digitados pelo usuário vão sempre como parâmetros (%s), nunca
colados no texto do SQL. Isso evita SQL injection.
"""

import psycopg
from psycopg.rows import dict_row

# Nome do banco. Para usar outro usuário/senha, troque aqui,
# por exemplo: "dbname=futebol_cbf user=postgres password=1234 host=localhost"
CONEXAO = "dbname=futebol_cbf"


def conectar():
    # dict_row faz cada linha voltar como dicionário: linha["nome"]
    return psycopg.connect(CONEXAO, row_factory=dict_row)


# ---------------------------------------------------------------------------
# Comandos SQL de cada tabela
#   listar  -> SELECT com JOIN para mostrar o nome no lugar da FK
#   buscar  -> SELECT de um registro (para preencher o formulário de edição)
#   inserir -> INSERT (o id é gerado pelo banco: GENERATED ALWAYS AS IDENTITY)
#   alterar -> UPDATE
#   excluir -> DELETE
#   opcoes  -> id e nome, para as listas de escolha das chaves estrangeiras
# A ordem dos %s do INSERT e do UPDATE é a mesma ordem dos campos em tabelas.py.
# ---------------------------------------------------------------------------

SQL = {
    "federacao": {
        "listar": """
            SELECT id, nome, sigla, uf, abrangencia, data_fundacao
            FROM federacao
            WHERE nome ILIKE %s
            ORDER BY nome""",
        "buscar": "SELECT * FROM federacao WHERE id = %s",
        "inserir": """
            INSERT INTO federacao (nome, sigla, uf, abrangencia, data_fundacao)
            VALUES (%s, %s, %s, %s, %s)""",
        "alterar": """
            UPDATE federacao
            SET nome = %s, sigla = %s, uf = %s, abrangencia = %s, data_fundacao = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM federacao WHERE id = %s",
        "opcoes": "SELECT id, nome FROM federacao ORDER BY nome",
    },
    "time": {
        "listar": """
            SELECT t.id, t.nome_fantasia, t.sigla, f.sigla AS federacao, t.estado,
                   t.presidente, t.cores, t.data_fundacao
            FROM "time" t
            JOIN federacao f ON f.id = t.id_federacao
            WHERE t.nome_fantasia ILIKE %s
            ORDER BY t.nome_fantasia""",
        "buscar": """
            SELECT id, nome_fantasia, sigla, id_federacao, estado, presidente, cores, data_fundacao
            FROM "time" WHERE id = %s""",
        "inserir": """
            INSERT INTO "time" (nome_fantasia, sigla, id_federacao, estado, presidente,
                                cores, data_fundacao, brasao)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        "alterar": """
            UPDATE "time"
            SET nome_fantasia = %s, sigla = %s, id_federacao = %s, estado = %s,
                presidente = %s, cores = %s, data_fundacao = %s, brasao = %s
            WHERE id = %s""",
        # usado quando a pessoa edita o time sem enviar um brasão novo
        "alterar_sem_brasao": """
            UPDATE "time"
            SET nome_fantasia = %s, sigla = %s, id_federacao = %s, estado = %s,
                presidente = %s, cores = %s, data_fundacao = %s
            WHERE id = %s""",
        "excluir": 'DELETE FROM "time" WHERE id = %s',
        "opcoes": 'SELECT id, nome_fantasia AS nome FROM "time" ORDER BY nome_fantasia',
    },
    "jogador": {
        "listar": """
            SELECT j.id, j.nome, j.posicao, t.nome_fantasia AS time, j.nacionalidade,
                   j.data_nascimento, j.status, j.contrato, j.altura
            FROM jogador j
            LEFT JOIN elenco_time e ON e.id_jogador = j.id
            LEFT JOIN "time" t ON t.id = e.id_time
            WHERE j.nome ILIKE %s
            ORDER BY j.nome""",
        "buscar": "SELECT * FROM jogador WHERE id = %s",
        "inserir": """
            INSERT INTO jogador (nome, posicao, nacionalidade, data_nascimento,
                                 status, contrato, peso, altura)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        "alterar": """
            UPDATE jogador
            SET nome = %s, posicao = %s, nacionalidade = %s, data_nascimento = %s,
                status = %s, contrato = %s, peso = %s, altura = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM jogador WHERE id = %s",
        "opcoes": "SELECT id, nome FROM jogador ORDER BY nome",
    },
    "membro_comissao": {
        "listar": """
            SELECT m.id, m.nome, m.funcao, t.nome_fantasia AS time
            FROM membro_comissao m
            LEFT JOIN comissao_time c ON c.id_membro_comissao = m.id
            LEFT JOIN "time" t ON t.id = c.id_time
            WHERE m.nome ILIKE %s
            ORDER BY m.nome""",
        "buscar": "SELECT * FROM membro_comissao WHERE id = %s",
        "inserir": "INSERT INTO membro_comissao (nome, funcao) VALUES (%s, %s)",
        "alterar": "UPDATE membro_comissao SET nome = %s, funcao = %s WHERE id = %s",
        "excluir": "DELETE FROM membro_comissao WHERE id = %s",
    },
    "dirigente": {
        "listar": """
            SELECT d.id, d.nome, d.cargo, f.sigla AS federacao, d.data_nascimento
            FROM dirigente d
            JOIN federacao f ON f.id = d.id_federacao
            WHERE d.nome ILIKE %s
            ORDER BY d.nome""",
        "buscar": "SELECT * FROM dirigente WHERE id = %s",
        "inserir": """
            INSERT INTO dirigente (nome, cargo, id_federacao, data_nascimento)
            VALUES (%s, %s, %s, %s)""",
        "alterar": """
            UPDATE dirigente
            SET nome = %s, cargo = %s, id_federacao = %s, data_nascimento = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM dirigente WHERE id = %s",
    },
    "oficial_arbitragem": {
        "listar": """
            SELECT id, nome, categoria, data_nascimento
            FROM oficial_arbitragem
            WHERE nome ILIKE %s
            ORDER BY nome""",
        "buscar": "SELECT * FROM oficial_arbitragem WHERE id = %s",
        "inserir": """
            INSERT INTO oficial_arbitragem (nome, categoria, data_nascimento)
            VALUES (%s, %s, %s)""",
        "alterar": """
            UPDATE oficial_arbitragem
            SET nome = %s, categoria = %s, data_nascimento = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM oficial_arbitragem WHERE id = %s",
        "opcoes": "SELECT id, nome FROM oficial_arbitragem ORDER BY nome",
    },
    "campeonato": {
        "listar": """
            SELECT id, nome, edicao, apelido, divisao, sistema, quantidade_equipes, promocao, "local"
            FROM campeonato
            WHERE nome ILIKE %s
            ORDER BY edicao DESC, nome""",
        "buscar": "SELECT * FROM campeonato WHERE id = %s",
        "inserir": """
            INSERT INTO campeonato (nome, edicao, apelido, divisao, sistema,
                                    quantidade_equipes, promocao, "local")
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        "alterar": """
            UPDATE campeonato
            SET nome = %s, edicao = %s, apelido = %s, divisao = %s, sistema = %s,
                quantidade_equipes = %s, promocao = %s, "local" = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM campeonato WHERE id = %s",
        "opcoes": "SELECT id, nome || ' ' || edicao AS nome FROM campeonato ORDER BY edicao DESC, nome",
    },
    "estadio": {
        "listar": """
            SELECT id, nome, apelido, capacidade, tipo_gramado, data_inauguracao, rua, estado
            FROM estadio
            WHERE nome ILIKE %s OR apelido ILIKE %s
            ORDER BY nome""",
        "buscar": "SELECT * FROM estadio WHERE id = %s",
        "inserir": """
            INSERT INTO estadio (nome, apelido, capacidade, tipo_gramado,
                                 data_inauguracao, rua, estado)
            VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        "alterar": """
            UPDATE estadio
            SET nome = %s, apelido = %s, capacidade = %s, tipo_gramado = %s,
                data_inauguracao = %s, rua = %s, estado = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM estadio WHERE id = %s",
        "opcoes": "SELECT id, nome FROM estadio ORDER BY nome",
    },
    "partida": {
        "listar": """
            SELECT p.id, p.nome, c.apelido || ' ' || c.edicao AS campeonato, p.etapa_campeonato,
                   m.nome_fantasia AS mandante, v.nome_fantasia AS visitante,
                   e.nome AS estadio, p."data", p.publico, p.renda
            FROM partida p
            JOIN campeonato c ON c.id = p.id_campeonato
            JOIN "time" m ON m.id = p.id_time_mandante
            JOIN "time" v ON v.id = p.id_time_visitante
            JOIN estadio e ON e.id = p.id_estadio
            WHERE m.nome_fantasia ILIKE %s OR v.nome_fantasia ILIKE %s
            ORDER BY p."data" """,
        "buscar": "SELECT * FROM partida WHERE id = %s",
        "inserir": """
            INSERT INTO partida (nome, id_campeonato, etapa_campeonato, id_time_mandante,
                                 id_time_visitante, id_estadio, "data", publico, renda, descricao)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        "alterar": """
            UPDATE partida
            SET nome = %s, id_campeonato = %s, etapa_campeonato = %s, id_time_mandante = %s,
                id_time_visitante = %s, id_estadio = %s, "data" = %s, publico = %s,
                renda = %s, descricao = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM partida WHERE id = %s",
        "opcoes": """SELECT id, nome || ' - ' || TO_CHAR("data", 'DD/MM/YYYY') AS nome
                     FROM partida ORDER BY "data" """,
    },
    "gol": {
        "listar": """
            SELECT g.id, p.nome AS partida, j.nome AS jogador, g.minutagem, g.tipo_gol
            FROM gol g
            JOIN partida p ON p.id = g.id_partida
            JOIN jogador j ON j.id = g.id_jogador
            WHERE j.nome ILIKE %s
            ORDER BY p."data", g.minutagem""",
        "buscar": "SELECT * FROM gol WHERE id = %s",
        "inserir": """
            INSERT INTO gol (id_partida, id_jogador, minutagem, tipo_gol)
            VALUES (%s, %s, %s, %s)""",
        "alterar": """
            UPDATE gol
            SET id_partida = %s, id_jogador = %s, minutagem = %s, tipo_gol = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM gol WHERE id = %s",
    },
    "falta": {
        "listar": """
            SELECT f.id, p.nome AS partida, j.nome AS jogador, f.minutagem, f.tipo_falta,
                   f.cartao, f.penalidade_coletiva
            FROM falta f
            JOIN partida p ON p.id = f.id_partida
            JOIN jogador j ON j.id = f.id_jogador
            WHERE j.nome ILIKE %s
            ORDER BY p."data", f.minutagem""",
        "buscar": "SELECT * FROM falta WHERE id = %s",
        "inserir": """
            INSERT INTO falta (id_partida, id_jogador, minutagem, tipo_falta,
                               cartao, penalidade_coletiva)
            VALUES (%s, %s, %s, %s, %s, %s)""",
        "alterar": """
            UPDATE falta
            SET id_partida = %s, id_jogador = %s, minutagem = %s, tipo_falta = %s,
                cartao = %s, penalidade_coletiva = %s
            WHERE id = %s""",
        "excluir": "DELETE FROM falta WHERE id = %s",
    },
}


# ---------------------------------------------------------------------------
# Funções que executam os comandos acima
# ---------------------------------------------------------------------------

def listar(tabela, busca=""):
    comando = SQL[tabela]["listar"]
    texto = "%" + busca + "%"                    # para o ILIKE: contém o texto
    parametros = [texto] * comando.count("%s")   # algumas tabelas buscam em 2 colunas
    with conectar() as conn:
        return conn.execute(comando, parametros).fetchall()


def buscar(tabela, id_registro):
    with conectar() as conn:
        return conn.execute(SQL[tabela]["buscar"], [id_registro]).fetchone()


def inserir(tabela, valores):
    with conectar() as conn:
        conn.execute(SQL[tabela]["inserir"], valores)


def alterar(tabela, id_registro, valores, comando="alterar"):
    with conectar() as conn:
        conn.execute(SQL[tabela][comando], valores + [id_registro])


def excluir(tabela, id_registro):
    with conectar() as conn:
        conn.execute(SQL[tabela]["excluir"], [id_registro])


def opcoes(tabela):
    with conectar() as conn:
        return conn.execute(SQL[tabela]["opcoes"]).fetchall()


# ---------------------------------------------------------------------------
# Dado binário: brasão do time (coluna BYTEA)
# ---------------------------------------------------------------------------

def ler_brasao(id_time):
    with conectar() as conn:
        linha = conn.execute('SELECT brasao FROM "time" WHERE id = %s', [id_time]).fetchone()
    if linha is None:
        return None
    return linha["brasao"]


# ---------------------------------------------------------------------------
# VIEW e PROCEDURE (criadas em db/objetos.sql)
# ---------------------------------------------------------------------------

def artilharia():
    with conectar() as conn:
        return conn.execute("SELECT * FROM vw_artilharia ORDER BY gols DESC, jogador").fetchall()


def registrar_gol(id_partida, id_jogador, minutagem, tipo):
    with conectar() as conn:
        conn.execute("CALL registrar_gol(%s, %s, %s, %s)", [id_partida, id_jogador, minutagem, tipo])


# ---------------------------------------------------------------------------
# Partida: detalhes com várias tabelas e escalação da arbitragem (N:N)
# ---------------------------------------------------------------------------

def detalhe_partida(id_partida):
    comando = """
        SELECT p.id, p.nome, p.etapa_campeonato, p."data", p.publico, p.renda, p.descricao,
               c.nome AS campeonato, c.edicao, e.nome AS estadio,
               m.id AS id_mandante, m.nome_fantasia AS mandante,
               v.id AS id_visitante, v.nome_fantasia AS visitante
        FROM partida p
        JOIN campeonato c ON c.id = p.id_campeonato
        JOIN estadio e ON e.id = p.id_estadio
        JOIN "time" m ON m.id = p.id_time_mandante
        JOIN "time" v ON v.id = p.id_time_visitante
        WHERE p.id = %s"""
    with conectar() as conn:
        return conn.execute(comando, [id_partida]).fetchone()


def jogadores_da_partida(id_partida):
    """Jogadores do elenco do mandante e do visitante (para registrar gol)."""
    comando = """
        SELECT j.id, j.nome, t.sigla
        FROM jogador j
        JOIN elenco_time e ON e.id_jogador = j.id
        JOIN "time" t ON t.id = e.id_time
        WHERE e.id_time IN (SELECT id_time_mandante FROM partida WHERE id = %s)
           OR e.id_time IN (SELECT id_time_visitante FROM partida WHERE id = %s)
        ORDER BY t.sigla, j.nome"""
    with conectar() as conn:
        return conn.execute(comando, [id_partida, id_partida]).fetchall()


def gols_da_partida(id_partida):
    comando = """
        SELECT g.minutagem, g.tipo_gol, j.nome AS jogador
        FROM gol g
        JOIN jogador j ON j.id = g.id_jogador
        WHERE g.id_partida = %s
        ORDER BY g.minutagem"""
    with conectar() as conn:
        return conn.execute(comando, [id_partida]).fetchall()


def faltas_da_partida(id_partida):
    comando = """
        SELECT f.minutagem, f.tipo_falta, f.cartao, j.nome AS jogador
        FROM falta f
        JOIN jogador j ON j.id = f.id_jogador
        WHERE f.id_partida = %s
        ORDER BY f.minutagem"""
    with conectar() as conn:
        return conn.execute(comando, [id_partida]).fetchall()


def arbitragem_da_partida(id_partida):
    comando = """
        SELECT o.id, o.nome, o.categoria, ea.funcao
        FROM escalacao_arbitragem ea
        JOIN oficial_arbitragem o ON o.id = ea.id_oficial_arbitragem
        WHERE ea.id_partida = %s
        ORDER BY ea.funcao"""
    with conectar() as conn:
        return conn.execute(comando, [id_partida]).fetchall()


def escalar_oficial(id_partida, id_oficial, funcao):
    comando = """
        INSERT INTO escalacao_arbitragem (id_partida, id_oficial_arbitragem, funcao)
        VALUES (%s, %s, %s)"""
    with conectar() as conn:
        conn.execute(comando, [id_partida, id_oficial, funcao])


def remover_oficial(id_partida, id_oficial):
    comando = """
        DELETE FROM escalacao_arbitragem
        WHERE id_partida = %s AND id_oficial_arbitragem = %s"""
    with conectar() as conn:
        conn.execute(comando, [id_partida, id_oficial])


# ---------------------------------------------------------------------------
# Time: elenco (N:N entre time e jogador)
# ---------------------------------------------------------------------------

def elenco_do_time(id_time):
    comando = """
        SELECT j.id, j.nome, j.posicao, e.data_inicio
        FROM elenco_time e
        JOIN jogador j ON j.id = e.id_jogador
        WHERE e.id_time = %s
        ORDER BY j.posicao, j.nome"""
    with conectar() as conn:
        return conn.execute(comando, [id_time]).fetchall()


def adicionar_ao_elenco(id_time, id_jogador, data_inicio):
    comando = "INSERT INTO elenco_time (id_time, id_jogador, data_inicio) VALUES (%s, %s, %s)"
    with conectar() as conn:
        conn.execute(comando, [id_time, id_jogador, data_inicio])


def remover_do_elenco(id_time, id_jogador):
    comando = "DELETE FROM elenco_time WHERE id_time = %s AND id_jogador = %s"
    with conectar() as conn:
        conn.execute(comando, [id_time, id_jogador])
