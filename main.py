# Módulo: main.py
# Propósito: Ejecutar simulación integral validando casos exitosos y rechazo de datos extremos.

import math
from excepciones import ErrorSistemaFJ
from modelos import ReservaSala, AlquilerEquipo, AsesoriaEspecializada
from gestion import SistemaSoftwareFJ


def ejecutar_simulacion():
    print("=================================================================")
    print("   SISTEMA INTEGRAL DE GESTIÓN - SOFTWARE FJ (VERSIÓN VALIDADA)  ")
    print("=================================================================\n")

    sistema = SistemaSoftwareFJ("eventos_software_fj.log")

    print("--- 1. REGISTRO DE CLIENTES Y NORMALIZACIÓN DE IDs ---")
    sistema.registrar_cliente("C-01", "Laura Gómez", "laura.gomez@correo.com", "3104567890")
    sistema.registrar_cliente("C-02", "Carlos Méndez", "cmendez@empresa.co", "3209876543")
    sistema.registrar_cliente(" c-01 ", "Laura con Espacios", "otra@correo.com", "3001112233")
    sistema.registrar_cliente("C-03", None, "correo@valido.com", "3001234567")
    sistema.registrar_cliente("C-04", "Ana", "correo_sin_arroba", "123")

    print("\n--- 2. CREACIÓN DE SERVICIOS Y VALIDACIÓN DE FINITUD/TIPOS ---")
    sala_juntas = ReservaSala("S-01", "Sala Innovación A", 80000, capacidad_personas=25)
    sistema.registrar_servicio(sala_juntas)

    servidor_portatil = AlquilerEquipo("S-02", "Estación Workstation Dell", 120000, requiere_seguro=True)
    sistema.registrar_servicio(servidor_portatil)

    asesoria_seguridad = AsesoriaEspecializada("S-03", "Auditoría Ciberseguridad", 150000, "Seguridad Informática")
    sistema.registrar_servicio(asesoria_seguridad)

    for nombre_prueba, tarifa, cap in [
        ("Sala Infinita", math.inf, 10),
        ("Sala NaN", math.nan, 10),
        ("Sala Booleana", True, 10),
        ("Sala Negativa", -50000, 10)
    ]:
        try:
            servicio_invalido = ReservaSala("S-ERR", nombre_prueba, tarifa, capacidad_personas=cap)
            sistema.registrar_servicio(servicio_invalido)
        except ErrorSistemaFJ as err:
            sistema._registrar_log("ERROR", f"[{err.codigo_error}] Rechazo en creación ({nombre_prueba}): {err}")
            print(f"X Error controlado ({err.codigo_error}) [{nombre_prueba}]: {err}")

    print("\n--- 3. GESTIÓN DE RESERVAS, RANGOS Y DUPLICADOS NORMALIZADOS ---")
    sistema.crear_reserva("R1", "C-01", "S-01", duracion=3)
    sistema.crear_reserva(" r1 ", "C-02", "S-02", duracion=2)
    sistema.crear_reserva("R2", "C-02", "S-02", duracion=4, impuesto=0.19, descuento=0.10)
    sistema.crear_reserva("R3", "C-01", "S-01", duracion=True)
    sistema.crear_reserva("R4", "C-01", "S-01", duracion=2, impuesto=math.inf)
    sistema.crear_reserva("R5", "C-01", "S-01", duracion=2, descuento=1.5)
    sistema.crear_reserva("R6", "C-99", "S-03", duracion=2)

    print("\n--- 4. CICLO DE VIDA DE RESERVAS Y CONTROL DE DISPONIBILIDAD ---")
    sistema.gestionar_estado_reserva("R1", "confirmar")
    sistema.crear_reserva("R7", "C-02", "S-01", duracion=2)
    sistema.gestionar_estado_reserva("R1", "procesar")
    sistema.gestionar_estado_reserva("R1", "cancelar")
    sistema.crear_reserva("R8", "C-02", "S-01", duracion=2, impuesto=0.0, descuento=0.05)

    print("\n=================================================================")
    print(" Simulación finalizada sin interrupciones.")
    print("=================================================================")


if __name__ == "__main__":
    ejecutar_simulacion()
