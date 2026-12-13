"""
LAB02 Programación: RUTAS INFORMADAS

PLANTILLA PARA EL ESTUDIANTE - completar SOLO las líneas TODO.

Problema: un robot debe ir de S (inicio) a G (salida).
El grafo contiene pares (vecino, coste) y h(n) estima el coste restante.

Buscamos cuatro ideas vistas en clase:
  1. Avara: elegir menor h(n).
  2. A*: elegir menor f(n) = g(n) + h(n).
  3. Hill Climbing: moverse solo a un vecino que mejore h(n).
  4. Simulated Annealing: decidir si aceptar un salto con Delta, T y r.
"""


class RutasInformadas:

    def __init__(self, grafo, heuristicas, inicio, meta):
        self.grafo = grafo
        self.h = heuristicas
        self.inicio = inicio
        self.meta = meta

    def coste_camino(self, camino):
        """Función auxiliar COMPLETA: suma los costes de un camino válido."""
        total = 0
        for actual, siguiente in zip(camino, camino[1:]):
            coste_arista = None
            for vecino, coste in self.grafo[actual]:
                if vecino == siguiente:
                    coste_arista = coste
                    break
            if coste_arista is None:
                raise ValueError("No existe la arista " + actual + " -> " + siguiente)
            total += coste_arista
        return total

    #-- ini EJ1 --#
    def avara(self):
        """
        EJERCICIO 1 — BÚSQUEDA AVARA (GREEDY BEST-FIRST)

        Partimos de S y buscamos G.
        ABIERTO contiene (nodo, camino, coste_acumulado).
        Elegir para expandir el nodo cuyo h(n) sea MENOR.

        Completar la prioridad de ordenación en la línea indicada con TODO.
        Devolver (camino, coste) o ([], None) si no hay solución.
        """
        abiertos = [(self.inicio, [self.inicio], 0)]
        cerrados = set()

        while abiertos:
            # TODO EJ1: Greedy debe ordenar SOLO por h(n), no por g(n).
            # Corrige la expresión situada después de lambda.
            abiertos.sort(key=lambda dato:self.h[dato[0]])

            actual, camino, g = abiertos.pop(0)
            if actual in cerrados:
                continue
            if actual == self.meta:
                return camino, g

            cerrados.add(actual)
            for vecino, coste in self.grafo[actual]:
                if vecino not in cerrados:
                    abiertos.append((vecino, camino + [vecino], g + coste))

        return [], None
    #-- fin EJ1 --#

    #-- ini EJ2 --#
    def astar(self):
        """
        EJERCICIO 2 — BÚSQUEDA A*

        ABIERTO contiene (nodo, camino, g).
        Elegir el menor f(n) = g(n) + h(n).
        Actualizar g al recorrer una arista de coste 'coste'.

        Completar las DOS líneas indicadas con TODO.
        Devolver (camino, coste) o ([], None) si no hay solución.
        """
        abiertos = [(self.inicio, [self.inicio], 0)]
        mejor_g = {self.inicio: 0}

        while abiertos:
            # TODO EJ2A: A* debe ordenar por f(n) = g(n) + h(n).
            # Corrige la expresión de prioridad (ahora usa solo h).
            abiertos.sort(key=lambda dato: self.h[dato[0]] + dato[2])

            actual, camino, g = abiertos.pop(0)
            if g != mejor_g[actual]:
                continue  # Una entrada antigua de ABIERTO.
            if actual == self.meta:
                return camino, g

            for vecino, coste in self.grafo[actual]:
                # TODO EJ2B: sumar a g el coste de recorrer la arista.
                nuevo_g = g + coste

                if vecino not in mejor_g or nuevo_g < mejor_g[vecino]:
                    mejor_g[vecino] = nuevo_g
                    abiertos.append((vecino, camino + [vecino], nuevo_g))

        return [], None
    #-- fin EJ2 --#

    #-- ini EJ3 --#
    def hill_climbing(self):
        """
        EJERCICIO 3 — HILL CLIMBING

        Desde el nodo actual, elegir el vecino con el MENOR h(n).
        Avanzar SOLO si mejora estrictamente: h(vecino) < h(actual).
        Si no hay mejora, el método se detiene (mínimo local/meseta).

        Completar las DOS líneas indicadas con TODO.
        Devolver (recorrido, coste, llego_a_meta).
        """
        actual = self.inicio
        camino = [actual]
        coste_total = 0

        while actual != self.meta:
            vecinos = self.grafo[actual]
            if not vecinos:
                break

            # TODO EJ3A: elegir el vecino con MENOR heurística.
            # Ahora se usa el primer vecino, aunque no sea el mejor.
            siguiente, coste = min(vecinos, key=lambda data: self.h[data[0]])

            # La condición de mejora estricta ya está implementada.
            if self.h[siguiente] >= self.h[actual]:
                break

            actual = siguiente
            camino.append(actual)

            # TODO EJ3B: acumular el coste del movimiento aceptado.
            coste_total += coste

        return camino, coste_total, actual == self.meta

    #-- fin EJ3 --#
    
    #-- ini EJ4 --#
    def aceptar_sa(self, actual, candidato, temperatura, r):
        """
        EJERCICIO 4 — REGLA DE ACEPTACIÓN DE SIMULATED ANNEALING

        Para esta demostración, la energía es E(n) = h(n).
        Delta = E(candidato) - E(actual).
        Si Delta <= 0, aceptar siempre.
        Si Delta > 0, P = exp(-Delta / T) y aceptar si r < P.

        r es un número ya sorteado entre 0 y 1 (para poder probar sin random).
        Esta función SOLO implementa la regla de aceptación, no todo SA.
        Completar las TRES líneas indicadas con TODO.
        """
        if temperatura <= 0:
            raise ValueError("La temperatura debe ser positiva")
        if not 0 <= r < 1:
            raise ValueError("r debe estar en [0, 1)")

        # TODO EJ4A: Delta = energia_candidato - energia_actual.
        delta = self.h[actual] - self.h[candidato]

        if delta <= 0:
            return True

        # TODO EJ4B: P = exp(-Delta/T), usando la constante e de abajo.
        # Elevar e a una potencia evita importar math.
        probabilidad = 0.0

        # TODO EJ4C: aceptar exactamente cuando r < probabilidad.
        return False
    #-- fin EJ4 --#

if __name__ == "__main__":
    # Grafo pequeño y NO dirigido. Cada arista figura en ambos sentidos.
    grafo = {
        "S": [("A", 1), ("B", 2)],
        "A": [("S", 1), ("C", 2), ("G", 15)],
        "B": [("S", 2), ("D", 2)],
        "C": [("A", 2), ("G", 6)],
        "D": [("B", 2), ("G", 2)],
        "G": [("A", 15), ("C", 6), ("D", 2)]
    }
    heuristicas = {"S": 4, "A": 3, "B": 4, "C": 1, "D": 2, "G": 0}
    problema = RutasInformadas(grafo, heuristicas, "S", "G")

    print("Grafo:", grafo)
    print("Heurísticas:", heuristicas)

    camino_greedy, coste_greedy = problema.avara()
    print("\nEJ1 - Avara:", camino_greedy, "coste:", coste_greedy)

    camino_astar, coste_astar = problema.astar()
    print("EJ2 - A*:", camino_astar, "coste:", coste_astar)

    camino_hill, coste_hill, exito = problema.hill_climbing()
    print("EJ3 - Hill Climbing:", camino_hill, "coste:", coste_hill,
          "llegó:", exito)

    # Desde A, ir a S empeora h de 3 a 4: Delta=+1.
    print("EJ4 - SA (A -> S, T=1, r=0.2):",
          problema.aceptar_sa("A", "S", 1, 0.2))
    print("EJ4 - SA (A -> S, T=1, r=0.8):",
          problema.aceptar_sa("A", "S", 1, 0.8))

    # Corrección orientativa. Se puede ejecutar aunque aún haya ejercicios pendientes.
    print("\n--- AUTOCOMPROBACION ---")
    print("EJ1:", "OK" if (camino_greedy, coste_greedy) == (["S", "A", "G"], 16) else "REVISAR")
    print("EJ2:", "OK" if (camino_astar, coste_astar) == (["S", "B", "D", "G"], 6) else "REVISAR")
    print("EJ3:", "OK" if (camino_hill, coste_hill, exito) == (["S", "A", "G"], 16, True) else "REVISAR")
    caso1 = problema.aceptar_sa("A", "S", 1, 0.2)
    caso2 = problema.aceptar_sa("A", "S", 1, 0.8)
    caso3 = problema.aceptar_sa("A", "G", 1, 0.99)
    print("EJ4:", "OK" if (caso1, caso2, caso3) == (True, False, True) else "REVISAR")
