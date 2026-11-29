# Interface do CRUD (Flask + PostgreSQL)

Interface web para o usuário leigo cadastrar, pesquisar, alterar e excluir os dados do banco do futebol brasileiro.

## Como rodar

Pré-requisitos: PostgreSQL rodando e Python 3.10 ou mais novo.

```bash
# 1. criar o banco (uma vez só), nesta ordem
createdb futebol_cbf
psql -d futebol_cbf -f ../db/schema.sql      # tabelas
psql -d futebol_cbf -f ../db/triggers_procedures_views.sql   # trigger de validação do gol
psql -d futebol_cbf -f ../db/seeds.sql       # dados
psql -d futebol_cbf -f ../db/objetos.sql     # view, procedure e trigger

# 2. instalar as dependências (de dentro da pasta app/)
python3 -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. rodar
python app.py
```

Depois, abra http://127.0.0.1:5000 no navegador.

A conexão fica na variável `CONEXAO`, no início de `db.py`. Se o seu usuário ou a sua senha do PostgreSQL forem diferentes, troque ali, por exemplo:
`CONEXAO = "dbname=futebol_cbf user=postgres password=sua_senha host=localhost"`.

## Arquivos

| Arquivo | Papel |
|---|---|
| `app.py` | **Interface**: rotas e telas. Lê o formulário e chama `db.py`. Não tem SQL. |
| `db.py` | **Camada de persistência**: o único arquivo que abre conexão e executa SQL. Cada tabela tem os seus comandos (SELECT, INSERT, UPDATE, DELETE) escritos por extenso. |
| `tabelas.py` | O que aparece na tela: colunas das listas e campos dos formulários (na mesma ordem dos `%s` do SQL). |
| `templates/` | Páginas HTML (Jinja2). |
| `static/estilo.css` | Aparência. |

## Diagrama: como a interface acessa a camada de persistência

Exemplo com a tabela `time`:

```mermaid
flowchart LR
    U[Usuário no navegador] -->|preenche o formulário<br>e envia o brasão| A["app.py<br>rota /time/novo"]
    A -->|"ler_formulario('time')"<br>lista de valores| A
    A -->|"db.inserir('time', valores)"| D["db.py<br>camada de persistência"]
    D -->|"INSERT INTO time (...) VALUES (%s, ...)"| P[(PostgreSQL<br>futebol_cbf)]
    P -->|"ok: id gerado pelo IDENTITY<br>ou erro de integridade"| D
    D -->|ok ou exceção| A
    A -->|mensagem de sucesso ou<br>erro traduzido| U
```

As outras operações seguem o mesmo caminho:

| Operação | Função em `db.py` | SQL |
|---|---|---|
| Inserir | `inserir()` | `INSERT INTO ... VALUES (%s, ...)` |
| Pesquisar | `listar()` / `buscar()` | `SELECT ... JOIN ... WHERE nome ILIKE %s` |
| Atualizar | `alterar()` | `UPDATE ... SET ... WHERE id = %s` |
| Excluir | `excluir()` | `DELETE ... WHERE id = %s` |

## Requisitos do projeto atendidos pela interface

- **CRUD completo** nas 11 entidades: federação, time, jogador, comissão técnica, dirigente, oficial de arbitragem, campeonato, estádio, partida, gol e falta.
- **Operação com várias tabelas relacionadas:**
  - a tela de detalhes da partida junta `partida`, `campeonato`, `estadio`, `time` (mandante e visitante), `gol`, `falta` e `jogador`, e permite escalar a arbitragem (`escalacao_arbitragem`, N:N com `oficial_arbitragem`);
  - a tela de elenco do time grava em `elenco_time` (N:N entre `time` e `jogador`).
- **Integridade referencial:** as chaves estrangeiras aparecem como listas de escolha, carregadas do banco. Se alguém tenta excluir um registro que ainda é usado (por exemplo, uma federação com times), o PostgreSQL recusa e a tela mostra o motivo.
- **Dado binário:** o brasão do time é enviado como arquivo e gravado na coluna `brasao` (`BYTEA`). Depois ele é lido do banco e mostrado na lista, no elenco e na partida.
- **View, procedure e trigger** (código em `../db/objetos.sql`):
  - a página **Artilharia** lê a view `vw_artilharia`;
  - o botão **Registrar gol**, na tela da partida, chama `CALL registrar_gol(...)`. Se o jogador não for de um dos dois times, a procedure recusa e a mensagem aparece na tela;
  - ao cadastrar uma falta com cartão **Vermelho**, o trigger `tg_cartao_vermelho` muda o status do jogador para "Suspenso".
- **Chave automática:** os ids são gerados pelo banco (`GENERATED ALWAYS AS IDENTITY`), e a interface nunca os envia.

## Uso de IA

Feito com o Claude Code (Anthropic) e revisado e testado pelo integrante responsável:
- a interface (`app.py`, `db.py`, `tabelas.py`, os templates e o CSS), a partir do `schema.sql` do grupo;
- a pesquisa e a montagem dos dados reais de `db/seeds.sql` (súmulas e boletins da CBF, Transfermarkt, Wikipédia);
- a view, a procedure e o trigger de `db/objetos.sql` e o roteiro `db/demonstracao.sql`.
