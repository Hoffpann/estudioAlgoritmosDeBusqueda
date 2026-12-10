# ================================================================
# LABORATORIO - 8-PUZZLE
# Parte 1: representación del problema (HECHA)
# Parte 2: búsqueda en anchura (BFS) (POR HACER)
# ================================================================
#
# ORDEN: Parte 0 -> A -> C -> E -> D -> F
# Ejecuta a menudo:  python3 Laboratorio_8Puzzle.py
# ================================================================

import numpy as np
import time                       # Parte F: medir el tiempo
from collections import deque     # Parte B: la cola FIFO


# ================================================================
# REPRESENTACIÓN DEL PROBLEMA - 8-PUZZLE  (Parte 1)
# ================================================================

class Puzzle8:

    def __init__(self, estado):
        # Convertimos la lista en una matriz 3x3
        self.estado = np.array(estado).reshape((3, 3))


    def mostrar(self):
        print(self.estado)


    def mover(self, direccion):
        fila, col = np.where(self.estado == 0)
        fila = fila[0]
        col = col[0]

        movimientos = {
            'arriba': (-1, 0),
            'abajo': (1, 0),
            'izquierda': (0, -1),
            'derecha': (0, 1)
        }

        if direccion not in movimientos.keys():
            return False

        df, dc = movimientos[direccion]
        nueva_fila = fila + df
        nueva_col = col + dc

        if nueva_fila < 0 or nueva_fila > 2 or nueva_col < 0 or nueva_col > 2:
            return False

        self.estado[fila, col] = self.estado[nueva_fila, nueva_col]
        self.estado[nueva_fila, nueva_col] = 0
        return True


    def sucesores(self):
        """
        Devuelve una lista con los estados alcanzables
        desde el estado actual mediante un movimiento.
        """

        sucesores = []

        movimientos = [
            'arriba', 'abajo', 'izquierda', 'derecha'
        ]

        for movimiento in movimientos:
            copia = Puzzle8(self.estado)
            if copia.mover(movimiento):
                sucesores.append((movimiento,copia))
        return sucesores


    # ------------------------------------------------------------
    # PARTE C - Comparar y hashear puzzles
    # ------------------------------------------------------------

    def __eq__(self, other):
        """Dos puzzles son iguales si tienen el mismo tablero (a == b)."""
        # TODO PARTE C
        return NotImplemented


    def __hash__(self):
        """Permite guardar Puzzle8 en sets y diccionarios."""
        # TODO PARTE C
        return id(self)


    def __str__(self):
        """Para poder hacer print(puzzle) directamente. (Ya hecho.)"""
        filas = []
        for fila in self.estado:
            filas.append(' '.join(str(x) if x != 0 else '_' for x in fila))
        return '\n'.join(filas)


# ================================================================
# PARTE A - EL NODO DE BÚSQUEDA
# ================================================================

class Nodo:

    def __init__(self, estado, padre=None, accion=None, profundidad=0, coste=0):
        """
        estado       : el Puzzle8 de este nodo
        padre        : el Nodo del que procede (None si es la raíz)
        accion       : movimiento que nos trajo aquí (None si es la raíz)
        profundidad  : número de pasos desde la raíz
        coste        : coste acumulado desde la raíz
        """
        # TODO PARTE A
        pass


# ================================================================
# PARTE E - RECONSTRUIR EL CAMINO
# ================================================================
def reconstruir_camino(nodo):
    """Devuelve la lista de NODOS desde la raíz hasta 'nodo'."""
    camino = []

    # TODO PARTE E

    return camino


# ================================================================
# PARTE D - BÚSQUEDA EN ANCHURA (BFS)
# ================================================================
def busqueda_anchura(estado_inicial, estado_final, funcion_sucesores):
    """
    Busca un camino desde estado_inicial hasta estado_final con BFS.

    funcion_sucesores: función que recibe un estado y devuelve
                       parejas (acción, estado_sucesor).

    Devuelve 4 cosas:
        (nodo_final, nodos_expandidos, nodos_generados, max_frontera)
        nodo_final es None si no hay solución.
    """

    nodos_expandidos = 0
    nodos_generados = 0
    max_frontera = 0

    # TODO 1. Crear nodo raíz
    # TODO 2. Inicializar frontera (FIFO)
    # TODO 3. Inicializar conjunto de visitados
    # TODO 4. Mientras haya nodos pendientes...
    #      5. Extraer el primero
    #      6. Comprobar objetivo
    #      7. Generar sucesores
    #      8. Evitar estados repetidos
    #      9. Añadir sucesores a la frontera (y actualizar estadísticas)

    # 10. Si no queda frontera, no hay solución
    return None, nodos_expandidos, nodos_generados, max_frontera


# ================================================================
# PARTE F - MOSTRAR RESULTADOS (ya hecho, úsalo en tus pruebas)
# ================================================================
def mostrar_solucion(nodo_final, expandidos, generados, max_frontera, tiempo):
    if nodo_final is None:
        print('\nNo se encontró solución.')
        return

    camino = reconstruir_camino(nodo_final)

    print(f'Movimientos: {len(camino) - 1}')
    print(f'Nodos expandidos: {expandidos}')
    print(f'Nodos generados: {generados}')
    print(f'Máxima frontera: {max_frontera}')
    print(f'Tiempo: {tiempo:.6f} s')
    print('Acciones:', ' -> '.join(n.accion for n in camino[1:]))


# ================================================================
# PREGUNTAS DEL GUION (responde en comentarios)
# ================================================================
# 1. (Apartado 3) ¿Por qué una cola FIFO encaja con explorar por niveles?
#    RESPUESTA:
#
# 2. (Parte B) ¿Qué cambiaría si usásemos una pila en vez de una cola?
#    RESPUESTA:
#
# 3. (Parte E) Si recorres desde el objetivo hasta la raíz, ¿en qué
#    orden salen los nodos? ¿Qué hay que hacer antes de devolverlos?
#    RESPUESTA:
#
# 4. (Cierre) ¿Por qué, con movimientos de coste uniforme, la primera
#    solución que encuentra BFS tiene el mínimo número de movimientos?
#    RESPUESTA:


# ================================================================
# PRUEBAS
# ================================================================
def pruebas_parte1():
    puzzle = Puzzle8([1, 2, 3, 4, 5, 6, 7, 0, 8])
    print('Estado inicial:')
    puzzle.mostrar()

    print('\nSucesores:')
    for accion,estado in puzzle.sucesores():
        print(accion)
        estado.mostrar()
        print()


def experimento_final():
    """PARTE F: compara las tres configuraciones del guion."""
    objetivo = Puzzle8([1, 2, 3, 4, 5, 6, 7, 8, 0])
    configuraciones = {
        'Fácil':   [1, 2, 3, 4, 5, 6, 7, 0, 8],
        'Media':   [1, 3, 6, 4, 2, 8, 7, 5, 0],
        'Media +': [1, 3, 6, 5, 0, 2, 4, 7, 8],
    }
    for nombre, lista in configuraciones.items():
        print(f'\n--- {nombre}: {lista} ---')
        inicio = time.perf_counter()
        resultado = busqueda_anchura(Puzzle8(lista), objetivo, Puzzle8.sucesores)
        fin = time.perf_counter()
        mostrar_solucion(*resultado, fin - inicio)


# ================================================================
# COMPROBACIONES AUTOMÁTICAS (no hace falta tocar nada de aquí)
# ================================================================
def _probar(nombre, prueba):
    try:
        ok, detalle = prueba()
    except Exception as e:
        ok, detalle = False, f'error: {type(e).__name__}: {e}'
    print(f"  {'✅' if ok else '❌'} {nombre:<28} {detalle}")
    return ok


def comprobar():
    print('\n' + '=' * 64)
    print(' COMPROBANDO LA PARTE 2')
    print('=' * 64)

    def p0():
        s = Puzzle8([1, 2, 3, 4, 5, 6, 7, 0, 8]).sucesores()
        ok = (len(s) == 3 and all(isinstance(x, tuple) and len(x) == 2 for x in s)
              and [a for a, _ in s] == ['arriba', 'izquierda', 'derecha'])
        return ok, 'sucesores() devuelve parejas (acción, estado)' if ok else f'devuelve {s[:1]}...'

    def pa():
        r = Nodo(Puzzle8([1, 2, 3, 4, 5, 6, 7, 0, 8]))
        h = Nodo('x', padre=r, accion='arriba', profundidad=1, coste=1)
        ok = (r.padre is None and r.accion is None and r.profundidad == 0
              and r.coste == 0 and h.padre is r and h.accion == 'arriba'
              and h.profundidad == 1 and h.coste == 1 and h.estado == 'x')
        return ok, 'atributos correctos' if ok else 'revisa los atributos'

    def pc():
        a, b = Puzzle8([1, 2, 3, 4, 5, 6, 7, 8, 0]), Puzzle8([1, 2, 3, 4, 5, 6, 7, 8, 0])
        c = Puzzle8([1, 2, 3, 4, 5, 6, 7, 0, 8])
        ok = a == b and a != c and len({a, b, c}) == 2 and a != 'hola'
        return ok, f'a == b -> {a == b}, tamaño del set {len({a, b, c})} (esperado True, 2)'

    def pe():
        r = Nodo('A')
        h = Nodo('B', padre=r)
        n = Nodo('C', padre=h)
        c = [x.estado for x in reconstruir_camino(n)]
        return c == ['A', 'B', 'C'], f'obtenido {c} (esperado [A, B, C])'

    def pd():
        obj = Puzzle8([1, 2, 3, 4, 5, 6, 7, 8, 0])
        prof = []
        for lista in ([1, 2, 3, 4, 5, 6, 7, 0, 8], [1, 3, 6, 4, 2, 8, 7, 5, 0],
                      [1, 3, 6, 5, 0, 2, 4, 7, 8]):
            n, *_ = busqueda_anchura(Puzzle8(lista), obj, Puzzle8.sucesores)
            prof.append(n.profundidad if n else None)
        return prof == [1, 6, 8], f'profundidades {prof} (esperado [1, 6, 8])'

    pruebas = [('Parte 0. sucesores', p0), ('Parte A. Nodo', pa),
               ('Parte C. __eq__ / __hash__', pc), ('Parte E. reconstruir', pe),
               ('Parte D. BFS', pd)]
    resultados = [_probar(n, p) for n, p in pruebas]
    print(f'\n  {sum(resultados)}/{len(resultados)} partes correctas')

    if all(resultados):
        print('\n' + '=' * 64)
        print(' 🎉 ¡TODO BIEN! EXPERIMENTO FINAL (Parte F)')
        print('=' * 64)
        experimento_final()
        print('\n  Ahora responde las PREGUNTAS DEL GUION.')


if __name__ == '__main__':
    pruebas_parte1()
    comprobar()