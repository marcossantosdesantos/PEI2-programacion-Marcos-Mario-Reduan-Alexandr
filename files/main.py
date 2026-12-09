"""
Módulo: main.py
Misión ÍCARO - Punto de entrada de la práctica.

Flujo:
    1. Carga los datos en bruto del enunciado.
    2. Llama a las funciones de cada persona (apartados 1 a 6) y muestra por consola
       cada resultado con su interpretación física.
    3. Lanza el dashboard (Persona 4) con todos los resultados.

Ejecución:  python main.py
"""

import numpy as np
import matplotlib.pyplot as plt

from alexparte1 import my_gauss_seidel, regresion_lineal            # Persona 1: apartados 1 y 2
from marcos import my_interp, my_gradient, my_modulo_v              # Persona 2: apartados 3 y 4
from mario_persona3 import ejecutar_persona_3                       # Persona 3: apartados 5 y 6
from dashboard import crear_dashboard                               # Persona 4: interfaz gráfica


# ==============================================================================
# DATOS EN BRUTO (enunciado)
# ==============================================================================

M_calib = np.array([[1.05, 0.02, -0.01], [0.01, 0.98, 0.03], [-0.02, 0.01, 1.02]])
V_medido = np.array([15.2, -4.5, 98.1])

q_tunel = np.array([500, 1000, 1500, 2000, 2500, 3000])
F_drag_tunel = np.array([12.1, 25.3, 37.8, 51.0, 62.5, 76.2])

altitudes_isa = np.array([0, 500, 1000, 1500, 2000, 2500])
densidades_isa = np.array([1.225, 1.167, 1.112, 1.058, 1.007, 0.957])

t_tel = np.linspace(0, 8, 17)
x_tel = np.array([0, 48, 93, 137, 178, 218, 256, 292, 326, 359, 390, 419, 448, 474, 500, 524, 547])
y_tel = np.array([0, 85, 160, 225, 280, 325, 360, 385, 400, 405, 400, 385, 360, 325, 280, 225, 160])


# ==============================================================================
# CÁLCULO DE TODOS LOS APARTADOS
# ==============================================================================

def calcular_resultados() -> dict:
    """Ejecuta los 6 apartados y devuelve un diccionario con todo lo que necesita el dashboard."""

    # Apartado 1 (Persona 1): M · a = V
    a = my_gauss_seidel(M_calib, V_medido)
    print(f"[Apartado 1] Aceleración inicial a = {np.round(a, 2)} m/s²")
    print(f"  -> Domina la componente vertical (a_z ≈ {a[2] / 9.81:.1f} g), típico del impulso de lanzamiento.\n")

    # Apartado 2 (Persona 1): F_D = (CD·A) · q
    cd_a = float(regresion_lineal(q_tunel, F_drag_tunel))
    print(f"[Apartado 2] CD·A = {cd_a:.5f} m²")
    print(f"  -> Área de resistencia efectiva de unos {cd_a * 1e4:.0f} cm², razonable para una sonda pequeña.\n")

    # Apartado 3 (Persona 2): densidad en el apogeo
    h_apogeo = float(y_tel.max())
    rho_apogeo = float(my_interp(h_apogeo, altitudes_isa, densidades_isa))
    print(f"[Apartado 3] ρ({h_apogeo:.0f} m) = {rho_apogeo:.4f} kg/m³")
    print("  -> Algo menor que a nivel del mar (1.225 kg/m³), como corresponde a la atmósfera estándar.\n")

    # Apartado 4 (Persona 2): velocidades
    vx = my_gradient(x_tel, t_tel)
    vy = my_gradient(y_tel, t_tel)
    v = my_modulo_v(vx, vy)
    print(f"[Apartado 4] |v| inicial = {v[0]:.1f} m/s, |v| máxima = {v.max():.1f} m/s")
    print("  -> Velocidades subsónicas; v_y cambia de signo en el apogeo, como en un tiro parabólico.\n")

    # Apartados 5 y 6 (Persona 3): ya imprime sus propios resultados e interpretaciones
    res_p3 = ejecutar_persona_3(t_tel, v, cd_a, rho_apogeo)

    return {
        "a": a,
        "cd_a": cd_a,
        "q_tunel": q_tunel, "F_drag_tunel": F_drag_tunel,
        "altitudes_isa": altitudes_isa, "densidades_isa": densidades_isa,
        "h_apogeo": h_apogeo, "rho_apogeo": rho_apogeo,
        "t": t_tel, "x": x_tel, "y": y_tel,
        "vx": vx, "vy": vy, "v": v,
        "apartado_5": res_p3["apartado_5"],
        "apartado_6": res_p3["apartado_6"],
    }


# ==============================================================================
# PROGRAMA PRINCIPAL
# ==============================================================================

if __name__ == "__main__":
    resultados = calcular_resultados()
    fig, widgets = crear_dashboard(resultados)  # `widgets` debe seguir referenciado mientras la ventana esté abierta
    plt.show()
