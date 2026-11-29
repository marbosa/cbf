# Banco de dados do futebol brasileiro (CBF)

Projeto da disciplina CIC0097 - Bancos de Dados (UnB, 2026/2).

Grupo: Matheus, Gustavo, Wallas e Kaio.

## Estrutura do repositório

| Pasta / arquivo | Conteúdo |
|---|---|
| `docs/` | MER, modelo relacional e diagramas (PDF) |
| `db/schema.sql` | Criação das 17 tabelas |
| `db/triggers_procedures_views.sql` | Trigger `trigger_validar_jogador_gol`: só aceita gol de jogador de um dos dois times da partida |
| `db/seeds.sql` | Dados reais de 2026 em todas as tabelas (base oficial) |
| `db/objetos.sql` | View `vw_artilharia`, procedure `registrar_gol` e trigger `tg_cartao_vermelho` |
| `db/demonstracao.sql` | Roteiro da apresentação: executa e prova a view, a procedure e os triggers |
| `db/insercao_dados.sql` | Primeira inserção (campeonatos e estádios). Já está coberta pelo `seeds.sql`, então não entra na ordem abaixo |
| `app/` | Interface web do CRUD (Flask). Veja `app/README.md` |

## Como montar o banco

Com o PostgreSQL rodando, execute os arquivos nesta ordem:

```bash
createdb futebol_cbf
psql -d futebol_cbf -f db/schema.sql
psql -d futebol_cbf -f db/triggers_procedures_views.sql
psql -d futebol_cbf -f db/seeds.sql
psql -d futebol_cbf -f db/objetos.sql
```

Para mostrar a view, a procedure e os triggers funcionando:

```bash
psql -d futebol_cbf -f db/demonstracao.sql
```

O roteiro desfaz as próprias alterações no final. Não rode o `seeds.sql` de novo depois de criar o `objetos.sql`: o trigger de cartão vermelho suspenderia os jogadores expulsos.

## Como rodar a interface

Veja o passo a passo em [`app/README.md`](app/README.md).
