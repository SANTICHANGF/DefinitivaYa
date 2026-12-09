![Banner del proyecto](img/banner.png)

# Calculadora de Notas Universitarias

Aplicación de consola en Python para registrar las notas de tus cortes, calcular la definitiva, saber si apruebas y cuánto necesitas sacar en el último corte.

![Licencia](https://img.shields.io/badge/Licencia-MIT-blue) ![Python](https://img.shields.io/badge/Python-3.x-green)

## Funcionalidades

- Registrar la nota de cada corte (30 %, 30 % y 40 %) con valores entre 0.0 y 5.0.
- Guardar las notas localmente en `data/notas.json`.
- Calcular la nota definitiva ponderada y ver si apruebas (mínimo 3.0).
- Calcular la nota mínima necesaria en el tercer corte para aprobar.
- Validar los valores ingresados: letras, notas fuera de rango y opciones inválidas no cierran el programa.

## Demo

![Captura de la aplicación](img/demo.png)

## Instalación y uso

1. Clona el repositorio:
   ```bash
   git clone https://github.com/{{USUARIO_1}}/mi-kit-opensource.git
   ```
2. Entra a la carpeta del proyecto:
   ```bash
   cd mi-kit-opensource
   ```
3. Ejecuta la aplicación con Python 3:
   ```bash
   python3 src/app.py
   ```

No necesita instalar paquetes externos. Los datos se guardan en tu computador y no se envían a internet.

## Herramientas utilizadas

Todo el proyecto se construyó con software libre y de código abierto:

- Python 3
- Git y GitHub
- Linux (Ubuntu)
- Visual Studio Code
- GIMP (banner y capturas)
- LibreOffice Writer (ficha de entrega)

## Cómo contribuir

Las sugerencias y mejoras son bienvenidas. Abre un Issue para reportar un problema o proponer una idea. Para aportar código:

1. Haz un **Fork** del repositorio.
2. Crea una rama (`git checkout -b mejora/nueva-funcion`).
3. Realiza cambios pequeños y haz commits claros siguiendo [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/) (`feat:`, `fix:`, `docs:`, `test:`).
4. Verifica que las pruebas pasen (no requieren instalar nada):
   ```bash
   python3 -m unittest -v
   ```
5. Sube tu rama (`git push origin mejora/nueva-funcion`) y envía un **Pull Request** con una descripción clara.

### Cómo adaptar el proyecto

Todo lo que cambia entre universidades está en la sección `CONFIGURACIÓN` al inicio de `src/app.py`; no necesitas tocar la lógica. Por ejemplo, para 4 cortes de 25 % y una escala de 0 a 100 con aprobación en 60:

```python
CORTES = [
    ("Primer corte", 0.25),
    ("Segundo corte", 0.25),
    ("Tercer corte", 0.25),
    ("Cuarto corte", 0.25),
]
NOTA_MIN = 0.0
NOTA_MAX = 100.0
NOTA_APROBATORIA = 60.0
```

El programa comprueba al iniciar que los porcentajes sumen 100 %. Si cambias la configuración, ajusta también los valores esperados en `tests/test_app.py`.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta el archivo `LICENSE`.

Elegimos MIT porque es una licencia permisiva: cualquier persona puede usar, copiar, modificar, publicar, distribuir e incluso vender el software, y solo debe conservar el aviso de copyright y el texto de la licencia. El software se entrega sin garantía. A diferencia de la GPLv3 (copyleft), no obliga a que las versiones derivadas usen la misma licencia, lo que facilita que otros estudiantes adapten el proyecto sin barreras legales.

## Autores

- {Erick Santiago Gonzalez Gutierrez} — [@{SANTICHANGF}](https://github.com/SANTICHANGF)

Proyecto para la asignatura Software de Código Abierto, Ingeniería de Software (4.º semestre), IUDC.
