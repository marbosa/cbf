-- =====================================================================
-- Roteiro da apresentação (rodar no DataGrip, um bloco por vez)
-- Antes: schema.sql -> seeds.sql -> objetos.sql
-- No fim, o bloco 5 desfaz as alterações para poder ensaiar de novo.
-- =====================================================================


-- 1) VIEW: artilheiros
SELECT * FROM vw_artilharia
ORDER BY gols DESC;


-- 2) PROCEDURE: gol válido
--    Partida 4 = São Paulo x Palmeiras | Jogador 19 = Calleri (São Paulo)
SELECT * FROM gol WHERE id_partida = 4;          -- antes: 1 gol
CALL registrar_gol(4, 19, '01:20:00', 'Normal');
SELECT * FROM gol WHERE id_partida = 4;          -- depois: 2 gols


-- 3) PROCEDURE: gol inválido (tem que dar ERRO)
--    Jogador 27 = Pedro (Flamengo), que não está nessa partida
CALL registrar_gol(4, 27, '01:25:00', 'Normal');


-- 4) TRIGGER: cartão vermelho suspende o jogador
--    Jogador 24 = Rony (Santos) | Partida 2 = Santos x São Paulo
SELECT id, nome, status FROM jogador WHERE id = 24;     -- antes: Ativo

INSERT INTO falta (id_partida, id_jogador, minutagem, tipo_falta, cartao, penalidade_coletiva)
VALUES (2, 24, '01:30:00', 'Entrada violenta', 'Vermelho', FALSE);

SELECT id, nome, status FROM jogador WHERE id = 24;     -- depois: Suspenso


-- 5) DESFAZER a demonstração (para ensaiar de novo)
DELETE FROM gol WHERE id_partida = 4 AND id_jogador = 19 AND minutagem = '01:20:00';
DELETE FROM falta WHERE id_partida = 2 AND id_jogador = 24 AND minutagem = '01:30:00';
UPDATE jogador SET status = 'Ativo' WHERE id = 24;
