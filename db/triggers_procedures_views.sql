-- trigger para validar insercao de gol

create function validar_jogador_gol() returns trigger 

language plpgsql

as $$
declare 
	pertence boolean;
begin

	select exists(

		select * from elenco_time et, partida p
		where et.id_time in (p.id_time_mandante, p.id_time_visitante) and 
		et.id_jogador = New.id_jogador and p.id = NEW.id_partida

	)into pertence;

	if not pertence then
		raise exception 'o jogador não pertence a nenhum dos dois times da partida!';
	end if;

	return new;

end;

$$;

CREATE TRIGGER trigger_validar_jogador_gol
BEFORE INSERT OR UPDATE ON gol
FOR EACH ROW
EXECUTE FUNCTION validar_jogador_gol();

-- procedures

create procedure cria_jogador_e_associa_a_time(p_nome varchar, p_posicao varchar, 
p_nacionalidade varchar, p_data_nascimento date, p_id_time int, dt_inicio_elenco_time date)
language plpgsql
as $$

declare 
	id_gerado_jogador int;

begin
	insert into jogador (nome, posicao, nacionalidade, data_nascimento)
	values (p_nome, p_posicao, p_nacionalidade, p_data_nascimento)
	returning id into id_gerado_jogador;
	
	insert into elenco_time (id_time, id_jogador, data_inicio)
	values (p_id_time, id_gerado_jogador, dt_inicio_elenco_time);
end;
$$;

-- view
CREATE VIEW vw_placar_partidas AS
select p.id id_partida, t1.nome_fantasia mandante, 
(
select count(*) from
gol g, elenco_time et
where g.id_jogador = et.id_jogador and et.id_time = p.id_time_mandante and p.id = g.id_partida) gols_mandante,
t2.nome_fantasia visitante,
(select count(*) from 
gol g, elenco_time et
where g.id_jogador = et.id_jogador and et.id_time = p.id_time_visitante and g.id_partida = p.id) gols_visitante

from partida p
join time t1 on t1.id = p.id_time_mandante
join time t2 on t2.id = p.id_time_visitante;


CREATE VIEW vw_idade_estadios AS
SELECT 
    id id_estadio,
    nome,
    data_inauguracao,
    EXTRACT(YEAR FROM AGE(CURRENT_DATE, data_inauguracao)) idade
FROM estadio;
