"""
LAB04 - BÚSQUEDA CON RESTRICCIONES (CSP / PSR)
ALGORITMOS DE BÚSQUEDA - 3.º ISIA - Curso 2026-2027

PLANTILLA: completa SOLO las líneas marcadas con TODO.

PROBLEMA: planificar 6 exámenes en 3 franjas horarias.
    Variables: exámenes (IA, Redes, Bases, Álgebra, Ética, Física).
    Dominios: franjas permitidas para cada examen.
    Restricciones: exámenes con estudiantes compartidos NO coinciden.

El modelo es de la misma familia que el EJEMPLO DE ESTUDIO de horarios,
pero utiliza una instancia diferente y valida también disponibilidades.

EJ1 — Consistencia de asignaciones (1,00 punto).
EJ2 — Selección MVR (1,00 punto).
EJ3 — Forward Checking (1,50 puntos).
EJ4 — Backtracking (1,50 puntos).

Requisitos: Python estándar, sin librerías externas (OneCompiler).
Marcadores JorGPT: #-- ini EJx --# ... #-- fin EJx --#
Las autocomprobaciones son orientativas. Se evalúa el código, no únicamente
el mensaje OK. No modificar los datos del problema ni las pruebas.
"""


class HorariosCSP:
    def __init__(self):
        self.examenes = ("IA", "Redes", "Bases", "Algebra", "Etica", "Fisica")
        self.franjas = ("L09", "L11", "M09")

        # Conflictos SIMÉTRICOS: dos exámenes comparten alumnado.
        self.conflictos = {
            "IA": ("Redes", "Bases", "Algebra"),
            "Redes": ("IA", "Bases", "Etica"),
            "Bases": ("IA", "Redes", "Fisica"),
            "Algebra": ("IA", "Fisica"),
            "Etica": ("Redes",),
            "Fisica": ("Bases", "Algebra"),
        }
        # Disponibilidades distintas según el examen.
        self.dominios = {
            "IA": ["L09", "L11", "M09"],
            "Redes": ["L09", "L11"],
            "Bases": ["L09", "L11", "M09"],
            "Algebra": ["L11", "M09"],
            "Etica": ["L09"],
            "Fisica": ["L09", "M09"],
        }

    def copiar_dominios(self, dominios):
        """Auxiliar proporcionada: copia independiente de cada lista."""
        return {ex: valores[:] for ex, valores in dominios.items()}

    def legales(self, examen, asignacion, dominios):
        """Filtra el dominio actual con el EJ1: NO confundir dominios con asignación."""
        return [f for f in dominios[examen] if self.consistente(examen, f, asignacion)]

    #-- ini EJ1 --#
    def consistente(self, examen, franja, asignacion):
        """
        EJ1 — CONSISTENCIA (1,00 punto)

        Comprueba si asignar examen=franja es admisible:
        * La franja debe pertenecer al dominio ORIGINAL de ese examen.
        * Ningún examen CONFLICTIVO ya asignado puede tener esa franja.
        * Los exámenes no asignados no son un conflicto todavía.

        TODO EJ1A: corrige la primera condición (disponibilidad).
        TODO EJ1B: corrige la comparación entre horarios (conflicto).
        TODO EJ1C: corrige qué devuelve la función ante un conflicto.
        """
        if franja not in self.dominios[examen]:
            return False
        for otro in self.conflictos[examen]:
            if otro in asignacion and asignacion[otro] == franja:
                return False
        return True
    #-- fin EJ1 --#

    #-- ini EJ2 --#
    def seleccionar_mvr(self, asignacion, dominios):
        """
        EJ2 — MÍNIMOS VALORES RESTANTES (1,00 punto)

        Elegir el examen pendiente con menos franjas LEGALES en su dominio
        actual, no el que tenga menos vecinos ni el primer examen de la lista.
        En empate se elige el nombre alfabéticamente menor.
        IMPORTANTE: el tamaño legal debe recalcularse según 'asignacion'.

        TODO EJ2A: incluir exclusivamente exámenes NO asignados.
        TODO EJ2B: elegir mediante mínimo de franjas legales (y desempate).
        """
         
        pendientes = []
        for asinaturas in self.examenes:
            if asinaturas not in asignacion:
                pendientes.append(asinaturas)
            
        mejor = None

        for ex in pendientes:
            actual = (len(self.legales(ex, asignacion, dominios)), ex)
            if mejor is None:
                mejor = actual
            else:
                mejor = min(mejor, actual)

        return mejor[1]
    #-- fin EJ2 --#

    #-- ini EJ3 --#
    def forward_checking(self, examen, franja, asignacion, dominios):
        """
        EJ3 — COMPROBACIÓN HACIA DELANTE (1,50 puntos)

        'asignacion' YA contiene examen=franja.
        Tras asignar esa franja, se elimina de los dominios de los exámenes
        CONFLICTIVOS aún no asignados. Si algún dominio queda vacío, devolver
        None para indicar fallo de esta rama. NO modificar las listas que
        llegaron de la llamada recursiva anterior.

        TODO EJ3A: hacer una COPIA independiente de cada lista.
        TODO EJ3B: eliminar la franja recién asignada del vecino pendiente.
        TODO EJ3C: detectar un dominio pendiente vacío.
        """
        nuevos = self.copiar_dominios(dominios)
        nuevos[examen] = [franja]
        for otro in self.conflictos[examen]:
            if otro not in asignacion:
                lista_nueva = []
                for f in nuevos[otro]:  
                    if f != franja:       
                        lista_nueva.append(f)  
                nuevos[otro] = lista_nueva 
                if not nuevos[otro]:
                    return None
        return nuevos
    #-- fin EJ3 --#

    #-- ini EJ4 --#
    def backtracking(self, asignacion=None, dominios=None):
        """
        EJ4 — BÚSQUEDA CON VUELTA ATRÁS (1,50 puntos)

        Construir una asignación completa. Si la rama no se puede completar,
        probar el siguiente valor; si ninguno funciona, devolver None.
        Usar los métodos EJ1-EJ3 (las autocomprobaciones los aislan cuando
        hace falta para evitar penalizaciones en cascada).

        TODO EJ4A: condición de éxito: todos los exámenes asignados.
        TODO EJ4B: llamada RECURSIVA con el estado y dominios nuevos.
        TODO EJ4C: devolver una solución únicamente si se encontró.
        """
        if asignacion is None:
            asignacion = {}
        if dominios is None:
            dominios = self.copiar_dominios(self.dominios)

        # TODO EJ4A
        if len(asignacion) == len(self.examenes):
            return asignacion.copy()

        examen = self.seleccionar_mvr(asignacion, dominios)
        for franja in self.legales(examen, asignacion, dominios):
            siguiente = asignacion.copy()
            siguiente[examen] = franja
            nuevos = self.forward_checking(examen, franja, siguiente, dominios)
            if nuevos is None:
                continue
            resultado = self.backtracking(siguiente,nuevos)
            if resultado is not None:
                return resultado
        return None
    #-- fin EJ4 --#

    def validar(self, solucion):
        """Validador de la asignación completa; no depende de los métodos TODO."""
        return (isinstance(solucion, dict)
                and set(solucion) == set(self.examenes)
                and all(solucion[e] in self.dominios[e] for e in self.examenes)
                and all(solucion[e] != solucion[otro]
                        for e in self.examenes for otro in self.conflictos[e]))


def indicar(nombre, correcto):
    print(f"{nombre}: {'OK' if correcto else 'REVISAR'}")


def autocomprobacion():
    print("LAB04 — HORARIOS DE EXÁMENES — AUTOCOMPROBACIÓN ORIENTATIVA")
    c = HorariosCSP()

    # EJ1: prohibiciones por disponibilidad, conflicto y no-conflicto.
    ej1 = (not c.consistente("Etica", "L11", {})
           and not c.consistente("IA", "L09", {"Redes": "L09"})
           and c.consistente("Fisica", "L09", {"Etica": "L09"})
           and c.consistente("IA", "M09", {"Redes": "L09"}))
    indicar("EJ1", ej1)

    # EJ2: prueba aislada (solo usa un evaluador simulado de legalidad).
    c2 = HorariosCSP()
    c2.consistente = lambda ex, f, a: (f == "M09" if ex == "IA" and "Redes" in a else True)
    ds2 = c2.copiar_dominios(c2.dominios)
    # Ética tiene un valor; tras asignarla, Redes y Física tienen dos,
    # pero al fijar Redes hay que reevaluar el dominio LEGAL de IA.
    ej2 = (c2.seleccionar_mvr({}, ds2) == "Etica"
           and c2.seleccionar_mvr({"Etica":"L09", "Redes":"L11"}, ds2) == "IA")
    indicar("EJ2", ej2)

    # EJ3: copia independiente y detección anticipada de un dominio vacío.
    c3 = HorariosCSP()
    d3 = c3.copiar_dominios(c3.dominios)
    despues = c3.forward_checking("Etica", "L09", {"Etica": "L09"}, d3)
    ej3a = (isinstance(despues, dict)
            and despues.get("Redes") == ["L11"]
            and despues.get("IA") == d3["IA"]
            and d3 == c3.dominios)
    d4 = c3.copiar_dominios(c3.dominios)
    d4["Redes"] = ["L09"]
    ej3b = c3.forward_checking("Etica", "L09", {"Etica": "L09"}, d4) is None
    indicar("EJ3", ej3a and ej3b)

    # EJ4: verificación aislada de la recursión en dos exámenes pequeños.
    # Las sustituciones son simples apoyos de la prueba, NO una solución
    # del laboratorio ni funciones para su uso en la entrega.
    c4 = HorariosCSP()
    c4.examenes = ("A", "B")
    c4.dominios = {"A": ["L09", "L11"], "B": ["L09", "L11"]}
    c4.conflictos = {"A": ("B",), "B": ("A",)}
    c4.seleccionar_mvr = lambda a, d: next(e for e in c4.examenes if e not in a)
    c4.consistente = lambda e, f, a: all(a.get(x) != f for x in c4.conflictos[e])
    c4.forward_checking = lambda e, f, a, d: c4.copiar_dominios(d)
    sol4 = c4.backtracking()
    ej4 = c4.validar(sol4)
    indicar("EJ4", ej4)

    print("Nota: cada prueba es orientativa; la corrección JorGPT revisará el código.")


if __name__ == "__main__":
    autocomprobacion()
