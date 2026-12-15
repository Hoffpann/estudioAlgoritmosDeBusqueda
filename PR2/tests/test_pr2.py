"""Pruebas de referencia. Antes de terminar los TODO fallarán algunas pruebas."""
import unittest
from PR2_modelo import ESCENARIOS, DIAS, dominio_dia, consistente_parcial, evaluar_semana, certificado_imposibilidad_simple
from PR2_csp import CSP
from PR2_ag import GeneticAlgorithm


class TestModelo(unittest.TestCase):
    def test_parejas(self):
        self.assertEqual(len(dominio_dia(ESCENARIOS["A"], 0)), 15)
        self.assertTrue(all(len(set(p)) == 2 for p in dominio_dia(ESCENARIOS["A"], 1)))

    def test_escenario_c_inviable_por_capacidad(self):
        self.assertIn("Capacidad", certificado_imposibilidad_simple(ESCENARIOS["C"]))

    def test_restricciones(self):
        e = ESCENARIOS["A"]
        self.assertFalse(consistente_parcial(e, {0: ("A", "B"), 1: ("A", "C"), 2: ("A", "D"), 3: ("A", "E")}))
        self.assertFalse(consistente_parcial(e, {0: ("A", "A")}))
        week = [("A", "B")] * len(DIAS)
        self.assertFalse(evaluar_semana(e, week).factible)

    def test_prioridad_fitness(self):
        e = ESCENARIOS["A"]
        valida = [("A", "B"), ("C", "D"), ("A", "E"), ("B", "F"),
                  ("C", "E"), ("D", "F"), ("A", "B")]
        invalida = [("A", "B")] * len(DIAS)
        self.assertTrue(evaluar_semana(e, valida).factible)
        self.assertGreater(evaluar_semana(e, valida).fitness, evaluar_semana(e, invalida).fitness)


class TestSolvers(unittest.TestCase):
    def test_csp_a_y_b(self):
        for clave in ("A", "B"):
            with self.subTest(escenario=clave):
                r = CSP(ESCENARIOS[clave]).resolver()
                self.assertIsNotNone(r["semana"])
                self.assertTrue(r["evaluacion"].factible)

    def test_csp_c(self):
        r = CSP(ESCENARIOS["C"]).resolver()
        self.assertIsNone(r["semana"])
        self.assertTrue(r["agotado"])

    def test_ag_repetible_y_elitista(self):
        def ejecutar():
            return GeneticAlgorithm(ESCENARIOS["A"], poblacion_size=30,
                                    generaciones=20, semilla=42).ejecutar()
        a, b = ejecutar(), ejecutar()
        self.assertEqual(a["fitness"], b["fitness"])
        self.assertEqual(a["semana"], b["semana"])
        self.assertEqual(a["historial"], sorted(a["historial"]))
        self.assertEqual(a["evaluaciones"], 30 * 21)

    def test_ag_genotipo(self):
        ga = GeneticAlgorithm(ESCENARIOS["A"], poblacion_size=30,
                              generaciones=1, semilla=1)
        for individuo in ga.inicializar_poblacion():
            self.assertEqual(len(individuo), len(DIAS))
            self.assertTrue(all(p in ga.dominios[d] for d, p in enumerate(individuo)))


if __name__ == "__main__":
    unittest.main()
