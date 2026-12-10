# ================================================================
# LABORATORIO 02 - BÚSQUEDA NO INFORMADA
# Plantilla para rellenar
# ================================================================
#
# PROBLEMA: un robot de rescate tiene que ir desde la Entrada (S)
# hasta la Salida (G1) de un edificio. El edificio es un grafo:
# cada nodo es una sala y cada arista un pasillo con su coste.
#
# Es el MISMO grafo que el demo del profe, así que puedes comprobar
# tus resultados con su opción 9 ("COMPARAR todos los algoritmos").
#
# IDEA CLAVE DEL TEMA: todos los algoritmos son el mismo esqueleto.
# Lo único que cambia es CÓMO SE GESTIONA ABIERTO (la frontera):
#     BFS -> cola FIFO        (sale el más antiguo)
#     DFS -> pila LIFO        (sale el más nuevo)
#     UCS -> cola prioridad   (sale el de menor coste g)
#
# CÓMO TRABAJAR:
#   1. Haz los ejercicios EN ORDEN (cada uno usa los anteriores).
#   2. Ejecuta el archivo: al final se comprueba todo solo.
#        python3 Lab02_Busqueda_No_Informada.py
#   3. Ve viendo cómo los ❌ se convierten en ✅.
# ================================================================

from collections import deque   # para la cola FIFO de BFS
import heapq                    # para la cola de prioridad de UCS


# ----------------------------------------------------------------
# EL GRAFO (no hay que tocarlo)
# ----------------------------------------------------------------
# Cada sala tiene una lista de (vecino, coste).
# Ejemplo: desde "S" puedes ir a "A" con coste 2, a "B" con coste 1...
GRAPH = {
    "S": [("A", 2), ("B", 1), ("C", 4)],
    "A": [("S", 2), ("D", 2), ("E", 5)],
    "B": [("S", 1), ("E", 2), ("F", 4)],
    "C": [("S", 4), ("F", 1), ("G", 3)],
    "D": [("A", 2), ("H", 3), ("I", 6)],
    "E": [("A", 5), ("B", 2), ("I", 2), ("J", 4)],
    "F": [("B", 4), ("C", 1), ("J", 2), ("K", 5)],
    "G": [("C", 3), ("K", 2), ("L", 4)],
    "H": [("D", 3), ("M", 4)],
    "I": [("D", 6), ("E", 2), ("M", 2), ("N", 5)],
    "J": [("E", 4), ("F", 2), ("N", 2), ("O", 6)],
    "K": [("F", 5), ("G", 2), ("O", 2), ("P", 4)],
    "L": [("G", 4), ("P", 2)],
    "M": [("H", 4), ("I", 2), ("Q", 5)],
    "N": [("I", 5), ("J", 2), ("Q", 2), ("R", 4)],
    "O": [("J", 6), ("K", 2), ("R", 2), ("T", 5)],
    "P": [("K", 4), ("L", 2), ("T", 2)],
    "Q": [("M", 5), ("N", 2), ("G1", 8)],
    "R": [("N", 4), ("O", 2), ("G1", 3)],
    "T": [("O", 5), ("P", 2), ("G1", 2)],
    "G1": [("Q", 8), ("R", 3), ("T", 2)],
}

START = "S"
GOAL = "G1"


# ================================================================
# EJERCICIO 0a - Coste de un camino   (calentamiento)
# ================================================================
def coste_camino(camino):
    """
    Recibe una lista de salas, por ejemplo ["S", "A", "D"],
    y devuelve el coste total: S->A (2) + A->D (2) = 4.

    Esta es la función g(n) del tema: la SUMA de los costes
    de las acciones desde el inicio.
    """

    total = 0

    # TODO: recorre el camino de dos en dos salas consecutivas
    #       (S, A), luego (A, D)... y suma el coste de cada pasillo.
    #
    # PISTA 1: zip(camino, camino[1:]) te da las parejas consecutivas.
    #          Pruébalo: list(zip([1,2,3], [2,3])) -> [(1,2), (2,3)]
    # PISTA 2: dict(GRAPH["S"]) convierte la lista de vecinos en un
    #          diccionario: {"A": 2, "B": 1, "C": 4}.
    #          Así dict(GRAPH[u])[v] es el coste de ir de u a v.

    return total


# ================================================================
# EJERCICIO 0b - Reconstruir el camino   (calentamiento)
# ================================================================
def reconstruir(padre, nodo):
    """
    Durante la búsqueda guardamos, para cada sala, DE DÓNDE venimos:
        padre = {"S": None, "A": "S", "D": "A"}
    Se lee: a D llegué desde A, a A llegué desde S, y S es el inicio.

    Esta función sigue los padres hacia atrás desde 'nodo' hasta el
    inicio y devuelve el camino EN ORDEN:
        reconstruir(padre, "D") -> ["S", "A", "D"]

    (Es el "CAMINO(NODO)" del pseudocódigo: por eso cada nodo
     guarda su padre, como vimos en el Tema 2.)
    """

    camino = []

    # TODO:
    #   1. Mientras 'nodo' no sea None:
    #        - añade 'nodo' al camino
    #        - pasa a su padre: nodo = padre[nodo]
    #   2. El camino te ha salido AL REVÉS (D, A, S). Dale la vuelta.
    #
    # PISTA: una lista se invierte con lista[::-1]

    return camino


# ================================================================
# EJERCICIO 1 - Búsqueda en ANCHURA (BFS)
# ================================================================
def bfs(inicio=START, meta=GOAL):
    """
    ABIERTO es una COLA FIFO: los sucesores entran POR EL FINAL
    y se saca siempre POR EL PRINCIPIO (el más antiguo).

    Devuelve dos cosas:
        - el camino encontrado (lista de salas), o None si no hay
        - la lista de nodos EXPANDIDOS, en orden
    """

    abierto = deque([inicio])     # la frontera
    padre = {inicio: None}        # de dónde viene cada nodo (y sirve
                                  # para saber cuáles ya hemos visto)
    expandidos = []

    # TODO: el bucle del algoritmo general
    #
    # Mientras 'abierto' no esté vacío:
    #   1. Saca el PRIMERO de abierto          -> abierto.popleft()
    #   2. ¿Es la meta?  -> devuelve (reconstruir(padre, actual), expandidos)
    #   3. Si no, apúntalo en 'expandidos'
    #   4. Para cada (vecino, coste) de GRAPH[actual]:
    #        si el vecino NO está todavía en 'padre' (no lo hemos visto):
    #            - apunta su padre:   padre[vecino] = actual
    #            - añádelo AL FINAL:  abierto.append(vecino)
    #
    # Si el bucle termina sin encontrar la meta -> return None, expandidos

    return None, expandidos


# ================================================================
# EJERCICIO 2 - Búsqueda en PROFUNDIDAD (DFS)
# ================================================================
def dfs(inicio=START, meta=GOAL):
    """
    ABIERTO es una PILA LIFO: se saca siempre el ÚLTIMO que entró.

    ¡Es casi igual que BFS! Compara las dos funciones cuando acabes:
    la diferencia es una sola línea (la "madre del cordero").
    """

    abierto = [inicio]            # una lista normal sirve como pila
    padre = {inicio: None}
    expandidos = []

    # TODO: copia tu bucle de BFS y cambia DOS cosas:
    #
    #   1. Sacar de la pila: abierto.pop()   (saca el ÚLTIMO)
    #      en vez de popleft()               (que sacaba el primero)
    #
    #   2. Recorre los vecinos AL REVÉS: reversed(GRAPH[actual])
    #      ¿Por qué? En una pila, lo último que metes es lo primero
    #      que sale. Si metes A, B, C, saldría C primero. Metiéndolos
    #      al revés (C, B, A), sale A primero: el orden "natural".
    #      (Así tu resultado coincide con el demo del profe.)

    return None, expandidos


# ================================================================
# EJERCICIO 3 - Búsqueda de COSTE UNIFORME (UCS / Dijkstra)
# ================================================================
def ucs(inicio=START, meta=GOAL):
    """
    ABIERTO es una COLA DE PRIORIDAD: se saca siempre el nodo con
    MENOR coste acumulado g(n).

    Cómo funciona heapq (la cola de prioridad de Python):
        heapq.heappush(abierto, (5, "A"))   # mete A con coste 5
        heapq.heappush(abierto, (2, "B"))   # mete B con coste 2
        heapq.heappop(abierto)              # -> (2, "B")  ¡el menor!
    Las tuplas se ordenan por su PRIMER elemento: por eso el coste
    va delante.
    """

    abierto = [(0, inicio)]       # (g, nodo)
    mejor_g = {inicio: 0}         # el coste más barato conocido a cada nodo
    padre = {inicio: None}
    cerrado = set()               # nodos ya expandidos (definitivos)
    expandidos = []

    # TODO:
    # Mientras 'abierto' no esté vacío:
    #   1. Saca el más barato:  g, actual = heapq.heappop(abierto)
    #   2. Si 'actual' ya está en 'cerrado' -> 'continue' (sáltalo:
    #      es una copia vieja y más cara que se quedó en la cola)
    #   3. Mételo en 'cerrado'
    #   4. ¿Es la meta? -> devuelve (reconstruir(padre, actual), expandidos)
    #   5. Apúntalo en 'expandidos'
    #   6. Para cada (vecino, peso) de GRAPH[actual]:
    #        nuevo_g = g + peso
    #        Si el vecino NO está en cerrado Y nuevo_g es MENOR que su
    #        mejor_g conocido (si no lo conocemos, cuenta como infinito):
    #            - actualiza mejor_g[vecino] y padre[vecino]
    #            - heapq.heappush(abierto, (nuevo_g, vecino))
    #
    # PISTA: mejor_g.get(vecino, float("inf")) devuelve infinito si el
    #        vecino todavía no está en el diccionario.
    #
    # ⚠️ OJO: la meta se comprueba al SACARLA, no al generarla.
    #    ¿Por qué? Repasa la tabla del grafo I...G2 de las diapositivas.

    return None, expandidos


# ================================================================
# EJERCICIO 4 - Búsqueda en PROFUNDIDAD LIMITADA (DLS)
# ================================================================
def dls(limite, inicio=START, meta=GOAL):
    """
    Como DFS, pero NO se baja más allá de 'limite' pasos.

    Aquí cambiamos de estrategia: en vez de un diccionario 'padre',
    en la pila guardamos CAMINOS COMPLETOS. Así:
        - la profundidad de un camino es len(camino) - 1
        - para evitar ciclos, basta mirar si el vecino ya está
          EN ESTE CAMINO (control de ciclos "de rama", diapositiva 48)

    Devuelve el camino encontrado, o None si no hay solución
    dentro del límite.
    """

    abierto = [[inicio]]          # pila de CAMINOS

    # TODO:
    # Mientras 'abierto' no esté vacío:
    #   1. Saca el último camino:  camino = abierto.pop()
    #   2. actual = camino[-1]     (la última sala del camino)
    #   3. ¿Es la meta? -> return camino
    #   4. Solo si la profundidad del camino es MENOR que el límite:
    #        para cada vecino de reversed(GRAPH[actual]):
    #            si el vecino NO está ya en el camino:
    #                abierto.append(camino + [vecino])
    #
    # PISTA: camino + [vecino] crea una lista NUEVA (no modifica la vieja).
    #        Es la misma idea de la "copia" del 8-puzzle.

    return None


# ================================================================
# EJERCICIO 5 - Búsqueda en PROFUNDIDAD ITERATIVA (IDS)
# ================================================================
def ids(limite_max=10, inicio=START, meta=GOAL):
    """
    Llama a DLS con límite 0, luego 1, luego 2... hasta encontrar
    la solución.

    Devuelve (camino, limite_con_el_que_se_encontro),
    o (None, None) si no la encuentra hasta limite_max.
    """

    # TODO: un bucle 'for' con range(...) que vaya probando límites.
    #       En cuanto dls(...) devuelva algo que no sea None, devuélvelo
    #       junto con el límite usado.
    #
    # PISTA: son 4 líneas. Toda la dificultad ya está dentro de dls().

    return None, None


# ================================================================
# EJERCICIO 6 (EXTRA) - Responde en comentarios
# ================================================================
# Cuando todo esté en ✅, mira la tabla comparativa que se imprime
# y responde aquí debajo:
#
# 1. ¿Qué algoritmo encuentra el camino de MENOR COSTE? ¿Por qué?
#    RESPUESTA:
#
# 2. BFS y UCS encuentran caminos con el mismo número de pasos (6),
#    pero distinto coste. ¿Qué está optimizando cada uno?
#    RESPUESTA:
#
# 3. ¿Por qué dls(4) devuelve None si la solución existe?
#    RESPUESTA:
#
# 4. DFS expande MENOS nodos que BFS en este grafo. ¿Significa eso que
#    DFS es siempre mejor? (Piensa en completitud y optimalidad.)
#    RESPUESTA:
#
# 5. Compara tu bfs() y tu dfs() línea a línea. ¿Cuál es la
#    "madre del cordero"?
#    RESPUESTA:


# ================================================================
# COMPROBACIONES AUTOMÁTICAS (no hace falta tocar nada de aquí)
# ================================================================
def _es_camino_valido(camino, inicio=START, meta=GOAL):
    if not camino or camino[0] != inicio or camino[-1] != meta:
        return False
    return all(v in dict(GRAPH[u]) for u, v in zip(camino, camino[1:]))


def _probar(nombre, prueba):
    try:
        ok, detalle = prueba()
    except Exception as e:
        ok, detalle = False, f"error: {type(e).__name__}: {e}"
    print(f"  {'✅' if ok else '❌'} {nombre:<32} {detalle}")
    return ok


def comprobar():
    print("\n" + "=" * 64)
    print(" COMPROBANDO TUS EJERCICIOS")
    print("=" * 64)

    def p0a():
        r = coste_camino(["S", "A", "D"])
        r2 = coste_camino(["S", "B", "E", "J", "N", "R", "G1"])
        return r == 4 and r2 == 16, f"S-A-D = {r} (esperado 4)"

    def p0b():
        padre = {"S": None, "A": "S", "D": "A"}
        r = reconstruir(padre, "D")
        return r == ["S", "A", "D"], f"obtenido {r} (esperado ['S', 'A', 'D'])"

    def p1():
        c, e = bfs()
        ok = _es_camino_valido(c) and len(c) - 1 == 6 and len(e) == 20
        return ok, f"camino {c}, {len(e)} expandidos (esperado: 6 pasos, 20 expandidos)"

    def p2():
        c, e = dfs()
        ok = _es_camino_valido(c) and len(e) == 16
        return ok, f"camino {c}, {len(e)} expandidos (esperado: 16 expandidos)"

    def p3():
        c, e = ucs()
        ok = _es_camino_valido(c) and coste_camino(c) == 16
        return ok, f"camino {c}, coste {coste_camino(c) if c else '-'} (esperado coste 16)"

    def p4():
        c4, c6 = dls(4), dls(6)
        ok = c4 is None and _es_camino_valido(c6)
        return ok, f"dls(4) = {c4} (esperado None) | dls(6) = {c6}"

    def p5():
        c, l = ids()
        ok = _es_camino_valido(c) and l == 6
        return ok, f"límite {l} (esperado 6), camino {c}"

    pruebas = [("0a. coste_camino", p0a), ("0b. reconstruir", p0b),
               ("1.  BFS (anchura)", p1), ("2.  DFS (profundidad)", p2),
               ("3.  UCS (coste uniforme)", p3), ("4.  DLS (prof. limitada)", p4),
               ("5.  IDS (prof. iterativa)", p5)]
    resultados = [_probar(n, p) for n, p in pruebas]

    print(f"\n  {sum(resultados)}/{len(resultados)} ejercicios correctos")

    if all(resultados):
        print("\n" + "=" * 64)
        print(" 🎉 ¡TODO BIEN! COMPARATIVA FINAL")
        print("=" * 64)
        print(f"  {'Algoritmo':<12}{'Pasos':>6}{'Coste':>7}{'Expandidos':>12}   Camino")
        for nombre, f in (("BFS", bfs), ("DFS", dfs), ("UCS", ucs)):
            c, e = f()
            print(f"  {nombre:<12}{len(c)-1:>6}{coste_camino(c):>7}{len(e):>12}   {' -> '.join(c)}")
        c, _ = ids()
        print(f"  {'IDS':<12}{len(c)-1:>6}{coste_camino(c):>7}{'-':>12}   {' -> '.join(c)}")
        print("\n  Ahora responde las preguntas del EJERCICIO 6.")


if __name__ == "__main__":
    comprobar()
