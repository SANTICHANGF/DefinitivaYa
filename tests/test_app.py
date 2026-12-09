"""Pruebas unitarias de la Calculadora de Notas.

Ejecutar desde la raíz del proyecto:  python3 -m unittest -v
Nota: las pruebas asumen la configuración por defecto (30%-30%-40%, escala 0-5, aprueba con 3.0).
Si cambias CORTES o la escala en src/app.py, ajusta también los valores esperados aquí.
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import app  # noqa: E402


class PruebasConfiguracion(unittest.TestCase):
    def test_porcentajes_suman_100(self):
        app.validar_configuracion()  # no debe lanzar error


class PruebasParsearNota(unittest.TestCase):
    def test_nota_valida(self):
        self.assertEqual(app.parsear_nota("4.5"), 4.5)

    def test_acepta_coma_decimal(self):
        self.assertEqual(app.parsear_nota(" 4,2 "), 4.2)

    def test_acepta_limites(self):
        self.assertEqual(app.parsear_nota("0"), 0.0)
        self.assertEqual(app.parsear_nota("5"), 5.0)

    def test_rechaza_fuera_de_rango(self):
        for texto in ("5.1", "-0.1", "7"):
            with self.assertRaises(ValueError):
                app.parsear_nota(texto)

    def test_rechaza_texto(self):
        for texto in ("abc", "", "4..5"):
            with self.assertRaises(ValueError):
                app.parsear_nota(texto)


class PruebasDefinitiva(unittest.TestCase):
    def test_definitiva_ponderada(self):
        # 4.0*0.3 + 3.5*0.3 + 3.0*0.4 = 3.45
        self.assertEqual(app.calcular_definitiva([4.0, 3.5, 3.0]), 3.45)

    def test_exige_todas_las_notas(self):
        with self.assertRaises(ValueError):
            app.calcular_definitiva([4.0, None, 3.0])

    def test_aprobado_en_el_limite(self):
        self.assertTrue(app.esta_aprobado(app.calcular_definitiva([3.0, 3.0, 3.0])))

    def test_reprobado(self):
        self.assertFalse(app.esta_aprobado(app.calcular_definitiva([2.0, 2.5, 2.9])))

    def test_notas_pendientes(self):
        self.assertEqual(app.notas_pendientes([4.0, None, None]), ["Segundo corte", "Tercer corte"])

    def test_acumulado_parcial(self):
        self.assertAlmostEqual(app.calcular_acumulado([4.0, None, None]), 1.2)


class PruebasNotaMinima(unittest.TestCase):
    def test_nota_minima_normal(self):
        # acumulado 2.25 -> (3.0 - 2.25) / 0.4 = 1.875 -> sube a 1.88
        self.assertEqual(app.calcular_nota_minima([4.0, 3.5, None]), 1.88)

    def test_nota_minima_exacta(self):
        self.assertEqual(app.calcular_nota_minima([3.0, 3.0, None]), 3.0)

    def test_ya_aprobo(self):
        self.assertLessEqual(app.calcular_nota_minima([5.0, 5.0, None]), app.NOTA_MIN)

    def test_imposible_aprobar(self):
        self.assertGreater(app.calcular_nota_minima([1.0, 1.0, None]), app.NOTA_MAX)

    def test_exige_cortes_previos(self):
        with self.assertRaises(ValueError):
            app.calcular_nota_minima([4.0, None, None])

    def test_nota_minima_alcanza_para_aprobar(self):
        notas = [3.7, 2.9, None]
        notas[-1] = app.calcular_nota_minima(notas)
        self.assertTrue(app.esta_aprobado(app.calcular_definitiva(notas)))


class PruebasPersistencia(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = Path(self.carpeta.name) / "datos" / "notas.json"

    def tearDown(self):
        self.carpeta.cleanup()

    def test_guardar_y_cargar(self):
        notas = [4.0, None, 3.5]
        self.assertTrue(app.guardar_notas(notas, self.ruta))
        self.assertEqual(app.cargar_notas(self.ruta), notas)

    def test_archivo_inexistente_devuelve_vacias(self):
        self.assertEqual(app.cargar_notas(self.ruta), [None, None, None])

    def test_json_corrupto_devuelve_vacias(self):
        self.ruta.parent.mkdir(parents=True)
        self.ruta.write_text("{esto no es json", encoding="utf-8")
        self.assertEqual(app.cargar_notas(self.ruta), [None, None, None])

    def test_datos_fuera_de_rango_devuelve_vacias(self):
        app.guardar_notas([9.0, None, None], self.ruta)
        self.assertEqual(app.cargar_notas(self.ruta), [None, None, None])


if __name__ == "__main__":
    unittest.main()
