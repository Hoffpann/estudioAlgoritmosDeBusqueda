"""Protocolo comparativo común. No modificar las métricas ni los escenarios.

Uso: python PR2_experimentos.py --semillas 10 --generaciones 200
Prueba rápida: python PR2_experimentos.py --semillas 2 --generaciones 15
Escribe resultados_por_semilla.csv y resumen.csv.
"""
import argparse
import csv
import statistics
from PR2_modelo import ESCENARIOS, certificado_imposibilidad_simple
from PR2_csp import CSP
from PR2_ag import GeneticAlgorithm


def mediana(vals):
    return round(statistics.median(vals), 6) if vals else ""


def ejecutar_bateria(n_semillas=10, generaciones=200, poblacion=50, claves=("A", "B", "C")):
    filas = []
    resumen = []
    for clave in claves:
        escenario = ESCENARIOS[clave]
        print(f"\n{clave}: {escenario.descripcion}")
        prueba = certificado_imposibilidad_simple(escenario)
        if prueba:
            print("  Certificado lógico disponible (independiente del AG):", prueba)
        c = CSP(escenario).resolver()
        dato_csp = c["evaluacion"]
        print("  CSP:", "FACTIBLE" if dato_csp else "SIN SOLUCIÓN",
              "nodos", c["nodos"], "t", round(c["tiempo_s"], 5),
              "blandas", dato_csp.blandas if dato_csp else "-")
        filas.append({"escenario": clave, "metodo": "CSP", "semilla": "",
                      "factible": int(dato_csp is not None),
                      "duras": dato_csp.duras if dato_csp else "",
                      "blandas": dato_csp.blandas if dato_csp else "",
                      "tiempo_s": round(c["tiempo_s"], 6),
                      "tiempo_primera_factible_s": round(c["tiempo_s"], 6) if dato_csp else "",
                      "nodos_csp": c["nodos"], "retrocesos_csp": c["retrocesos"],
                      "evaluaciones_fitness": ""})
        resultados = []
        for semilla in range(n_semillas):
            r = GeneticAlgorithm(escenario, poblacion_size=poblacion,
                                 generaciones=generaciones, semilla=semilla).ejecutar()
            info = r["evaluacion"]
            resultados.append(r)
            filas.append({"escenario": clave, "metodo": "AG", "semilla": semilla,
                          "factible": int(info.factible), "duras": info.duras,
                          "blandas": info.blandas if info.factible else "",
                          "tiempo_s": round(r["tiempo_s"], 6),
                          "tiempo_primera_factible_s": round(r["tiempo_primera_factible_s"], 6)
                          if r["tiempo_primera_factible_s"] is not None else "",
                          "nodos_csp": "", "retrocesos_csp": "",
                          "evaluaciones_fitness": r["evaluaciones"]})
        exitos = [r for r in resultados if r["evaluacion"].factible]
        tasa = round(100 * len(exitos) / len(resultados), 1)
        print(f"  AG: tasa factible {tasa}% (n={n_semillas}),",
              "mediana t", mediana([r["tiempo_s"] for r in resultados]),
              "mediana blandas factibles", mediana([r["evaluacion"].blandas for r in exitos]))
        resumen.append({"escenario": clave, "csp_factible": bool(dato_csp),
                        "csp_blandas": dato_csp.blandas if dato_csp else "",
                        "csp_tiempo_s": round(c["tiempo_s"], 6),
                        "csp_nodos": c["nodos"],
                        "ag_semillas": n_semillas, "ag_tasa_factible_pct": tasa,
                        "ag_mediana_tiempo_s": mediana([r["tiempo_s"] for r in resultados]),
                        "ag_mediana_blandas_factibles": mediana([r["evaluacion"].blandas for r in exitos]),
                        "ag_mediana_evaluaciones": mediana([r["evaluaciones"] for r in resultados])})
    for fichero, datos in (("resultados_por_semilla.csv", filas), ("resumen.csv", resumen)):
        with open(fichero, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(datos[0]))
            w.writeheader()
            w.writerows(datos)
        print("Guardado", fichero)
    return filas, resumen


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--semillas", type=int, default=10)
    ap.add_argument("--generaciones", type=int, default=200)
    ap.add_argument("--poblacion", type=int, default=50)
    ap.add_argument("--escenarios", nargs="+", choices=tuple(ESCENARIOS), default=list(ESCENARIOS))
    args = ap.parse_args()
    if args.semillas < 1:
        ap.error("--semillas debe ser >= 1")
    ejecutar_bateria(args.semillas, args.generaciones, args.poblacion, args.escenarios)
