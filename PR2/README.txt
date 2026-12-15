PRÁCTICA 2 - ALGORITMOS DE BÚSQUEDA - CURSO 2026/2027
=====================================================
Caso: asignación semanal de turnos con CSP y algoritmo genético.

CONTENIDO
---------
PR2_modelo.py         Modelo, escenarios y validador común. NO MODIFICAR.
PR2_csp.py            Plantilla de Backtracking + MVR + Forward Checking.
PR2_ag.py             Plantilla de AG con operadores y fitness.
PR2_experimentos.py   Ejecuta y exporta la comparación (CSV).
tests/test_pr2.py     Pruebas que deben superarse al terminar los TODO.

Python 3.10 o superior. Sin bibliotecas externas.

PASOS
-----
1. Leer el enunciado. Trabajar en equipo de prácticas, con ambas plantillas.
2. Completar los métodos de los bloques #-- ini EJx --# y #-- fin EJx --#.
3. Ejecutar:  python PR2_csp.py
4. Ejecutar:  python PR2_ag.py
5. Ejecutar:  python -m unittest discover -s tests -v
6. Prueba breve: python PR2_experimentos.py --semillas 2 --generaciones 15
7. Experimento de entrega: python PR2_experimentos.py --semillas 10 --generaciones 200

El experimento crea dos archivos CSV para elaborar la memoria:
  resultados_por_semilla.csv  y  resumen.csv

CRITERIO DE EVALUACIÓN
---------------------
- Una solución ES FACTIBLE solo si cumple TODAS las reglas duras.
- Entre soluciones factibles, MENOR penalización blanda es mejor.
- El fitness es NEGATIVO y cuanto MAYOR sea, mejor.
- El CSP proporcionado busca la primera solución factible (no optimiza blandas).
- El AG no certifica por sí solo la imposibilidad de un problema.
- Los nodos del CSP y las evaluaciones de fitness del AG NO son la misma métrica.
- El caso C tiene una demostración matemática de imposibilidad en el modelo común.

ENTREGA
-------
Entregar PR2.zip con PR2_csp.py, PR2_ag.py, PR2_modelo.py,
PR2_experimentos.py y los resultados CSV, junto con PR2.pdf.
Respetar las normas de uso de IA y autoría descritas en el enunciado.
