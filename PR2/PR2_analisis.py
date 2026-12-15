"""PR2 · Análisis complementario para la memoria (NO sustituye a PR2_experimentos.py).

PRÁCTICA 2  Algoritmos de Búsqueda. Grado ISIA. Curso 26/27
AUTORES: ver cabecera de PR2_csp.py / PR2_ag.py.

Qué hace (solo biblioteca estándar; las figuras requieren matplotlib y se
omiten si no está instalado):
  1. CSP: repite cada escenario N veces para obtener una mediana de tiempo
     estable y compara la configuración oficial (MRV+FC) con MRV+FC+LCV.
     Ablación: backtracking puro y versiones sin la cota de capacidad
     (la sustitución de consistente_parcial es temporal y solo en memoria).
  2. Óptimo exacto: cuenta por programación dinámica TODAS las semanas
     factibles de cada escenario y su mínima penalización blanda. Sirve de
     referencia para valorar la calidad del CSP y del AG.
  3. AG: con el protocolo oficial (50 individuos, 200 generaciones, semillas
     0-9) extrae del historial la generación de la primera solución factible
     y la generación en que se alcanza el mejor valor final.
  4. Sensibilidad del AG: población y probabilidad de mutación.

Salidas: analisis_csp.csv, analisis_optimo.csv, analisis_ag_convergencia.csv,
         analisis_ag_sensibilidad.csv, analisis_csp_ablacion.csv
         y figuras fig_*.png.
Uso: python PR2_analisis.py
"""
import csv
import statistics
import time
from collections import defaultdict

from PR2_modelo import (DIAS, EMPLEADOS, ESCENARIOS, PESO_DURA, PESO_EQUILIBRIO,
                        PESO_EXCESO_DF, PESO_FINDE, dominio_dia)
from PR2_csp import CSP
from PR2_ag import GeneticAlgorithm

REPETICIONES_CSP = 30
SEMILLAS = range(10)


def guardar_csv(nombre, filas):
    with open(nombre, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print("Guardado", nombre)


# ---------------------------------------------------------------- 1. CSP
def analisis_csp():
    filas = []
    for usar_lcv in (False, True):
        CSP.USAR_LCV = usar_lcv
        for clave, esc in ESCENARIOS.items():
            tiempos = []
            for _ in range(REPETICIONES_CSP):
                r = CSP(esc).resolver()
                tiempos.append(r["tiempo_s"])
            ev = r["evaluacion"]
            filas.append({"escenario": clave, "variante": "MRV+FC+LCV" if usar_lcv else "MRV+FC",
                          "factible": int(ev is not None),
                          "blandas": ev.blandas if ev else "",
                          "mediana_tiempo_ms": round(1000 * statistics.median(tiempos), 4),
                          "nodos": r["nodos"], "intentos": r["intentos"],
                          "retrocesos": r["retrocesos"], "podas_fc": r["podas_fc"],
                          "semana": " ".join("-".join(p) for p in r["semana"]) if r["semana"] else "Sin solución"})
    CSP.USAR_LCV = False  # restaurar la configuración oficial
    guardar_csv("analisis_csp.csv", filas)
    return filas


# ------------------------------------------------- 1b. Ablación del CSP
def _consistente_sin_cota(esc, asignacion):
    """Igual que consistente_parcial() del modelo pero SIN la cota de capacidad.

    Solo se usa aquí, para medir cuánto aporta esa cota. El modelo común
    (PR2_modelo.py) no se modifica.
    """
    cargas = {e: 0 for e in EMPLEADOS}
    for dia, pareja in asignacion.items():
        if tuple(sorted(pareja)) not in dominio_dia(esc, dia):
            return False
        for e in pareja:
            cargas[e] += 1
            if cargas[e] > esc.max_dias:
                return False
    for e in EMPLEADOS:
        racha = 0
        for dia in range(len(DIAS)):
            racha = racha + 1 if dia in asignacion and e in asignacion[dia] else 0
            if racha > esc.max_consecutivos:
                return False
    return True


class CSPBacktrackingPuro(CSP):
    """Backtracking cronológico: orden fijo de días y sin forward checking."""

    def seleccionar_variable(self, asignacion, dominios):
        return min(d for d in self.variables if d not in asignacion)

    def forward_checking(self, asignacion, dominios):
        return True


def analisis_ablacion():
    import PR2_csp
    original = PR2_csp.consistente_parcial
    filas = []
    variantes = [("BT puro", CSPBacktrackingPuro, original),
                 ("MRV+FC", CSP, original),
                 ("BT puro sin cota", CSPBacktrackingPuro, _consistente_sin_cota),
                 ("MRV+FC sin cota", CSP, _consistente_sin_cota)]
    try:
        for nombre, clase, consistencia in variantes:
            PR2_csp.consistente_parcial = consistencia  # sustitución temporal
            for clave, esc in ESCENARIOS.items():
                r = clase(esc).resolver()
                filas.append({"variante": nombre, "escenario": clave,
                              "factible": int(r["semana"] is not None),
                              "blandas": r["evaluacion"].blandas if r["evaluacion"] else "",
                              "tiempo_s": round(r["tiempo_s"], 5), "nodos": r["nodos"],
                              "intentos": r["intentos"], "retrocesos": r["retrocesos"],
                              "podas_fc": r["podas_fc"]})
                print(f"  {nombre:18s} {clave}: nodos={r['nodos']} t={r['tiempo_s']:.4f}s")
    finally:
        PR2_csp.consistente_parcial = original
    guardar_csv("analisis_csp_ablacion.csv", filas)
    return filas


# ---------------------------------------------------------- 2. Óptimo exacto
def optimo_exacto(esc):
    """DP día a día. Estado = (cargas, rachas actuales, turnos finde de A/B/C).

    Solo se generan estados que respetan las reglas duras, así que al final
    cada estado representa semanas factibles; se cuenta cuántas hay y se
    calcula la penalización blanda exacta de cada estado final.
    """
    n = len(EMPLEADOS)
    idx = {e: i for i, e in enumerate(EMPLEADOS)}
    estados = defaultdict(int)
    estados[((0,) * n, (0,) * n, 0)] = 1
    for dia in range(len(DIAS)):
        nuevos = defaultdict(int)
        for (cargas, rachas, finde), cuenta in estados.items():
            for pareja in dominio_dia(esc, dia):
                trab = {idx[e] for e in pareja}
                c = tuple(cargas[i] + (i in trab) for i in range(n))
                r = tuple(rachas[i] + 1 if i in trab else 0 for i in range(n))
                if max(c) > esc.max_dias or max(r) > esc.max_consecutivos:
                    continue
                f = finde + (sum(e in "ABC" for e in pareja) if dia >= 5 else 0)
                nuevos[(c, r, f)] += cuenta
        estados = nuevos
    distribucion = defaultdict(int)
    for (cargas, _, finde), cuenta in estados.items():
        exceso = sum(max(0, cargas[idx[e]] - 3) for e in "DF")
        blandas = (PESO_FINDE * finde + PESO_EXCESO_DF * exceso
                   + PESO_EQUILIBRIO * (max(cargas) - min(cargas)))
        distribucion[blandas] += cuenta
    total_factibles = sum(distribucion.values())
    espacio = 1
    for dia in range(len(DIAS)):
        espacio *= len(dominio_dia(esc, dia))
    return total_factibles, espacio, distribucion


def analisis_optimo():
    filas, distribuciones = [], {}
    for clave, esc in ESCENARIOS.items():
        total, espacio, dist = optimo_exacto(esc)
        distribuciones[clave] = dist
        mejor = min(dist) if dist else ""
        filas.append({"escenario": clave, "espacio_cromosomas": espacio,
                      "semanas_factibles": total,
                      "fraccion_factible_pct": round(100 * total / espacio, 3),
                      "blandas_optima": mejor,
                      "semanas_optimas": dist[mejor] if dist else 0,
                      "blandas_mediana_factibles": _mediana_ponderada(dist) if dist else ""})
        print(f"  {clave}: {total} factibles de {espacio}; óptimo blandas={mejor}")
    guardar_csv("analisis_optimo.csv", filas)
    return filas, distribuciones


def _mediana_ponderada(dist):
    total, acum = sum(dist.values()), 0
    for valor in sorted(dist):
        acum += dist[valor]
        if acum >= total / 2:
            return valor


# ------------------------------------------------------- 3. Convergencia AG
def analisis_ag():
    filas, historiales = [], {}
    for clave, esc in ESCENARIOS.items():
        historiales[clave] = []
        for s in SEMILLAS:
            r = GeneticAlgorithm(esc, poblacion_size=50, generaciones=200, semilla=s).ejecutar()
            h = r["historial"]
            historiales[clave].append(h)
            gen_factible = next((g for g, v in enumerate(h) if v > -PESO_DURA), "")
            gen_mejor = h.index(h[-1])
            filas.append({"escenario": clave, "semilla": s,
                          "fitness_gen0": h[0], "fitness_final": h[-1],
                          "duras_final": r["evaluacion"].duras,
                          "blandas_final": r["evaluacion"].blandas,
                          "gen_primera_factible": gen_factible,
                          "gen_alcanza_mejor": gen_mejor,
                          "evals_hasta_mejor": 50 * (gen_mejor + 1),
                          "semana": " ".join("-".join(p) for p in r["semana"])})
    guardar_csv("analisis_ag_convergencia.csv", filas)
    return filas, historiales


# ------------------------------------------------------ 4. Sensibilidad AG
def analisis_sensibilidad():
    filas = []
    configs = [(30, 0.15), (50, 0.05), (50, 0.15), (50, 0.30), (100, 0.15)]
    for clave in ("A", "B"):
        for pob, pm in configs:
            gens, blandas = [], []
            t0 = time.perf_counter()
            for s in SEMILLAS:
                r = GeneticAlgorithm(ESCENARIOS[clave], poblacion_size=pob, generaciones=200,
                                     prob_mutacion=pm, semilla=s).ejecutar()
                h = r["historial"]
                gens.append(h.index(h[-1]))
                blandas.append(r["evaluacion"].blandas)
            filas.append({"escenario": clave, "poblacion": pob, "prob_mutacion": pm,
                          "tasa_optimo_pct": 100 * sum(b == 1 for b in blandas) / len(blandas),
                          "mediana_blandas": statistics.median(blandas),
                          "mediana_gen_mejor": statistics.median(gens),
                          "max_gen_mejor": max(gens),
                          "tiempo_total_s": round(time.perf_counter() - t0, 3)})
    guardar_csv("analisis_ag_sensibilidad.csv", filas)
    return filas


# ----------------------------------------------------------------- Figuras
def figuras(historiales):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib no disponible: se omiten las figuras")
        return
    fig, ejes = plt.subplots(1, 3, figsize=(12, 3.4), constrained_layout=True)
    for eje, clave in zip(ejes, ("A", "B", "C")):
        for h in historiales[clave]:
            # Se dibuja -fitness = 1000*duras + blandas del mejor histórico.
            ys = [-v for v in h]
            eje.step(range(len(h)), ys, where="post", color="#2a6fb0", alpha=0.45, lw=1.2)
        eje.set_xscale("symlog", linthresh=10)
        eje.set_xlabel("Generación (escala log.)")
        eje.set_ylabel("-fitness del mejor (1000·duras + blandas)")
        eje.set_title(f"Escenario {clave} · 10 semillas")
        eje.grid(alpha=0.3)
        eje.yaxis.get_major_locator().set_params(integer=True)
        if clave == "C":
            # Zoom en la franja de 2 violaciones duras (mínimo posible: 14-12).
            eje.set_ylim(2000, 2010)
            eje.text(0.97, 0.95, "una semilla parte de 3005\n(fuera de escala)",
                     transform=eje.transAxes, ha="right", va="top", fontsize=8)
        else:
            eje.set_ylim(bottom=0)
    fig.savefig("fig_convergencia_ag.png", dpi=180)
    print("Guardado fig_convergencia_ag.png")


def figura_distribucion(distribuciones, csp_filas):
    """Histograma exacto de la penalización blanda de TODAS las semanas factibles."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    csp = {f["escenario"]: f["blandas"] for f in csp_filas if f["variante"] == "MRV+FC"}
    fig, ejes = plt.subplots(1, 2, figsize=(10, 3.2), constrained_layout=True)
    for eje, clave in zip(ejes, ("A", "B")):
        dist = distribuciones[clave]
        total = sum(dist.values())
        xs = sorted(dist)
        eje.bar(xs, [100 * dist[x] / total for x in xs], color="#9fb8d3", width=0.8)
        eje.axvline(1, color="#1b7f3b", lw=2, label="AG (10/10 semillas) = óptimo = 1")
        eje.axvline(csp[clave], color="#c0392b", lw=2, ls="--",
                    label=f"CSP primera solución = {csp[clave]}")
        eje.set_xlabel("Penalización blanda")
        eje.set_ylabel("% de semanas factibles")
        eje.set_title(f"Escenario {clave} · {total:,} semanas factibles".replace(",", "."))
        eje.set_ylim(top=1.35 * max(100 * v / total for v in dist.values()))
        eje.legend(fontsize=8, frameon=False, loc="upper right")
        eje.grid(alpha=0.3, axis="y")
    fig.savefig("fig_distribucion_blandas.png", dpi=180)
    print("Guardado fig_distribucion_blandas.png")


if __name__ == "__main__":
    print("1) CSP"); filas_csp = analisis_csp()
    print("1b) Ablación CSP"); analisis_ablacion()
    print("2) Óptimo exacto"); _, dists = analisis_optimo()
    print("3) Convergencia AG"); _, hist = analisis_ag()
    print("4) Sensibilidad AG"); analisis_sensibilidad()
    figuras(hist)
    figura_distribucion(dists, filas_csp)
