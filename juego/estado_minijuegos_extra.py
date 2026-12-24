"""Estado persistente de los récords y las partidas diarias de minijuegos."""

from .subsistemas import Estado


class EstadoMinijuegosExtra(Estado):
    """Récords, victorias y límite diario del salón de minijuegos."""

    CAMPOS = (
        ("records", "mj_records", {}),
        ("victorias", "mj_victorias", {}),
        ("partidas_hoy", "mj_partidas_hoy", {}),
        ("ultimo_dia", "mj_ultimo_dia", -1),
    )

    def reiniciar_dia(self, dia):
        dia = int(dia)
        if dia != self.ultimo_dia:
            self.partidas_hoy.clear()
            self.ultimo_dia = dia
