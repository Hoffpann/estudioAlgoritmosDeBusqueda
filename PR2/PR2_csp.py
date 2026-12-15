"""PR2 · Enfoque CSP: backtracking + MVR + forward checking.

PRÁCTICA 2  Algoritmos de Búsqueda. Grado ISIA. Curso 26/27

AUTORES:
Alex Hoffmann
Javier de Benita
Miguel Perez

EXPLICACIONES:
Modelo: una variable por día (0=lunes ... 6=domingo). El valor de cada
variable es una pareja ordenada (tupla) de dos empleados distintos. El
dominio inicial de cada día lo da dominio_dia() del modelo común: 15 parejas
en la semana estándar y menos si hay indisponibilidades (escenario B).

Partes implementadas (bloques EJ1-EJ3 de la plantilla):
  * EJ1 MRV: se elige el día pendiente con menos parejas vivas en su dominio
    (tras forward checking). Los empates se rompen por el índice del día, lo
    que hace la búsqueda totalmente determinista.
  * EJ2 Forward checking: tras cada asignación se filtran los dominios de los
    días pendientes con consistente_parcial() (reglas duras + cota de
    capacidad del modelo común). Si un dominio queda vacío se poda la rama.
  * EJ3 Backtracking recursivo: cada nivel trabaja sobre una COPIA superficial
    del diccionario de dominios, así deshacer una asignación es simplemente
    descartar esa copia (no hay que "restaurar" valores a mano).
  * Extra opcional LCV (ordenar_valores): desactivado por defecto
    (USAR_LCV = False) para que el experimento oficial use exactamente
    backtracking + MRV + FC. Se activa con CSP.USAR_LCV = True; su efecto se
    analiza en la memoria (PR2_analisis.py).

Métricas que se registran:
  nodos      -> llamadas a backtracking() (nodos del árbol de búsqueda).
  intentos   -> parejas probadas como valor de una variable.
  retrocesos -> parejas que hubo que deshacer porque su subárbol no tenía
                solución (o porque FC detectó un dominio vacío).
  podas_fc   -> valores eliminados de dominios futuros por forward checking.

El CSP devuelve la PRIMERA solución factible; NO optimiza la penalización
blanda (se calcula después con el evaluador común evaluar_semana()).

Reproducir:  python PR2_csp.py
             python -m unittest discover -s tests -v
             python PR2_experimentos.py --semillas 10 --generaciones 200
"""
import time
from PR2_modelo import DIAS, ESCENARIOS, dominio_dia, consistente_parcial, evaluar_semana


class CSP:
    # Heurística opcional LCV. False = configuración oficial del experimento.
    USAR_LCV = False

    def __init__(self, escenario):
        self.escenario = escenario
        self.variables = list(range(len(DIAS)))
        self.dominios = {dia: dominio_dia(escenario, dia) for dia in self.variables}
        self.nodos = 0
        self.intentos = 0
        self.retrocesos = 0
        self.podas_fc = 0

    #-- ini EJ1 --#
    def seleccionar_variable(self, asignacion, dominios):
        """EJERCICIO CSP 1 — MRV (Minimum Remaining Values).

        Elegir el día no asignado con MENOR número de parejas disponibles.
        En empate, elegir el día de índice menor. El diccionario 'dominios'
        ya contiene los valores que quedaron tras forward checking.
        """
        # Días todavía sin valor (se recorren en orden para que sea determinista).
        pendientes = [dia for dia in self.variables if dia not in asignacion]
        # La clave (tamaño del dominio, índice) aplica MRV y desempata por
        # el día de menor índice: min() compara tuplas lexicográficamente.
        return min(pendientes, key=lambda dia: (len(dominios[dia]), dia))
    #-- fin EJ1 --#

    #-- ini EJ2 --#
    def forward_checking(self, asignacion, dominios):
        """EJERCICIO CSP 2 — Comprobación hacia delante.

        Tras asignar un día, filtra los dominios de los días pendientes.
        Conserva solo parejas que mantengan consistente_parcial() a True.
        Incrementa self.podas_fc por cada valor eliminado.
        Devuelve False si algún dominio pendiente queda vacío; True si no.
        No se deben modificar los dominios originales de self.dominios.
        """
        for dia in self.variables:
            if dia in asignacion:
                continue
            # Se construye una lista NUEVA: nunca se muta la lista recibida,
            # que puede estar compartida con el nivel anterior o con
            # self.dominios (las copias de los niveles son superficiales).
            vivos = [pareja for pareja in dominios[dia]
                     if consistente_parcial(self.escenario, {**asignacion, dia: pareja})]
            self.podas_fc += len(dominios[dia]) - len(vivos)
            dominios[dia] = vivos
            if not vivos:
                # Callejón sin salida detectado antes de bajar en el árbol.
                return False
        return True
    #-- fin EJ2 --#

    def ordenar_valores(self, dia, asignacion, dominios):
        """Extra opcional — LCV (Least Constraining Value).

        Ordena las parejas del día elegido de modo que primero se prueben las
        que dejan MÁS valores vivos en los dominios de los días pendientes.
        Con USAR_LCV = False devuelve el orden del dominio (lexicográfico).
        Este cálculo no suma podas_fc: es una estimación, no una poda real.
        """
        valores = list(dominios[dia])
        if not self.USAR_LCV:
            return valores

        def valores_restantes(pareja):
            prueba = {**asignacion, dia: pareja}
            return sum(1 for otro in self.variables if otro not in prueba
                       for p in dominios[otro]
                       if consistente_parcial(self.escenario, {**prueba, otro: p}))

        # sorted() es estable: en empate se conserva el orden lexicográfico.
        return sorted(valores, key=valores_restantes, reverse=True)

    #-- ini EJ3 --#
    def backtracking(self, asignacion, dominios):
        """EJERCICIO CSP 3 — Búsqueda con vuelta atrás.

        1. Detecta solución completa; 2. elige día mediante MVR;
        3. prueba parejas consistentes; 4. aplica forward checking;
        5. llama recursivamente; 6. retrocede si falla.
        Devuelve un diccionario {dia: pareja} o None si no hay solución.
        """
        self.nodos += 1

        # 1. Solución completa: los siete días tienen pareja.
        if len(asignacion) == len(self.variables):
            return dict(asignacion)

        # 2. Variable a asignar según MRV.
        dia = self.seleccionar_variable(asignacion, dominios)

        # 3. Probar los valores del dominio actual (orden LCV si se activa).
        for pareja in self.ordenar_valores(dia, asignacion, dominios):
            self.intentos += 1
            asignacion[dia] = pareja
            # Comprobación de consistencia: con FC suele ser redundante, pero
            # es imprescindible para el primer día (cuyo dominio no ha pasado
            # por FC) y protege frente a cambios en el orden de las llamadas.
            if consistente_parcial(self.escenario, asignacion):
                # 4. Copia superficial de los dominios para este nivel: el
                # nivel anterior conserva intactas sus listas.
                nuevos = dict(dominios)
                nuevos[dia] = [pareja]
                if self.forward_checking(asignacion, nuevos):
                    # 5. Recursión sobre el resto de días.
                    resultado = self.backtracking(asignacion, nuevos)
                    if resultado is not None:
                        return resultado
            # 6. Retroceso: deshacer la asignación y probar la siguiente pareja.
            del asignacion[dia]
            self.retrocesos += 1

        # Ningún valor del día lleva a solución: fallo en este nodo.
        return None
    #-- fin EJ3 --#

    def resolver(self):
        """NO MODIFICAR: mide la primera solución factible, o certifica agotamiento."""
        self.nodos = self.intentos = self.retrocesos = self.podas_fc = 0
        inicio = time.perf_counter()
        solucion = self.backtracking({}, {d: vals[:] for d, vals in self.dominios.items()})
        duracion = time.perf_counter() - inicio
        semana = None if solucion is None else [solucion[d] for d in self.variables]
        info = None if semana is None else evaluar_semana(self.escenario, semana)
        if info is not None and not info.factible:
            raise AssertionError("El CSP devolvió una semana no factible")
        return {"semana": semana, "evaluacion": info, "tiempo_s": duracion,
                "nodos": self.nodos, "intentos": self.intentos,
                "retrocesos": self.retrocesos, "podas_fc": self.podas_fc,
                "agotado": semana is None}


if __name__ == "__main__":
    from PR2_modelo import imprimir_semana
    for clave in ("A", "B", "C"):
        r = CSP(ESCENARIOS[clave]).resolver()
        print(f"Escenario {clave}: {imprimir_semana(r['semana'])}")
        print("Nodos:", r["nodos"], "Tiempo (s):", round(r["tiempo_s"], 5))
