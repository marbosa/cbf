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

-- view
