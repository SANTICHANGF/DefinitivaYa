#!/usr/bin/env python3
"""Calculadora de Notas Universitarias - Mi Primer Kit Open Source.

Registra las notas de los cortes, calcula la definitiva ponderada, indica si
el estudiante aprueba y calcula la nota mínima necesaria en el último corte.
Las notas se guardan en data/notas.json para no perderlas al cerrar.

Proyecto pensado para ser adaptado: para cambiar la cantidad de cortes,
sus porcentajes, la escala o la nota aprobatoria, edita SOLO la sección
CONFIGURACIÓN que aparece abajo.
"""

import json
import math
from pathlib import Path

# ============================================================
# CONFIGURACIÓN (modifica aquí para adaptar el programa)
# ============================================================
CORTES = [
    ("Primer corte", 0.30),
    ("Segundo corte", 0.30),
    ("Tercer corte", 0.40),
]
NOTA_MIN = 0.0
NOTA_MAX = 5.0
NOTA_APROBATORIA = 3.0
RUTA_DATOS = Path(__file__).resolve().parent.parent / "data" / "notas.json"
# ============================================================


def validar_configuracion():
    """Verifica que los porcentajes de los cortes sumen 100%."""
    total = sum(peso for _, peso in CORTES)
    if abs(total - 1.0) > 1e-9:
        raise ValueError(f"Los porcentajes deben sumar 100% (suman {total * 100:.0f}%).")


# ============================================================
# LÓGICA PURA (sin input/print: fácil de probar y reutilizar)
# ============================================================

def parsear_nota(texto):
    """Convierte texto a nota válida. Lanza ValueError si no es número o está fuera de rango."""
    try:
        nota = float(texto.strip().replace(",", "."))
    except ValueError:
        raise ValueError("escribe un número (ej. 3.5).") from None
    if not NOTA_MIN <= nota <= NOTA_MAX:
        raise ValueError(f"la nota debe estar entre {NOTA_MIN} y {NOTA_MAX}.")
    return nota


def notas_pendientes(notas):
    """Devuelve los nombres de los cortes que aún no tienen nota."""
    return [nombre for (nombre, _), nota in zip(CORTES, notas) if nota is None]


def calcular_acumulado(notas):
    """Suma ponderada de las notas ya registradas (ignora las pendientes)."""
    return sum(peso * nota for (_, peso), nota in zip(CORTES, notas) if nota is not None)


def calcular_definitiva(notas):
    """Nota definitiva ponderada, redondeada a 2 decimales. Exige todas las notas."""
    pendientes = notas_pendientes(notas)
    if pendientes:
        raise ValueError("Faltan notas: " + ", ".join(pendientes) + ".")
    return round(calcular_acumulado(notas), 2)


def esta_aprobado(definitiva):
    """True si la definitiva alcanza la nota aprobatoria."""
    return definitiva >= NOTA_APROBATORIA


def calcular_nota_minima(notas):
    """Nota necesaria en el último corte para llegar a la nota aprobatoria.

    Usa solo las notas de los cortes anteriores. El resultado se redondea
    hacia arriba a 2 decimales y puede ser <= NOTA_MIN (ya aprobó) o
    > NOTA_MAX (no alcanza a aprobar).
    """
    previas = notas[:-1]
    if any(nota is None for nota in previas):
        raise ValueError("Primero ingresa las notas de los cortes anteriores.")
    acumulado_previo = sum(peso * nota for (_, peso), nota in zip(CORTES[:-1], previas))
    peso_ultimo = CORTES[-1][1]
    necesaria = (NOTA_APROBATORIA - acumulado_previo) / peso_ultimo
    return math.ceil(necesaria * 100 - 1e-9) / 100


# ============================================================
# PERSISTENCIA (archivo JSON local)
# ============================================================

def cargar_notas(ruta=None):
    """Lee las notas guardadas. Si el archivo no existe o es inválido, devuelve notas vacías."""
    ruta = Path(ruta) if ruta else RUTA_DATOS
    vacias = [None] * len(CORTES)
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return vacias
    if not isinstance(datos, list) or len(datos) != len(CORTES):
        return vacias
    for nota in datos:
        if nota is None:
            continue
        if isinstance(nota, bool) or not isinstance(nota, (int, float)):
            return vacias
        if not NOTA_MIN <= nota <= NOTA_MAX:
            return vacias
    return datos


def guardar_notas(notas, ruta=None):
    """Guarda las notas en JSON. Devuelve True si se pudo guardar."""
    ruta = Path(ruta) if ruta else RUTA_DATOS
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(notas, indent=2), encoding="utf-8")
        return True
    except OSError:
        return False


# ============================================================
# INTERFAZ DE CONSOLA
# ============================================================

def leer_nota(mensaje):
    """Pide una nota hasta que sea válida; nunca cierra el programa por error de entrada."""
    while True:
        try:
            return parsear_nota(input(mensaje))
        except ValueError as error:
            print(f"  [!] Entrada inválida: {error}")


def mostrar_menu():
    """Imprime las opciones disponibles."""
    print("\n=== CALCULADORA DE NOTAS ===")
    print("1. Ingresar / actualizar nota de un corte")
    print("2. Ver notas registradas")
    print("3. Ver definitiva y si apruebo")
    print("4. Calcular nota mínima en el último corte")
    print("5. Borrar todas las notas")
    print("0. Salir")


def ingresar_nota(notas):
    """Registra la nota de un corte en la lista `notas` (None = pendiente)."""
    for i, (nombre, peso) in enumerate(CORTES, start=1):
        print(f"  {i}. {nombre} ({peso * 100:.0f}%)")
    try:
        indice = int(input("¿Qué corte deseas ingresar?: ")) - 1
        if not 0 <= indice < len(CORTES):
            raise ValueError
    except ValueError:
        print(f"  [!] Elige un número entre 1 y {len(CORTES)}.")
        return
    notas[indice] = leer_nota(f"Nota de '{CORTES[indice][0]}': ")
    if guardar_notas(notas):
        print("  [OK] Nota registrada y guardada.")
    else:
        print("  [OK] Nota registrada (no se pudo guardar en disco).")


def ver_notas(notas):
    """Muestra las notas registradas; 'pendiente' si falta alguna."""
    print("\n--- Notas registradas ---")
    for (nombre, peso), nota in zip(CORTES, notas):
        valor = f"{nota:.2f}" if nota is not None else "pendiente"
        print(f"{nombre} ({peso * 100:.0f}%): {valor}")


def mostrar_resultado(notas):
    """Muestra la definitiva y si el estudiante aprueba o reprueba."""
    print("\n--- Resultado ---")
    print(f"Puntos acumulados: {calcular_acumulado(notas):.2f} de {NOTA_MAX}")
    pendientes = notas_pendientes(notas)
    if pendientes:
        print("Aún no hay definitiva. Faltan: " + ", ".join(pendientes) + ".")
        return
    definitiva = calcular_definitiva(notas)
    estado = "APRUEBA" if esta_aprobado(definitiva) else "REPRUEBA"
    print(f"Nota definitiva: {definitiva:.2f}")
    print(f"Resultado: {estado} (mínimo {NOTA_APROBATORIA})")


def mostrar_nota_minima(notas):
    """Explica qué nota se necesita en el último corte para aprobar."""
    try:
        necesaria = calcular_nota_minima(notas)
    except ValueError as error:
        print(f"  [!] {error}")
        return
    ultimo = CORTES[-1][0]
    print("\n--- Nota mínima ---")
    if necesaria <= NOTA_MIN:
        print(f"Ya aseguraste la aprobación: con cualquier nota en '{ultimo}' llegas a {NOTA_APROBATORIA}.")
    elif necesaria > NOTA_MAX:
        print(f"Con tus notas actuales no alcanzas {NOTA_APROBATORIA}: "
              f"necesitarías {necesaria:.2f} en '{ultimo}' (máximo {NOTA_MAX}).")
    else:
        print(f"Necesitas al menos {necesaria:.2f} en '{ultimo}' para aprobar.")


def borrar_notas(notas):
    """Pide confirmación y deja todas las notas como pendientes."""
    if input("¿Seguro que quieres borrar todas las notas? (s/n): ").strip().lower() == "s":
        for i in range(len(notas)):
            notas[i] = None
        guardar_notas(notas)
        print("  [OK] Notas borradas.")
    else:
        print("  Operación cancelada.")


def main():
    """Bucle principal del menú interactivo."""
    validar_configuracion()
    notas = cargar_notas()
    if any(nota is not None for nota in notas):
        print("Se cargaron las notas guardadas de tu sesión anterior.")
    acciones = {
        "1": ingresar_nota,
        "2": ver_notas,
        "3": mostrar_resultado,
        "4": mostrar_nota_minima,
        "5": borrar_notas,
    }
    while True:
        mostrar_menu()
        opcion = input("Elige una opción: ").strip()
        if opcion == "0":
            print("¡Hasta pronto!")
            break
        accion = acciones.get(opcion)
        if accion:
            accion(notas)
        else:
            print("  [!] Opción no válida. Intenta de nuevo.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma finalizado por el usuario.")
