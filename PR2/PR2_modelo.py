"""PR2 · Modelo común de turnos (SUMINISTRADO, NO MODIFICAR).

Todas las soluciones CSP y AG se verifican con las mismas reglas.
Día: 0=lunes ... 6=domingo. Pareja: tupla de dos empleados distintos.
Una semana: lista de siete parejas. Solo biblioteca estándar de Python.
"""
from dataclasses import dataclass
from itertools import combinations

EMPLEADOS = ("A", "B", "C", "D", "E", "F")
DIAS = ("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom")
PESO_FINDE = 3
PESO_EXCESO_DF = 2
PESO_EQUILIBRIO = 1
PESO_DURA = 1000  # superior a la máxima penalización blanda posible (<= 65)


@dataclass(frozen=True)
class Escenario:
    clave: str
    descripcion: str
    max_dias: int = 5
    max_consecutivos: int = 3
    indisponibles: tuple[tuple[int, str], ...] = ()


@dataclass(frozen=True)
class Evaluacion:
    duras: int
    blandas: int
    detalle_duras: dict[str, int]
    detalle_blandas: dict[str, int]
    cargas: dict[str, int]

    @property
    def factible(self):
        return self.duras == 0

    @property
    def fitness(self):
        """Maximizar fitness equivale a minimizar primero duras y después blandas."""
        return -(PESO_DURA * self.duras + self.blandas)


ESCENARIOS = {
    "A": Escenario("A", "Semana estándar: 6 empleados, 7 días"),
    "B": Escenario(
        "B", "Semana con indisponibilidades (factible)",
        indisponibles=((0, "A"), (1, "B"), (2, "C"),
                       (3, "D"), (4, "E"), (5, "F"), (6, "A"), (6, "B")),
    ),
    "C": Escenario("C", "Caso imposible: máximo 2 días por empleado", max_dias=2),
}


def dominio_dia(escenario, dia):
    """Dominio de las 15 parejas sin repetición, filtradas por disponibilidad."""
    prohibidos = {e for d, e in escenario.indisponibles if d == dia}
    posibles = [e for e in EMPLEADOS if e not in prohibidos]
    return list(combinations(posibles, 2))


def capacidad_total(escenario):
    """Cota superior de turnos por regla de máximos semanales."""
    return len(EMPLEADOS) * escenario.max_dias


def certificado_imposibilidad_simple(escenario):
    """Prueba suficiente (no necesaria) de inviabilidad; None si no hay certificado."""
    demanda = 2 * len(DIAS)
    if capacidad_total(escenario) < demanda:
        return f"Capacidad {capacidad_total(escenario)} < demanda {demanda}"
    for d in range(len(DIAS)):
        if not dominio_dia(escenario, d):
            return f"El día {DIAS[d]} carece de una pareja disponible"
    return None


def consistente_parcial(escenario, asignacion):
    """Comprueba restricciones duras sobre días asignados, sin exigir completar la semana.

    Incluye una cota de capacidad que descarta ramas matemáticamente imposibles.
    Nunca rechaza una asignación parcial que pudiera completarse legalmente.
    """
    cargas = {e: 0 for e in EMPLEADOS}
    for dia, pareja in asignacion.items():
        if not isinstance(dia, int) or not 0 <= dia < len(DIAS):
            return False
        if not isinstance(pareja, (tuple, list)) or len(pareja) != 2:
            return False
        if len(set(pareja)) != 2 or any(e not in EMPLEADOS for e in pareja):
            return False
        if tuple(sorted(pareja)) not in dominio_dia(escenario, dia):
            return False
        for e in pareja:
            cargas[e] += 1
            if cargas[e] > escenario.max_dias:
                return False
    for e in EMPLEADOS:
        racha = 0
        for dia in range(len(DIAS)):
            if dia in asignacion and e in asignacion[dia]:
                racha += 1
                if racha > escenario.max_consecutivos:
                    return False
            else:
                racha = 0
    restantes = len(DIAS) - len(asignacion)
    capacidad = sum(max(0, escenario.max_dias - cargas[e]) for e in EMPLEADOS)
    return capacidad >= 2 * restantes


def evaluar_semana(escenario, semana):
    """Validador INDEPENDIENTE y criterio único de comparación CSP/AG.

    Blandas: 3 por turno en fin de semana de A/B/C; 2 por día de D/F
    que exceda 3; 1 por diferencia (carga máxima - carga mínima).
    Las restricciones duras siempre tienen prioridad absoluta.
    """
    cargas = {e: 0 for e in EMPLEADOS}
    duras = {"estructura": 0, "indisponibilidad": 0,
             "max_dias": 0, "consecutivos": 0}
    semana = list(semana)
    if len(semana) != len(DIAS):
        duras["estructura"] += abs(len(semana) - len(DIAS))
    trabajo = {e: [False] * len(DIAS) for e in EMPLEADOS}
    for dia in range(min(len(semana), len(DIAS))):
        pareja = semana[dia]
        if (not isinstance(pareja, (tuple, list)) or len(pareja) != 2
            or len(set(pareja)) != 2 or any(e not in EMPLEADOS for e in pareja)):
            duras["estructura"] += 1
            continue
        for e in pareja:
            cargas[e] += 1
            trabajo[e][dia] = True
            if (dia, e) in escenario.indisponibles:
                duras["indisponibilidad"] += 1
    for e in EMPLEADOS:
        duras["max_dias"] += max(0, cargas[e] - escenario.max_dias)
        racha = 0
        for presente in trabajo[e]:
            racha = racha + 1 if presente else 0
            if racha > escenario.max_consecutivos:
                duras["consecutivos"] += 1
    findes = sum(trabajo[e][dia] for e in "ABC" for dia in (5, 6))
    exceso_df = sum(max(0, cargas[e] - 3) for e in "DF")
    desequilibrio = max(cargas.values()) - min(cargas.values())
    blandas = {"fin_de_semana_ABC": PESO_FINDE * findes,
               "exceso_DF": PESO_EXCESO_DF * exceso_df,
               "desequilibrio": PESO_EQUILIBRIO * desequilibrio}
    return Evaluacion(sum(duras.values()), sum(blandas.values()), duras, blandas, cargas)


def imprimir_semana(semana):
    if semana is None:
        return "Sin solución"
    return "  ".join(f"{d}:{'-'.join(p)}" for d, p in zip(DIAS, semana))
