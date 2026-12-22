"""
Pruebas automáticas de AudioTexto. No abren la ventana, no usan internet ni reproducen audio.

Ejecutar:  python -m unittest -v
"""
import unittest
from unittest import mock

import audio_lector as al


def voz_falsa(id_, nombre, idioma, genero):
    voz = mock.Mock(id=id_, languages=[idioma], gender=genero)
    voz.name = nombre
    return voz


VOCES = [
    voz_falsa("david", "Microsoft David Desktop - English (United States)", "en-US", "Male"),
    voz_falsa("zira", "Microsoft Zira Desktop - English (United States)", "en-US", "Female"),
    voz_falsa("raul", "Microsoft Raul - Spanish (Mexico)", "es-MX", "Male"),
    voz_falsa("sabina", "Microsoft Sabina - Spanish (Mexico)", "es-MX", "Female"),
]


def app_sin_ventana():
    """Carga las voces simuladas sin crear la interfaz."""
    app = mock.MagicMock()
    app.voces_dict, app.voces_info = {}, {}
    motor = mock.Mock()
    motor.getProperty.return_value = VOCES
    with mock.patch.object(al.pyttsx3, "init", return_value=motor), \
         mock.patch.object(al, "voces_onecore", return_value=[]):
        al.AudioTextoApp.cargar_voces(app)
    return app


class PruebasDeTexto(unittest.TestCase):
    def test_palabra_completa_aunque_la_posicion_venga_desfasada(self):
        for posicion in (0, 1, 4):
            self.assertEqual(al.limites_palabra("Hola mundo", posicion), (0, 4))

    def test_quita_enlaces(self):
        texto = al.PATRON_URL.sub("", "Visita www.ejemplo.com o https://ejemplo.org hoy")
        self.assertNotIn("ejemplo", texto)

    def test_fragmentos_cubren_todo_el_texto(self):
        texto = "Esta es una oración de prueba. " * 200
        fragmentos = al.dividir_en_fragmentos(texto, 0)
        self.assertEqual("".join(texto[a:b] for a, b in fragmentos), texto)
        self.assertLessEqual(fragmentos[0][1] - fragmentos[0][0], 300)

    def test_ubica_palabras_repetidas_en_orden(self):
        marcas = al.ubicar_palabras("la casa, la mesa", 0, 16, [(0, "la"), (500, "la")])
        self.assertEqual([posicion for _, posicion, _ in marcas], [0, 9])

    def test_velocidad_en_porcentaje(self):
        self.assertEqual(al.velocidad_a_porcentaje(160), "+0%")
        self.assertEqual(al.velocidad_a_porcentaje(80), "-50%")
        self.assertEqual(al.velocidad_a_porcentaje(240), "+50%")


class PruebasDeVoces(unittest.TestCase):
    def test_nombres_espanol_primero_y_femeninas_primero(self):
        self.assertEqual(list(app_sin_ventana().voces_dict), [
            "Español (México) – Sabina",
            "Español (México) – Raul",
            "Inglés (EE. UU.) – Zira",
            "Inglés (EE. UU.) – David",
        ])

    def test_voz_inicial_es_la_femenina_en_espanol(self):
        app_sin_ventana().combo_voces.set.assert_called_with("Español (México) – Sabina")

    def test_respaldo_conserva_genero_e_idioma(self):
        app = app_sin_ventana()
        esperados = ["sabina", "raul", "zira", "david"]
        for (nombre, voz, genero, idioma), esperado in zip(al.VOCES_EN_LINEA, esperados):
            voz_id = al.PREFIJO_EN_LINEA + voz
            app.voces_dict[nombre] = voz_id
            app.voces_info[nombre] = (genero, idioma)
            self.assertEqual(al.AudioTextoApp._voz_de_respaldo(app, voz_id)[1], esperado)


if __name__ == "__main__":
    unittest.main()
