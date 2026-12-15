"""PR2 · Enfoque de algoritmo genético (AG).

PRÁCTICA 2  Algoritmos de Búsqueda. Grado ISIA. Curso 26/27

AUTORES:
Alex Hoffmann
Javier de Benita
Miguel Perez

EXPLICACIONES:
Representación: un individuo es una LISTA de 7 genes (lunes..domingo); cada
gen es una tupla con dos empleados distintos tomada del dominio legal de ese
día (dominio_dia del modelo común). Así, por construcción, todo cromosoma
cumple "exactamente 2 empleados por día" y respeta las indisponibilidades del
escenario B; las reglas semanales (máximo de días y rachas) NO se garantizan y
se penalizan en el fitness.

Partes implementadas (bloques EJ1-EJ5 de la plantilla):
  * EJ1 Población inicial: 7 elecciones uniformes con self.rng.choice() por
    individuo. Toda la aleatoriedad usa self.rng (random.Random(semilla)), por
    lo que cada semilla reproduce exactamente la misma ejecución.
  * EJ2 Fitness: delega en evaluar_semana() del modelo común:
    fitness = -(1000 * violaciones_duras + penalización_blanda).
    No se reimplementa ninguna regla, para que CSP y AG se midan igual.
  * EJ3 Selección por torneo de tamaño 3 (dos torneos independientes).
  * EJ4 Cruce de un punto con corte en [1, 6]: intercambia bloques de días
    consecutivos, lo que preserva rachas parciales de los padres.
  * EJ5 Mutación: se elige un día y se cambia UNO de sus dos empleados
    (lo que pide el enunciado), siempre a una pareja legal distinta del
    dominio del día. Si no existe tal cambio, se usa cualquier otra pareja
    legal del día.
El ciclo generacional, el elitismo (mejor histórico) y las mediciones los
proporciona la plantilla (ejecutar(), no modificado).

Parámetros (valores de la plantilla y del protocolo): población 50,
200 generaciones, prob_cruce 0.8, prob_mutacion 0.15, semillas 0..9.

Reproducir:  python PR2_ag.py
             python PR2_experimentos.py --semillas 10 --generaciones 200
"""
import random
import time
from PR2_modelo import DIAS, dominio_dia, evaluar_semana, imprimir_semana, ESCENARIOS

# Tamaño del torneo usado en la selección de padres (EJ3).
TAM_TORNEO = 3


class GeneticAlgorithm:
    def __init__(self, escenario, poblacion_size=50, generaciones=200,
                 prob_cruce=0.8, prob_mutacion=0.15, semilla=0):
        self.escenario = escenario
        self.poblacion_size = poblacion_size
        self.generaciones = generaciones
        self.prob_cruce = prob_cruce
        self.prob_mutacion = prob_mutacion
        self.rng = random.Random(semilla)
        self.evaluaciones = 0
        if poblacion_size < 4 or generaciones < 1:
            raise ValueError("Población >=4, generaciones >=1")
        self.dominios = [dominio_dia(escenario, d) for d in range(len(DIAS))]
        if any(not d for d in self.dominios):
            raise ValueError("Algún día no tiene parejas disponibles")

    #-- ini EJ1 --#
    def inicializar_poblacion(self):
        """EJERCICIO AG 1 — Población de cromosomas completos.

        Crear 'poblacion_size' individuos distintos o repetidos.
        Cada individuo es una LISTA de 7 parejas; elegir cada pareja
        aleatoriamente de self.dominios[dia] con self.rng.choice().
        """
        # Cada gen se toma del dominio legal de su día: el cromosoma nace
        # bien formado (2 empleados distintos y disponibles cada día).
        return [[self.rng.choice(self.dominios[dia]) for dia in range(len(DIAS))]
                for _ in range(self.poblacion_size)]
    #-- fin EJ1 --#

    #-- ini EJ2 --#
    def fitness(self, individuo):
        """EJERCICIO AG 2 — Evaluación con reglas compartidas.

        La función de evaluación común DEVUELVE duras, blandas y fitness.
        Cuanto mayor el fitness, mejor. Prioridad absoluta de restricciones
        duras; penalización blanda solo desempata en número de violaciones.
        """
        # El validador común calcula -(1000 * duras + blandas). Como la
        # penalización blanda máxima es < 1000, una violación dura nunca se
        # compensa con mejores preferencias.
        return evaluar_semana(self.escenario, individuo).fitness
    #-- fin EJ2 --#

    #-- ini EJ3 --#
    def seleccionar_padres(self, poblacion, fitnesses):
        """EJERCICIO AG 3 — Selección por torneo.

        Para cada padre, sortear 3 índices mediante self.rng.randrange().
        Elegir el candidato con MAYOR fitness. Puede repetirse un padre.
        No modificar los padres originales; el cruce copiará las listas.
        """
        def torneo():
            # Muestreo CON reemplazo: un mismo índice puede salir dos veces.
            candidatos = [self.rng.randrange(len(poblacion)) for _ in range(TAM_TORNEO)]
            # max() devuelve el primero en caso de empate: determinista.
            ganador = max(candidatos, key=lambda i: fitnesses[i])
            return poblacion[ganador]

        # Dos torneos independientes; se devuelven referencias (sin copiar).
        return torneo(), torneo()
    #-- fin EJ3 --#

    #-- ini EJ4 --#
    def cruce(self, padre1, padre2):
        """EJERCICIO AG 4 — Cruce de un punto.

        Elegir corte en [1,6]. Hijo1 = prefijo padre1 + sufijo padre2;
        hijo2 a la inversa. Devolver copias SIN modificar a los padres.
        """
        corte = self.rng.randint(1, len(DIAS) - 1)  # incluye 1 y 6
        # El slicing crea listas nuevas; las tuplas son inmutables, por lo que
        # compartirlas entre individuos es seguro.
        hijo1 = padre1[:corte] + padre2[corte:]
        hijo2 = padre2[:corte] + padre1[corte:]
        return hijo1, hijo2
    #-- fin EJ4 --#

    #-- ini EJ5 --#
    def mutacion(self, individuo):
        """EJERCICIO AG 5 — Mutación de un día.

        Elegir día aleatorio y reemplazar su pareja por OTRA pareja legal
        del dominio de ese día, si existe. Trabajar siempre sobre copia.
        Las restricciones semanales pueden empeorar: las mide el fitness.
        """
        mutado = individuo[:]  # copia: el original no se toca
        dia = self.rng.randrange(len(DIAS))
        actual = mutado[dia]
        # Candidatas que conservan exactamente UNO de los dos empleados
        # actuales (cambio de un solo empleado, como pide el enunciado).
        un_cambio = [p for p in self.dominios[dia]
                     if p != actual and len(set(p) & set(actual)) == 1]
        # Si no hubiera ninguna (dominios muy recortados), cualquier otra
        # pareja legal del día. Si el dominio tiene un único valor, no se muta.
        candidatas = un_cambio or [p for p in self.dominios[dia] if p != actual]
        if candidatas:
            mutado[dia] = self.rng.choice(candidatas)
        return mutado
    #-- fin EJ5 --#

    def _puntuar(self, individuo):
        self.evaluaciones += 1
        return self.fitness(individuo)

    def ejecutar(self):
        """NO MODIFICAR: ciclo con elitismo y registro del mejor HISTÓRICO."""
        inicio = time.perf_counter()
        self.evaluaciones = 0
        poblacion = self.inicializar_poblacion()
        valores = [self._puntuar(ind) for ind in poblacion]
        mejor = None
        mejor_fitness = float("-inf")
        primera_factible = None
        historial = []

        def registrar():
            nonlocal mejor, mejor_fitness, primera_factible
            i = max(range(len(poblacion)), key=lambda k: valores[k])
            if valores[i] > mejor_fitness:
                mejor = poblacion[i][:]
                mejor_fitness = valores[i]
            if primera_factible is None:
                if any(evaluar_semana(self.escenario, ind).factible for ind in poblacion):
                    primera_factible = time.perf_counter() - inicio
            historial.append(mejor_fitness)

        registrar()  # también cuenta la población inicial (generación cero)
        for _ in range(self.generaciones):
            elite = mejor[:]  # conservar el mejor individuo histórico
            nueva = [elite]
            while len(nueva) < self.poblacion_size:
                p1, p2 = self.seleccionar_padres(poblacion, valores)
                if self.rng.random() < self.prob_cruce:
                    h1, h2 = self.cruce(p1, p2)
                else:
                    h1, h2 = p1[:], p2[:]
                if self.rng.random() < self.prob_mutacion:
                    h1 = self.mutacion(h1)
                if self.rng.random() < self.prob_mutacion:
                    h2 = self.mutacion(h2)
                nueva.extend((h1, h2))
            poblacion = nueva[:self.poblacion_size]
            valores = [self._puntuar(ind) for ind in poblacion]
            registrar()
        info = evaluar_semana(self.escenario, mejor)
        return {"semana": mejor, "evaluacion": info,
                "tiempo_s": time.perf_counter() - inicio,
                "tiempo_primera_factible_s": primera_factible,
                "evaluaciones": self.evaluaciones,
                "historial": historial, "semilla": None, "fitness": mejor_fitness}


if __name__ == "__main__":
    for clave in ("A", "B", "C"):
        r = GeneticAlgorithm(ESCENARIOS[clave], generaciones=50, semilla=7).ejecutar()
        print(clave, imprimir_semana(r["semana"]))
        print("Factible:", r["evaluacion"].factible, "Fitness:", r["fitness"])
