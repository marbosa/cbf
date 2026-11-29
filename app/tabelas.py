"""O que aparece na tela para cada tabela.

  titulo / singular : textos da tela
  colunas           : colunas mostradas na lista (os nomes vêm do SELECT "listar" de db.py)
  campos            : campos do formulário, NA MESMA ORDEM dos %s do INSERT/UPDATE de db.py

Tipos de campo: texto, numero, decimal, data, data_hora, hora, sim_nao,
arquivo (imagem do brasão) e fk (lista de escolha de outra tabela).
"""

TABELAS = {
    "federacao": {
        "titulo": "Federações",
        "singular": "federação",
        "colunas": [("nome", "Nome"), ("sigla", "Sigla"), ("uf", "UF"),
                    ("abrangencia", "Abrangência"), ("data_fundacao", "Fundação")],
        "campos": [
            {"nome": "nome", "label": "Nome", "tipo": "texto", "obrigatorio": True},
            {"nome": "sigla", "label": "Sigla (3 letras)", "tipo": "texto", "tamanho": 3, "obrigatorio": True},
            {"nome": "uf", "label": "UF", "tipo": "texto", "tamanho": 2, "obrigatorio": True},
            {"nome": "abrangencia", "label": "Abrangência", "tipo": "texto", "obrigatorio": True},
            {"nome": "data_fundacao", "label": "Data de fundação", "tipo": "data", "obrigatorio": True},
        ],
    },
    "time": {
        "titulo": "Times",
        "singular": "time",
        "colunas": [("nome_fantasia", "Nome"), ("sigla", "Sigla"), ("federacao", "Federação"),
                    ("estado", "UF"), ("presidente", "Presidente"), ("cores", "Cores"),
                    ("data_fundacao", "Fundação")],
        "campos": [
            {"nome": "nome_fantasia", "label": "Nome", "tipo": "texto", "obrigatorio": False},
            {"nome": "sigla", "label": "Sigla (3 letras)", "tipo": "texto", "tamanho": 3, "obrigatorio": True},
            {"nome": "id_federacao", "label": "Federação", "tipo": "fk", "ref": "federacao", "obrigatorio": True},
            {"nome": "estado", "label": "Estado (UF)", "tipo": "texto", "tamanho": 2, "obrigatorio": True},
            {"nome": "presidente", "label": "Presidente", "tipo": "texto", "obrigatorio": True},
            {"nome": "cores", "label": "Cores", "tipo": "texto", "obrigatorio": False},
            {"nome": "data_fundacao", "label": "Data de fundação", "tipo": "data", "obrigatorio": True},
            {"nome": "brasao", "label": "Brasão (imagem)", "tipo": "arquivo", "obrigatorio": True},
        ],
    },
    "jogador": {
        "titulo": "Jogadores",
        "singular": "jogador",
        "colunas": [("nome", "Nome"), ("posicao", "Posição"), ("time", "Time"),
                    ("nacionalidade", "Nacionalidade"), ("data_nascimento", "Nascimento"),
                    ("status", "Status"), ("contrato", "Contrato"), ("altura", "Altura (m)")],
        "campos": [
            {"nome": "nome", "label": "Nome", "tipo": "texto", "obrigatorio": True},
            {"nome": "posicao", "label": "Posição", "tipo": "texto", "obrigatorio": True},
            {"nome": "nacionalidade", "label": "Nacionalidade", "tipo": "texto", "obrigatorio": True},
            {"nome": "data_nascimento", "label": "Data de nascimento", "tipo": "data", "obrigatorio": True},
            {"nome": "status", "label": "Status", "tipo": "texto", "obrigatorio": False},
            {"nome": "contrato", "label": "Contrato", "tipo": "texto", "obrigatorio": False},
            {"nome": "peso", "label": "Peso (kg)", "tipo": "decimal", "obrigatorio": False},
            {"nome": "altura", "label": "Altura (m)", "tipo": "decimal", "obrigatorio": False},
        ],
    },
    "membro_comissao": {
        "titulo": "Comissão técnica",
        "singular": "membro da comissão",
        "colunas": [("nome", "Nome"), ("funcao", "Função"), ("time", "Time")],
        "campos": [
            {"nome": "nome", "label": "Nome", "tipo": "texto", "obrigatorio": True},
            {"nome": "funcao", "label": "Função", "tipo": "texto", "obrigatorio": False},
        ],
    },
    "dirigente": {
        "titulo": "Dirigentes",
        "singular": "dirigente",
        "colunas": [("nome", "Nome"), ("cargo", "Cargo"), ("federacao", "Federação"),
                    ("data_nascimento", "Nascimento")],
        "campos": [
            {"nome": "nome", "label": "Nome", "tipo": "texto", "obrigatorio": True},
            {"nome": "cargo", "label": "Cargo", "tipo": "texto", "obrigatorio": True},
            {"nome": "id_federacao", "label": "Federação", "tipo": "fk", "ref": "federacao", "obrigatorio": True},
            {"nome": "data_nascimento", "label": "Data de nascimento", "tipo": "data", "obrigatorio": False},
        ],
    },
    "oficial_arbitragem": {
        "titulo": "Oficiais de arbitragem",
        "singular": "oficial de arbitragem",
        "colunas": [("nome", "Nome"), ("categoria", "Categoria"), ("data_nascimento", "Nascimento")],
        "campos": [
            {"nome": "nome", "label": "Nome", "tipo": "texto", "obrigatorio": True},
            {"nome": "categoria", "label": "Categoria", "tipo": "texto", "obrigatorio": True},
            {"nome": "data_nascimento", "label": "Data de nascimento", "tipo": "data", "obrigatorio": True},
        ],
    },
    "campeonato": {
        "titulo": "Campeonatos",
        "singular": "campeonato",
        "colunas": [("nome", "Nome"), ("edicao", "Edição"), ("apelido", "Apelido"), ("divisao", "Divisão"),
                    ("sistema", "Sistema"), ("quantidade_equipes", "Equipes"), ("promocao", "Promoção"),
                    ("local", "Local")],
        "campos": [
            {"nome": "nome", "label": "Nome", "tipo": "texto", "obrigatorio": True},
            {"nome": "edicao", "label": "Edição", "tipo": "texto", "obrigatorio": True},
            {"nome": "apelido", "label": "Apelido", "tipo": "texto", "obrigatorio": True},
            {"nome": "divisao", "label": "Divisão", "tipo": "texto", "obrigatorio": True},
            {"nome": "sistema", "label": "Sistema de disputa", "tipo": "texto", "obrigatorio": True},
            {"nome": "quantidade_equipes", "label": "Quantidade de equipes", "tipo": "numero", "obrigatorio": True},
            {"nome": "promocao", "label": "Promoção", "tipo": "texto", "obrigatorio": True},
            {"nome": "local", "label": "Local", "tipo": "texto", "obrigatorio": True},
        ],
    },
    "estadio": {
        "titulo": "Estádios",
        "singular": "estádio",
        "colunas": [("nome", "Nome"), ("apelido", "Apelido"), ("capacidade", "Capacidade"),
                    ("tipo_gramado", "Gramado"), ("data_inauguracao", "Inauguração"),
                    ("rua", "Endereço"), ("estado", "UF")],
        "campos": [
            {"nome": "nome", "label": "Nome", "tipo": "texto", "obrigatorio": True},
            {"nome": "apelido", "label": "Apelido", "tipo": "texto", "obrigatorio": False},
            {"nome": "capacidade", "label": "Capacidade", "tipo": "numero", "obrigatorio": False},
            {"nome": "tipo_gramado", "label": "Tipo de gramado", "tipo": "texto", "obrigatorio": False},
            {"nome": "data_inauguracao", "label": "Inauguração", "tipo": "data", "obrigatorio": False},
            {"nome": "rua", "label": "Endereço", "tipo": "texto", "obrigatorio": False},
            {"nome": "estado", "label": "Estado (UF)", "tipo": "texto", "tamanho": 2, "obrigatorio": False},
        ],
    },
    "partida": {
        "titulo": "Partidas",
        "singular": "partida",
        "colunas": [("nome", "Jogo"), ("campeonato", "Campeonato"), ("etapa_campeonato", "Etapa"),
                    ("mandante", "Mandante"), ("visitante", "Visitante"), ("estadio", "Estádio"),
                    ("data", "Data e hora"), ("publico", "Público"), ("renda", "Renda (R$)")],
        "campos": [
            {"nome": "nome", "label": "Nome do jogo (ex.: PAL x FLA)", "tipo": "texto", "obrigatorio": True},
            {"nome": "id_campeonato", "label": "Campeonato", "tipo": "fk", "ref": "campeonato", "obrigatorio": True},
            {"nome": "etapa_campeonato", "label": "Etapa", "tipo": "texto", "obrigatorio": True},
            {"nome": "id_time_mandante", "label": "Mandante", "tipo": "fk", "ref": "time", "obrigatorio": True},
            {"nome": "id_time_visitante", "label": "Visitante", "tipo": "fk", "ref": "time", "obrigatorio": True},
            {"nome": "id_estadio", "label": "Estádio", "tipo": "fk", "ref": "estadio", "obrigatorio": True},
            {"nome": "data", "label": "Data e hora", "tipo": "data_hora", "obrigatorio": True},
            {"nome": "publico", "label": "Público", "tipo": "numero", "obrigatorio": False},
            {"nome": "renda", "label": "Renda (R$)", "tipo": "decimal", "obrigatorio": False},
            {"nome": "descricao", "label": "Descrição", "tipo": "texto", "obrigatorio": False},
        ],
    },
    "gol": {
        "titulo": "Gols",
        "singular": "gol",
        "colunas": [("partida", "Partida"), ("jogador", "Jogador"), ("minutagem", "Minutagem"),
                    ("tipo_gol", "Tipo")],
        "campos": [
            {"nome": "id_partida", "label": "Partida", "tipo": "fk", "ref": "partida", "obrigatorio": True},
            {"nome": "id_jogador", "label": "Jogador", "tipo": "fk", "ref": "jogador", "obrigatorio": True},
            {"nome": "minutagem", "label": "Minutagem", "tipo": "hora", "obrigatorio": True},
            {"nome": "tipo_gol", "label": "Tipo de gol", "tipo": "texto", "obrigatorio": False},
        ],
    },
    "falta": {
        "titulo": "Faltas",
        "singular": "falta",
        "colunas": [("partida", "Partida"), ("jogador", "Jogador"), ("minutagem", "Minutagem"),
                    ("tipo_falta", "Tipo"), ("cartao", "Cartão"), ("penalidade_coletiva", "Pen. coletiva")],
        "campos": [
            {"nome": "id_partida", "label": "Partida", "tipo": "fk", "ref": "partida", "obrigatorio": True},
            {"nome": "id_jogador", "label": "Jogador", "tipo": "fk", "ref": "jogador", "obrigatorio": True},
            {"nome": "minutagem", "label": "Minutagem", "tipo": "hora", "obrigatorio": True},
            {"nome": "tipo_falta", "label": "Tipo de falta", "tipo": "texto", "obrigatorio": True},
            {"nome": "cartao", "label": "Cartão", "tipo": "texto", "obrigatorio": False},
            {"nome": "penalidade_coletiva", "label": "Penalidade coletiva", "tipo": "sim_nao", "obrigatorio": False},
        ],
    },
}

# Ordem do menu lateral
MENU = ["federacao", "time", "jogador", "membro_comissao", "dirigente",
        "oficial_arbitragem", "campeonato", "estadio", "partida", "gol", "falta"]
