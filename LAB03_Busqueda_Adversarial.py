"""
LAB03 PROGRAMACIÓN — BÚSQUEDA ADVERSARIAL (VERSIÓN FINAL)
PLANTILLA: completa SOLO las líneas marcadas con TODO.

EJ1 (1,00): Minimax completo en Nim misère: caso terminal y MAX/MIN.
EJ2 (1,00): heurística de tres en raya: utilizar auxiliar y restar líneas.
EJ3 (1,50): Minimax limitado: terminales, horizonte y propagación.
EJ4 (1,50): poda alfa-beta: actualizar límites y cortar ramas.

Reglas de Nim: retirar 1, 2 o 3 fichas; quien toma la última PIERDE.
Utilidades desde MAX: +1 victoria MAX, -1 victoria MIN.
En tres en raya: X es MAX, O es MIN; utilidad terminal ±100 o 0.
No confundir 0 (empate terminal) con None (partida en curso).

No requiere importar librerías. Apto para OneCompiler.
Cada ejercicio está entre #-- ini EJx --# y #-- fin EJx --#.
El bloque final ejecuta comprobaciones ORIENTATIVAS: no sustituye la revisión.
"""

class BusquedaAdversarial:
    LINEAS = (
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    )

    def utilidad_terminal(self, tablero):
        """Auxiliar COMPLETA: +100 gana X, -100 gana O, 0 empate, None en curso."""
        for linea in self.LINEAS:
            trio = [tablero[i] for i in linea]
            if trio == ["X"] * 3:
                return 100
            if trio == ["O"] * 3:
                return -100
        if " " not in tablero:
            return 0
        return None

    def movimientos(self, tablero):
        """Auxiliar COMPLETA: casillas libres ordenadas de 0 a 8."""
        return [i for i in range(9) if tablero[i] == " "]

    #-- ini EJ1 --#
    def minimax_nim(self, n, maximizando):
        """
        EJERCICIO 1 — MINIMAX COMPLETO EN NIM (1,00 punto)

        Estado: quedan n fichas; juega MAX si maximizando=True.
        Se quitan 1, 2 o 3 fichas; quien retira la última pierde.
        En n=0 YA HA JUGADO el rival del que recibe el turno:
          - Si ahora tocaba MAX, MIN retiró la última y perdió: +1.
          - Si ahora tocaba MIN, MAX retiró la última y perdió: -1.

        TODO EJ1A: utilidad del estado terminal (n == 0).
        TODO EJ1B/C: valor que propaga un nodo MAX y un nodo MIN.
        No debes modificar la generación de sucesores ni la recursión.
        """
        if n == 0:
            # TODO EJ1A
            return 0

        valores = []
        for quitar in range(1, min(3, n) + 1):
            valores.append(self.minimax_nim(n - quitar, not maximizando))

        if maximizando:
            # TODO EJ1B
            return valores[0]
        else:
            # TODO EJ1C
            return valores[0]
    #-- fin EJ1 --#

    def contar_lineas_posibles(self, tablero, jugador):
        """Auxiliar COMPLETA: cuenta líneas sin fichas del adversario."""
        return sum(
            all(tablero[i] in (jugador, " ") for i in linea)
            for linea in self.LINEAS
        )

    #-- ini EJ2 --#
    def h(self, tablero):
        """
        EJERCICIO 2 — HEURÍSTICA DEL TRES EN RAYA (1,00 punto)

        X es MAX y O es MIN. Seguimos la heurística del temario:
            h(n) = líneas_posibles(X) - líneas_posibles(O)

        Una línea es posible para X si NO contiene ninguna O;
        una línea es posible para O si NO contiene ninguna X.
        La función contar_lineas_posibles() ya está completa.

        """
        # TODO EJ2A: líneas posibles para X
        posibles_x = 0

        # TODO EJ2B: líneas posibles para O
        posibles_o = 0

        # TODO EJ2C: valor de la heurística
        return 0
    #-- fin EJ2 --#

    #-- ini EJ3 --#
    def minimax_limitado(self, tablero, profundidad, limite, maximizando):
        """
        EJERCICIO 3 — MINIMAX CON HORIZONTE LIMITADO (1,50 puntos)

        1) Si el juego terminó, devolver su utilidad REAL (+100/-100/0).
        2) Si sigue en curso y profundidad >= limite, devolver h(tablero).
        3) Si no, generar movimientos legales y alternar MAX y MIN.

        Ejemplo: limite=2 significa dos jugadas desde la raíz (prof=0).
        Un estado terminal tiene prioridad sobre el corte por horizonte.
        El código de sucesores está completo; corrige las líneas TODO.
        """
        utilidad = self.utilidad_terminal(tablero)
        # TODO EJ3A: reconocer un estado terminal
        if utilidad:
            return utilidad

        if profundidad >= limite:
            # TODO EJ3B: valor en el horizonte
            return 0

        valores = []
        ficha = "X" if maximizando else "O"
        for casilla in self.movimientos(tablero):
            hijo = tablero[:]
            hijo[casilla] = ficha
            valores.append(self.minimax_limitado(
                hijo, profundidad + 1, limite, not maximizando
            ))

        if maximizando:
            # TODO EJ3C
            return valores[0]
        else:
            # TODO EJ3D
            return valores[0]
    #-- fin EJ3 --#

    #-- ini EJ4 --#
    def alfa_beta(self, arbol, maximizando, alpha, beta, contador=None):
        """
        EJERCICIO 4 — PODA ALFA-BETA (1,50 puntos)

        arbol: hojas numéricas o listas anidadas; se recorre en orden.
        MAX maximiza y actualiza alpha; MIN minimiza y actualiza beta.
        Si alpha >= beta no hace falta explorar los hijos restantes.
        contador registra hojas visitadas y NÚMERO DE HIJOS DIRECTOS
        omitidos por los cortes (no todas las hojas de subárboles).

        Corrige las líneas TODO. No cambies la recursión.
        """
        if contador is not None:
            contador["nodos"] += 1
        if isinstance(arbol, (int, float)):
            if contador is not None:
                contador["hojas"] += 1
            return arbol

        mejor = float("-inf") if maximizando else float("inf")
        for indice, hijo in enumerate(arbol):
            valor = self.alfa_beta(hijo, not maximizando, alpha, beta, contador)
            if maximizando:
                mejor = max(mejor, valor)
                # TODO EJ4A: actualizar alpha
                alpha = alpha
            else:
                mejor = min(mejor, valor)
                # TODO EJ4B: actualizar beta
                beta = beta

            # TODO EJ4C: condición de poda
            if False:
                if contador is not None:
                    contador["podas"] += len(arbol) - indice - 1
                break
        return mejor
    #-- fin EJ4 --#


def valor_minimax_arbol(arbol, maximizando=True):
    """Referencia COMPLETA, SIN poda, para contrastar resultados del EJ4."""
    if isinstance(arbol, (int, float)):
        return arbol
    valores = [valor_minimax_arbol(h, not maximizando) for h in arbol]
    return max(valores) if maximizando else min(valores)


def comprobar(etiqueta, condicion):
    print(etiqueta + ":", "OK" if condicion else "REVISAR")


if __name__ == "__main__":
    b = BusquedaAdversarial()
    print("LAB03 — BÚSQUEDA ADVERSARIAL — VERSIÓN FINAL")
    print("=" * 52)

    print("\nEJ1 — Nim: pierde quien retira la última")
    nim = [(n, b.minimax_nim(n, True)) for n in (1, 4, 5, 9, 10)]
    print("N y resultado desde MAX:", nim)
    comprobar("EJ1", nim == [(1, -1), (4, 1), (5, -1), (9, -1), (10, 1)])

    print("\nEJ2 — Evaluación heurística")
    tab_h1 = ["X", " ", " ", " ", "O", " ", " ", " ", " "]
    tab_h2 = ["X", "X", " ", " ", "O", " ", " ", " ", " "]
    tab_vacio = [" "] * 9
    print("h(tablero 1):", b.h(tab_h1), "h(tablero 2):", b.h(tab_h2))
    comprobar("EJ2", [b.h(t) for t in (tab_vacio, tab_h1, tab_h2)] == [0, -1, 0])

    print("\nEJ3 — Horizonte limitado")
    tablero = ["X", " ", " ", " ", "O", " ", " ", " ", " "]
    # Se prueba de forma INDEPENDIENTE: la heurística de EJ2 se sustituye
    # temporalmente por una función completa e inequívoca.
    h_alumno = b.h
    b.h = lambda t: sum(
        all(t[i] != "O" for i in linea) for linea in b.LINEAS
    ) - sum(
        all(t[i] != "X" for i in linea) for linea in b.LINEAS
    )
    try:
        valor1 = b.minimax_limitado(tablero, 0, 1, True)
        valor2 = b.minimax_limitado(tablero, 0, 2, True)
        # Estado terminal aun si se ha alcanzado el horizonte.
        victoria = ["X", "X", "X", "O", "O", " ", " ", " ", " "]
        empate = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]
        t1 = b.minimax_limitado(victoria, 0, 0, False)
        t2 = b.minimax_limitado(empate, 0, 0, True)
        print("k=1:", valor1, "k=2:", valor2, "terminal:", t1, "empate:", t2)
        comprobar("EJ3", (valor1, valor2, t1, t2) == (1, -1, 100, 0))
    except Exception as exc:
        print("EJ3: REVISAR (", type(exc).__name__, ")")
    finally:
        b.h = h_alumno

    print("\nEJ4 — Poda alfa-beta")
    arbol1 = [[6, 8, 7], [4, 9, 2], [7, 5, 9]]
    arbol2 = [[1, 3, 2], [8, 7, 9], [4, 6, 5]]
    # El segundo orden de utilidades evita asumir que siempre hay podas.
    casos = []
    for arbol, maximizando in ((arbol1, True), (arbol2, True),
                                ([[3, 5], [1, 4]], False)):
        cuenta = {"nodos": 0, "hojas": 0, "podas": 0}
        obtenido = b.alfa_beta(arbol, maximizando, float("-inf"),
                               float("inf"), cuenta)
        esperado = valor_minimax_arbol(arbol, maximizando)
        casos.append((obtenido, esperado, cuenta["hojas"], cuenta["podas"]))
    for i, (v, ref, hojas, podas) in enumerate(casos, 1):
        print("Árbol", i, "valor:", v, "Minimax:", ref,
              "hojas:", hojas, "hijos omitidos:", podas)
    comprobar("EJ4", all(v == ref for v, ref, _, _ in casos)
              and casos[0][2:] == (6, 3)
              and casos[1][2:] == (7, 2)
              and casos[2][2] <= 4)
    print("\nComprobaciones orientativas: revisa también tus líneas TODO.")
