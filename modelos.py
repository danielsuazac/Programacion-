# Módulo: modelos.py
# Propósito: Implementar abstracción, encapsulación, herencia, polimorfismo y validaciones estrictas.

import math
from abc import ABC, abstractmethod
from excepciones import DatoInvalidoError, CalculoInconsistenteError


def validar_texto(valor, nombre_campo, min_len=1):
    if not isinstance(valor, str):
        raise DatoInvalidoError(f"El campo '{nombre_campo}' debe ser texto (str).")
    limpio = valor.strip()
    if len(limpio) < min_len:
        raise DatoInvalidoError(f"El campo '{nombre_campo}' debe tener al menos {min_len} caracteres.")
    return limpio


def validar_numero_finito(valor, nombre_campo, permitir_cero=False, solo_entero=False):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise DatoInvalidoError(f"El campo '{nombre_campo}' debe ser numérico real (no booleano ni texto).")
    if not math.isfinite(valor):
        raise CalculoInconsistenteError(f"El campo '{nombre_campo}' debe ser un número finito (no NaN ni infinito).")
    if solo_entero and not isinstance(valor, int):
        raise DatoInvalidoError(f"El campo '{nombre_campo}' debe ser un número entero.")
    if permitir_cero and valor < 0:
        raise CalculoInconsistenteError(f"El campo '{nombre_campo}' no puede ser negativo.")
    if not permitir_cero and valor <= 0:
        raise CalculoInconsistenteError(f"El campo '{nombre_campo}' debe ser mayor a cero.")
    return valor


class EntidadSistema(ABC):
    def __init__(self, id_entidad):
        self._id = validar_texto(id_entidad, "identificador", min_len=1).upper()

    @property
    def id(self):
        return self._id

    @abstractmethod
    def obtener_resumen(self):
        pass


class Cliente(EntidadSistema):
    def __init__(self, id_cliente, nombre, correo, telefono):
        super().__init__(id_cliente)
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = validar_texto(valor, "nombre", min_len=3)

    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        limpio = validar_texto(valor, "correo", min_len=5).lower()
        partes = limpio.split("@")
        if len(partes) != 2 or not partes[0] or "." not in partes[1] or partes[1].startswith(".") or partes[1].endswith("."):
            raise DatoInvalidoError(f"Formato de correo inválido: '{valor}'.")
        self._correo = limpio

    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        if isinstance(valor, bool) or not isinstance(valor, (str, int)):
            raise DatoInvalidoError("El teléfono debe ingresarse como cadena de dígitos o entero.")
        limpio = str(valor).strip()
        if not limpio.isdigit() or len(limpio) < 7:
            raise DatoInvalidoError(f"Teléfono inválido: '{valor}'. Debe contener al menos 7 dígitos numéricos.")
        self._telefono = limpio

    def obtener_resumen(self):
        return f"Cliente [{self.id}]: {self._nombre} | Email: {self._correo} | Tel: {self._telefono}"


class Servicio(EntidadSistema, ABC):
    def __init__(self, id_servicio, nombre, tarifa_base, disponible=True):
        super().__init__(id_servicio)
        self._nombre = validar_texto(nombre, "nombre del servicio", min_len=3)
        tarifa_valida = validar_numero_finito(tarifa_base, "tarifa_base", permitir_cero=False)
        if not isinstance(disponible, bool):
            raise DatoInvalidoError("El estado de disponibilidad debe ser booleano (True/False).")
        
        self._tarifa_base = float(tarifa_valida)
        self._disponible = disponible

    @property
    def nombre(self):
        return self._nombre

    @property
    def disponible(self):
        return self._disponible

    @disponible.setter
    def disponible(self, estado):
        if not isinstance(estado, bool):
            raise DatoInvalidoError("El estado de disponibilidad debe ser True o False.")
        self._disponible = estado

    @abstractmethod
    def validar_parametros(self, duracion):
        pass

    @abstractmethod
    def calcular_costo(self, duracion, impuesto=0.19, descuento=0.0):
        pass

    def _aplicar_impuestos_y_descuentos(self, subtotal, impuesto, descuento):
        validar_numero_finito(subtotal, "subtotal", permitir_cero=False)
        validar_numero_finito(impuesto, "impuesto", permitir_cero=True)
        validar_numero_finito(descuento, "descuento", permitir_cero=True)

        if not (0.0 <= impuesto <= 1.0):
            raise CalculoInconsistenteError(f"Impuesto fuera de rango (0.0 a 1.0): {impuesto}")
        if not (0.0 <= descuento < 1.0):
            raise CalculoInconsistenteError(f"Descuento fuera de rango (0.0 a <1.0): {descuento}")

        con_descuento = subtotal * (1.0 - descuento)
        total = round(con_descuento * (1.0 + impuesto), 2)
        if not math.isfinite(total) or total <= 0:
            raise CalculoInconsistenteError("El cálculo final arrojó un resultado no finito o menor/igual a cero.")
        return total


class ReservaSala(Servicio):
    def __init__(self, id_servicio, nombre, tarifa_hora, capacidad_personas, disponible=True):
        super().__init__(id_servicio, nombre, tarifa_hora, disponible)
        cap = validar_numero_finito(capacidad_personas, "capacidad_personas", permitir_cero=False, solo_entero=True)
        self._capacidad = cap

    def validar_parametros(self, duracion):
        d = validar_numero_finito(duracion, "duración sala", permitir_cero=False, solo_entero=True)
        if d < 1 or d > 12:
            raise DatoInvalidoError(f"Duración inválida para sala ({d}h). Debe ser entre 1 y 12 horas enteras.")

    def calcular_costo(self, duracion, impuesto=0.19, descuento=0.0):
        self.validar_parametros(duracion)
        subtotal = self._tarifa_base * duracion
        if self._capacidad > 20:
            subtotal *= 1.10
        return self._aplicar_impuestos_y_descuentos(subtotal, impuesto, descuento)

    def obtener_resumen(self):
        estado = "Disponible" if self._disponible else "Ocupada"
        return f"Sala [{self.id}]: {self._nombre} (Cap: {self._capacidad} pers.) - ${self._tarifa_base:,.2f}/h [{estado}]"


class AlquilerEquipo(Servicio):
    def __init__(self, id_servicio, nombre, tarifa_dia, requiere_seguro=True, disponible=True):
        super().__init__(id_servicio, nombre, tarifa_dia, disponible)
        if not isinstance(requiere_seguro, bool):
            raise DatoInvalidoError("El parámetro 'requiere_seguro' debe ser booleano (True/False).")
        self._requiere_seguro = requiere_seguro

    def validar_parametros(self, duracion):
        d = validar_numero_finito(duracion, "duración equipo", permitir_cero=False, solo_entero=True)
        if d < 1 or d > 30:
            raise DatoInvalidoError(f"Duración inválida para equipo ({d} días). Rango permitido: 1 a 30 días.")

    def calcular_costo(self, duracion, impuesto=0.19, descuento=0.0):
        self.validar_parametros(duracion)
        subtotal = self._tarifa_base * duracion
        if self._requiere_seguro:
            subtotal += 15000.0 * duracion
        return self._aplicar_impuestos_y_descuentos(subtotal, impuesto, descuento)

    def obtener_resumen(self):
        estado = "Disponible" if self._disponible else "Alquilado"
        seguro = "Con seguro" if self._requiere_seguro else "Sin seguro"
        return f"Equipo [{self.id}]: {self._nombre} ({seguro}) - ${self._tarifa_base:,.2f}/día [{estado}]"


class AsesoriaEspecializada(Servicio):
    def __init__(self, id_servicio, nombre, tarifa_hora, especialidad, disponible=True):
        super().__init__(id_servicio, nombre, tarifa_hora, disponible)
        self._especialidad = validar_texto(especialidad, "especialidad", min_len=3)

    def validar_parametros(self, duracion):
        d = validar_numero_finito(duracion, "duración asesoría", permitir_cero=False, solo_entero=False)
        if d < 1 or d > 40:
            raise DatoInvalidoError(f"Duración de asesoría inválida ({d}h). Debe estar entre 1 y 40 horas.")

    def calcular_costo(self, duracion, impuesto=0.19, descuento=0.0):
        self.validar_parametros(duracion)
        subtotal = self._tarifa_base * duracion
        return self._aplicar_impuestos_y_descuentos(subtotal, impuesto, descuento)

    def obtener_resumen(self):
        estado = "Disponible" if self._disponible else "No disponible"
        return f"Asesoría [{self.id}]: {self._nombre} ({self._especialidad}) - ${self._tarifa_base:,.2f}/h [{estado}]"
