-- =====================================================================
-- Objetos do banco: VIEW, PROCEDURE e TRIGGER
-- Ordem para criar tudo:  schema.sql -> triggers_procedures_views.sql -> seeds.sql -> objetos.sql
-- =====================================================================


-- ---------------------------------------------------------------------
-- VIEW: vw_artilharia
-- Mostra quantos gols cada jogador marcou e por qual time.
-- O time é o do elenco do jogador que jogou aquela partida (mandante ou
-- visitante), assim um jogador transferido não aparece duas vezes.
-- Gol contra não conta para o jogador.
-- ---------------------------------------------------------------------
DROP VIEW IF EXISTS vw_artilharia;

CREATE VIEW vw_artilharia AS
SELECT j.nome AS jogador,
       t.nome_fantasia AS time,
       COUNT(g.id) AS gols
FROM gol g
JOIN partida p ON p.id = g.id_partida
JOIN jogador j ON j.id = g.id_jogador
JOIN elenco_time e ON e.id_jogador = j.id
                  AND e.id_time IN (p.id_time_mandante, p.id_time_visitante)
JOIN "time" t ON t.id = e.id_time
WHERE g.tipo_gol IS NULL OR g.tipo_gol <> 'Contra'
GROUP BY j.id, j.nome, t.nome_fantasia;


-- ---------------------------------------------------------------------
-- PROCEDURE: registrar_gol
-- Cadastra um gol, mas antes confere se o jogador é do elenco
-- do mandante ou do visitante da partida. Se não for, dá erro.
-- Uso:  CALL registrar_gol(id_partida, id_jogador, 'minutagem', 'tipo');
-- ---------------------------------------------------------------------
DROP PROCEDURE IF EXISTS registrar_gol;

CREATE PROCEDURE registrar_gol(p_partida INT, p_jogador INT, p_minutagem TIME, p_tipo VARCHAR)
LANGUAGE plpgsql
AS $$
DECLARE
    v_mandante INT;
    v_visitante INT;
BEGIN
    -- descobre os dois times da partida
    SELECT id_time_mandante, id_time_visitante
    INTO v_mandante, v_visitante
    FROM partida
    WHERE id = p_partida;

    -- se não achou a partida, as variáveis ficam NULL
    IF v_mandante IS NULL THEN
        RAISE EXCEPTION 'A partida informada não existe.';
    END IF;

    -- o jogador precisa estar no elenco de um dos dois times
    IF NOT EXISTS (SELECT * FROM elenco_time
                   WHERE id_jogador = p_jogador
                     AND id_time IN (v_mandante, v_visitante)) THEN
        RAISE EXCEPTION 'Esse jogador não joga em nenhum dos dois times da partida.';
    END IF;

    INSERT INTO gol (id_partida, id_jogador, minutagem, tipo_gol)
    VALUES (p_partida, p_jogador, p_minutagem, p_tipo);
END;
$$;


-- ---------------------------------------------------------------------
-- TRIGGER: tg_cartao_vermelho
-- Depois de inserir (ou alterar) uma falta com cartão vermelho, o status
-- do jogador muda sozinho para 'Suspenso'. UPPER aceita 'vermelho' ou 'VERMELHO'.
-- No PostgreSQL o trigger chama uma função que faz o trabalho.
-- ---------------------------------------------------------------------
DROP TRIGGER IF EXISTS tg_cartao_vermelho ON falta;
DROP FUNCTION IF EXISTS fn_suspender_jogador;

CREATE FUNCTION fn_suspender_jogador()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF UPPER(NEW.cartao) = 'VERMELHO' THEN
        UPDATE jogador
        SET status = 'Suspenso'
        WHERE id = NEW.id_jogador;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER tg_cartao_vermelho
AFTER INSERT OR UPDATE ON falta
FOR EACH ROW
EXECUTE FUNCTION fn_suspender_jogador();
