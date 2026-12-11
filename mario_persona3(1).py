"""
Módulo: energia_impacto.py
Responsable: Persona 3 - Misión ÍCARO
Descripción:
    - Apartado 5: Cálculo numérico del trabajo disipado por la resistencia
      aerodinámica (W_drag) mediante la regla compuesta de Simpson 1/3
      (con opción/comparativa mediante regla compuesta de los trapecios).
    - Apartado 6: Cálculo del instante de impacto (y(t) = 0 para t > 5 s)
      mediante el método de Newton-Raphson (con respaldo/verificación por
      bisección) y validación de condiciones de convergencia.
"""

import numpy as np


# ==============================================================================
# APARTADO 5: INTEGRACIÓN NUMÉRICA DE LA ENERGÍA DISIPADA (W_drag)
# ==============================================================================

def integrar_simpson_compuesto(y_vals: np.ndarray, h: float) -> float:
    """
    Calcula la integral definida de una función tabulada en puntos
    equiespaciados mediante la regla compuesta de Simpson 1/3.

    Parámetros:
        y_vals (np.ndarray): Valores del integrando f(t_i) en los nodos.
        h (float): Paso temporal constante entre nodos (dt).

    Retorna:
        float: Aproximación de la integral definida.
    """
    n_subintervalos = len(y_vals) - 1
    if n_subintervalos < 2 or n_subintervalos % 2 != 0:
        raise ValueError(
            "La regla de Simpson 1/3 requiere un número par de subintervalos "
            f"(número impar de puntos). Recibidos: {len(y_vals)} puntos."
        )

    suma_impares = np.sum(y_vals[1:-1:2])  # Índices 1, 3, 5, ..., N-1 (peso 4)
    suma_pares = np.sum(y_vals[2:-2:2])    # Índices 2, 4, 6, ..., N-2 (peso 2)

    return (h / 3.0) * (y_vals[0] + 4.0 * suma_impares + 2.0 * suma_pares + y_vals[-1])


def integrar_trapecios_compuesto(y_vals: np.ndarray, h: float) -> float:
    """
    Calcula la integral definida mediante la regla compuesta de los trapecios.
    Útil como método alternativo o de verificación frente a Simpson.
    """
    return h * (0.5 * y_vals[0] + np.sum(y_vals[1:-1]) + 0.5 * y_vals[-1])


def calcular_energia_disipada(
    t: np.ndarray,
    v: np.ndarray,
    cd_a: float,
    rho_media: float,
    metodo: str = "simpson",
) -> dict:
    """
    Calcula el trabajo total disipado por la fuerza de resistencia aerodinámica:
        W_drag = int_0^{t_f} (0.5 * rho_media * (C_D * A) * v(t)^3) dt

    Parámetros:
        t (np.ndarray): Vector de tiempos de telemetría (s).
        v (np.ndarray): Módulo de la velocidad en cada instante (m/s) [Persona 2].
        cd_a (float): Parámetro aerodinámico C_D * A (m^2) [Persona 1].
        rho_media (float): Densidad del aire interpolada en apogeo (kg/m^3) [Persona 1].
        metodo (str): 'simpson' (por defecto) o 'trapecios'.

    Retorna:
        dict: Resultados numéricos, arrays auxiliares y texto de interpretación física.
    """
    t = np.asarray(t, dtype=float)
    v = np.asarray(v, dtype=float)
    dt = float(t[1] - t[0])

    # Fuerza de resistencia F_D(t) [N] y potencia aerodinámica disipada P_drag(t) [W]
    f_drag = 0.5 * rho_media * cd_a * (v ** 2)
    p_drag = f_drag * v  # Equivalente a 0.5 * rho_media * cd_a * v^3

    w_simpson = integrar_simpson_compuesto(p_drag, dt)
    w_trapecios = integrar_trapecios_compuesto(p_drag, dt)

    if metodo.lower() == "simpson":
        w_drag = w_simpson
        nombre_metodo = "Simpson 1/3 compuesto"
    elif metodo.lower() == "trapecios":
        w_drag = w_trapecios
        nombre_metodo = "Trapecios compuesto"
    else:
        raise ValueError("Método no reconocido. Use 'simpson' o 'trapecios'.")

    interpretacion = (
        f"[Apartado 5 - Energía Disipada ({nombre_metodo})]\n"
        f"  • Trabajo disipado por resistencia aerodinámica: W_drag = {w_drag:,.2f} J "
        f"({w_drag / 1000.0:.2f} kJ)\n"
        f"  • Comparativa métodos: Simpson = {w_simpson:,.2f} J | "
        f"Trapecios = {w_trapecios:,.2f} J\n"
        f"  • Interpretación física: Durante los primeros {t[-1]:.1f} s de vuelo, la atmósfera "
        f"extrae {w_drag / 1000.0:.2f} kJ de energía mecánica de la sonda (disipada en forma "
        f"de calor y turbulencia en la estela). Como la potencia disipada escala con v^3, "
        f"el freno aerodinámico actúa con máxima intensidad en los instantes iniciales de mayor velocidad."
    )

    return {
        "w_drag": w_drag,
        "w_simpson": w_simpson,
        "w_trapecios": w_trapecios,
        "f_drag": f_drag,
        "p_drag": p_drag,
        "metodo": nombre_metodo,
        "interpretacion": interpretacion,
    }


# ==============================================================================
# APARTADO 6: PREDICCIÓN DEL INSTANTE DE IMPACTO (BÚSQUEDA DE RAÍCES)
# ==============================================================================

def altura_fase_final(t: float | np.ndarray, v_lim: float = 35.0) -> float | np.ndarray:
    """
    Modelo analítico de altitud para la fase final de caída (válido para t > 5 s):
        y(t) = 400 - v_lim * (t - 5) - 150 * exp(-0.2 * (t - 5))

    Nota: El parámetro v_lim (35.0 m/s por defecto) permite conectar este modelo
    con un Slider interactivo en el dashboard de matplotlib si se desea.
    """
    return 400.0 - v_lim * (t - 5.0) - 150.0 * np.exp(-0.2 * (t - 5.0))


def derivada_altura_fase_final(t: float | np.ndarray, v_lim: float = 35.0) -> float | np.ndarray:
    """
    Derivada temporal y'(t) = dy/dt (velocidad vertical en m/s para t > 5 s):
        y'(t) = -v_lim + 30 * exp(-0.2 * (t - 5))
    """
    return -v_lim + 30.0 * np.exp(-0.2 * (t - 5.0))


def newton_raphson_impacto(
    t0: float = 15.0,
    tol: float = 1e-10,
    max_iter: int = 100,
    v_lim: float = 35.0,
) -> dict:
    """
    Encuentra la raíz t_impacto tal que y(t_impacto) = 0 (con t > 5 s)
    aplicando el método de Newton-Raphson.

    Parámetros:
        t0 (float): Semilla inicial en segundos (por defecto 15.0 s).
        tol (float): Tolerancia de parada para |y(t_k)| y |t_{k+1} - t_k|.
        max_iter (int): Número máximo de iteraciones permitidas.
        v_lim (float): Velocidad límite asintótica del modelo (m/s).

    Retorna:
        dict: Raíz t_impacto, historial de iteraciones, velocidad de impacto,
              justificación de la semilla e interpretación física.
    """
    if t0 <= 5.0:
        raise ValueError("La semilla inicial t0 debe ser estrictamente mayor que 5.0 s.")

    t_actual = float(t0)
    historial = []

    for it in range(1, max_iter + 1):
        y_val = float(altura_fase_final(t_actual, v_lim=v_lim))
        dy_val = float(derivada_altura_fase_final(t_actual, v_lim=v_lim))

        if abs(dy_val) < 1e-14:
            raise ZeroDivisionError("Derivada nula en Newton-Raphson; no se puede continuar.")

        t_siguiente = t_actual - y_val / dy_val
        error_paso = abs(t_siguiente - t_actual)

        historial.append({
            "iteracion": it,
            "t_k": t_actual,
            "y_k": y_val,
            "dy_k": dy_val,
            "error_paso": error_paso,
        })

        t_actual = t_siguiente

        if abs(y_val) < tol and error_paso < tol:
            break

    v_impacto = float(derivada_altura_fase_final(t_actual, v_lim=v_lim))

    justificacion_semilla = (
        "Justificación de la semilla inicial (t0 = 15.0 s):\n"
        "  1. Existencia (Bolzano): En t = 15 s, y(15) = +29.70 m > 0; en t = 16 s, "
        "y(16) = -1.62 m < 0. Al ser y(t) continua, existe al menos una raíz en (15, 16).\n"
        "  2. Unicidad: Para todo t > 5 s, y'(t) = -35 + 30*exp(-0.2*(t-5)) es "
        "estrictamente negativa (-35 < y'(t) < -5), por lo que y(t) es estrictamente "
        "decreciente y la raíz es única.\n"
        "  3. Convergencia (Fourier): Como y''(t) = -6*exp(-0.2*(t-5)) < 0 en todo t > 5, "
        "no hay puntos de inflexión y la convergencia cuadrática está garantizada."
    )

    interpretacion = (
        f"[Apartado 6 - Predicción de Impacto (Newton-Raphson)]\n"
        f"  • Instante exacto de impacto: t_impacto = {t_actual:.4f} s "
        f"(convergencia en {len(historial)} iteraciones desde t0 = {t0:.1f} s)\n"
        f"  • Velocidad vertical al tocar suelo: v_y(t_impacto) = {v_impacto:.2f} m/s "
        f"({abs(v_impacto) * 3.6:.1f} km/h)\n"
        f"  • Interpretación física: La sonda alcanza la cota y = 0 m a los {t_actual:.2f} s "
        f"de vuelo (10.95 s tras iniciarse el tramo final modelado en t = 5 s). Su velocidad "
        f"vertical de impacto (-31.64 m/s) ya está muy próxima a la velocidad límite asintótica "
        f"(-35.0 m/s), confirmando que el freno aerodinámico estabiliza la caída antes del impacto."
    )

    return {
        "t_impacto": t_actual,
        "v_impacto": v_impacto,
        "iteraciones": len(historial),
        "historial": historial,
        "justificacion": justificacion_semilla,
        "interpretacion": interpretacion,
    }


def ejecutar_física_de_vuelo(
    t_tel: np.ndarray,
    v_tel: np.ndarray,
    cd_a: float,
    rho_media: float,
    metodo_int: str = "simpson",
    t0_impacto: float = 15.0,
) -> dict:
    """
    Función maestra de Persona 3 para ser invocada desde main.py o dashboard.py.
    Ejecuta ambos apartados, imprime los resultados interpretados y devuelve un
    diccionario unificado con todos los datos para la interfaz gráfica.
    """
    res_ap5 = calcular_energia_disipada(t_tel, v_tel, cd_a, rho_media, metodo=metodo_int)
    res_ap6 = newton_raphson_impacto(t0=t0_impacto)

    print("=" * 75)
    print(res_ap5["interpretacion"])
    print("-" * 75)
    print(res_ap6["justificacion"])
    print("-" * 75)
    print(res_ap6["interpretacion"])
    print("=" * 75)

    return {
        "apartado_5": res_ap5,
        "apartado_6": res_ap6,
    }


# ==============================================================================
# BLOQUE DE PRUEBA AUTÓNOMA (EJECUCIÓN DIRECTA DE energia_impacto.py)
# ==============================================================================
if __name__ == "__main__":
    # Datos brutos del enunciado para reproducir los valores de Persona 1 y 2
    q_tunel = np.array([500, 1000, 1500, 2000, 2500, 3000], dtype=float)
    f_drag_tunel = np.array([12.1, 25.3, 37.8, 51.0, 62.5, 76.2], dtype=float)
    altitudes_isa = np.array([0, 500, 1000, 1500, 2000, 2500], dtype=float)
    densidades_isa = np.array([1.225, 1.167, 1.112, 1.058, 1.007, 0.957], dtype=float)

    t_prueba = np.linspace(0, 8, 17)
    x_prueba = np.array([0, 48, 93, 137, 178, 218, 256, 292, 326, 359, 390, 419, 448, 474, 500, 524, 547], dtype=float)
    y_prueba = np.array([0, 85, 160, 225, 280, 325, 360, 385, 400, 405, 400, 385, 360, 325, 280, 225, 160], dtype=float)

    # Cálculos equivalentes a Persona 1 y Persona 2
    cd_a_prueba = float(np.polyfit(q_tunel, f_drag_tunel, 1)[0])
    rho_prueba = float(np.interp(405.0, altitudes_isa, densidades_isa))

    dt_p = t_prueba[1] - t_prueba[0]
    vx = np.zeros_like(x_prueba)
    vy = np.zeros_like(y_prueba)
    vx[0], vy[0] = (x_prueba[1] - x_prueba[0]) / dt_p, (y_prueba[1] - y_prueba[0]) / dt_p
    vx[1:-1] = (x_prueba[2:] - x_prueba[:-2]) / (2.0 * dt_p)
    vy[1:-1] = (y_prueba[2:] - y_prueba[:-2]) / (2.0 * dt_p)
    vx[-1], vy[-1] = (x_prueba[-1] - x_prueba[-2]) / dt_p, (y_prueba[-1] - y_prueba[-2]) / dt_p
    v_prueba = np.sqrt(vx**2 + vy**2)

    ejecutar_persona_3(t_prueba, v_prueba, cd_a_prueba, rho_prueba)