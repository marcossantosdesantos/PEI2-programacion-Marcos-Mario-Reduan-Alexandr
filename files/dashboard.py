"""
Módulo: dashboard.py
Responsable: Persona 4 - Misión ÍCARO
Descripción:
    Ventana única de matplotlib que reúne los 6 apartados de la práctica.
    Elementos de la interfaz (todos de matplotlib.widgets):
      - RadioButtons : selector de vista (apartados 1 a 6).
      - Slider       : velocidad límite v_lim del modelo de caída (solo en la vista 6);
                       al moverlo se recalcula el impacto con Newton-Raphson en tiempo real.
      - ax.text      : panel inferior con el resultado numérico y su interpretación física.

    Este módulo NO calcula nada de los apartados 1-5 (eso lo hacen los módulos de
    las personas 1, 2 y 3): solo dibuja los resultados que recibe en el diccionario `res`
    que prepara main.py. Lo único que recalcula es el apartado 6 al mover el Slider.
"""

import textwrap

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import RadioButtons, Slider

from mario_persona3 import altura_fase_final, newton_raphson_impacto  # Persona 3

G = 9.81  # m/s^2, solo para expresar aceleraciones en "g"

# Nombres que aparecen en el menú de RadioButtons (el orden es el de los apartados)
VISTAS = [
    "1. Calibración",
    "2. Regresión (CD·A)",
    "3. Atmósfera (ρ)",
    "4. Cinemática",
    "5. Energía disipada",
    "6. Impacto",
]


# ==============================================================================
# UTILIDAD: formato del texto del panel inferior
# ==============================================================================

def _formatear_texto(resultado: str, interpretacion: str) -> str:
    """Une el resultado numérico con su interpretación (ajustando el ancho de línea)."""
    return resultado + "\n\n" + textwrap.fill(interpretacion, width=130)


# ==============================================================================
# UNA FUNCIÓN POR VISTA: dibuja en `ax` y devuelve el texto para el panel inferior
# ==============================================================================

def vista_calibracion(ax, res) -> str:
    """Apartado 1: aceleración inicial a = M^-1 · V."""
    a = res["a"]
    barras = ax.bar(["$a_x$", "$a_y$", "$a_z$"], a,
                    color=["tab:blue", "tab:orange", "tab:green"])
    ax.bar_label(barras, fmt="%.2f")
    ax.axhline(0, color="k", linewidth=0.8)
    ax.set_ylabel("Aceleración (m/s²)")
    ax.set_title("Apartado 1 - Calibración del acelerómetro triaxial")

    resultado = (f"Aceleración inicial:  a = [{a[0]:.2f}, {a[1]:.2f}, {a[2]:.2f}] m/s²"
                 f"   (|a| = {np.linalg.norm(a):.2f} m/s²)")
    interpretacion = (
        f"Interpretación física: la aceleración es casi toda vertical "
        f"(a_z ≈ {a[2]:.1f} m/s² ≈ {a[2] / G:.1f} g), lo esperable en el impulso de un lanzamiento. "
        f"Las componentes laterales son mucho menores porque el acoplamiento entre ejes de la matriz es solo de unos pocos %."
    )
    return _formatear_texto(resultado, interpretacion)


def vista_regresion(ax, res) -> str:
    """Apartado 2: ajuste F_D = (CD·A)·q con los datos del túnel de viento."""
    q, f, cd_a = res["q_tunel"], res["F_drag_tunel"], res["cd_a"]
    q_fit = np.linspace(0, q.max() * 1.05, 50)

    ax.scatter(q, f, color="tab:red", label="Ensayos en túnel de viento", zorder=3)
    ax.plot(q_fit, cd_a * q_fit, "b-", label=f"Ajuste: $F_D$ = {cd_a:.5f}·q")
    ax.set_xlabel("Presión dinámica q (Pa)")
    ax.set_ylabel("Fuerza de resistencia $F_D$ (N)")
    ax.set_title("Apartado 2 - Regresión lineal por el origen")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.3)

    diametro_cm = 100 * np.sqrt(4 * cd_a / np.pi)  # diámetro si CD = 1
    resultado = f"Parámetro aerodinámico:  CD·A = {cd_a:.5f} m²"
    interpretacion = (
        f"Interpretación física: CD·A = {cd_a * 1e4:.0f} cm². Si CD ≈ 1, la sección de la sonda sería de unos "
        f"{diametro_cm:.0f} cm de diámetro, un tamaño razonable. La recta pasa por el origen porque sin "
        f"presión dinámica no hay resistencia."
    )
    return _formatear_texto(resultado, interpretacion)


def vista_atmosfera(ax, res) -> str:
    """Apartado 3: densidad del aire en el apogeo por interpolación lineal."""
    h, rho = res["altitudes_isa"], res["densidades_isa"]
    h_apogeo, rho_apogeo = res["h_apogeo"], res["rho_apogeo"]

    ax.plot(h, rho, "o-", label="Tabla ISA")
    ax.plot(h_apogeo, rho_apogeo, "ro", markersize=10, label="Valor interpolado")
    ax.annotate(f"  {rho_apogeo:.4f} kg/m³", (h_apogeo, rho_apogeo),
                textcoords="offset points", xytext=(10, 10), color="red")
    ax.set_xlabel("Altitud (m)")
    ax.set_ylabel("Densidad ρ (kg/m³)")
    ax.set_title("Apartado 3 - Modelo atmosférico local (interpolación 1D)")
    ax.legend()
    ax.grid(True, alpha=0.3)

    resultado = f"Densidad del aire a h = {h_apogeo:.0f} m:  ρ = {rho_apogeo:.4f} kg/m³"
    interpretacion = (
        f"Interpretación física: a {h_apogeo:.0f} m el aire es un {100 * (1 - rho_apogeo / rho[0]):.1f} % menos denso "
        f"que a nivel del mar ({rho[0]} kg/m³). Es coherente con la atmósfera estándar, y esta ρ se usa como "
        f"densidad media en el cálculo de la energía disipada."
    )
    return _formatear_texto(resultado, interpretacion)


def vista_cinematica(ax, res) -> str:
    """Apartado 4: velocidades por derivación numérica de la telemetría."""
    t, vx, vy, v = res["t"], res["vx"], res["vy"], res["v"]
    i_ap = int(np.argmax(res["y"]))  # índice del apogeo

    ax.plot(t, vx, label="$v_x$")
    ax.plot(t, vy, label="$v_y$")
    ax.plot(t, v, "k--", label="|v|")
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.axvline(t[i_ap], color="gray", linestyle=":", label="Apogeo")
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Velocidad (m/s)")
    ax.set_title("Apartado 4 - Cinemática a partir de la telemetría del radar")
    ax.legend()
    ax.grid(True, alpha=0.3)

    resultado = (f"|v| inicial = {v[0]:.1f} m/s   |   |v| máxima = {v.max():.1f} m/s   |   "
                 f"En el apogeo (t = {t[i_ap]:.1f} s): v_x = {vx[i_ap]:.1f} m/s, v_y = {vy[i_ap]:.1f} m/s")
    interpretacion = (
        "Interpretación física: v_y pasa de positiva a negativa en el apogeo (la sonda deja de subir y empieza a caer), "
        "mientras v_x disminuye poco a poco por el frenado aerodinámico. Las velocidades de ~100-200 m/s "
        "son subsónicas, coherentes con el régimen en el que se hizo el ajuste del túnel de viento."
    )
    return _formatear_texto(resultado, interpretacion)


def vista_energia(ax, res) -> str:
    """Apartado 5: potencia disipada y su integral (trabajo W_drag)."""
    t = res["t"]
    ap5 = res["apartado_5"]
    p_kw = ap5["p_drag"] / 1000.0

    ax.plot(t, p_kw, "r-")
    ax.fill_between(t, p_kw, color="red", alpha=0.25, label="Área = W_drag")
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Potencia disipada $P_{drag}$ (kW)")
    ax.set_title("Apartado 5 - Energía disipada por la atmósfera")
    ax.legend()
    ax.grid(True, alpha=0.3)

    resultado = (f"W_drag = {ap5['w_drag']:,.0f} J ({ap5['w_drag'] / 1000:.1f} kJ) [{ap5['metodo']}]   |   "
                 f"Simpson = {ap5['w_simpson']:,.0f} J   |   Trapecios = {ap5['w_trapecios']:,.0f} J")
    interpretacion = (
        f"Interpretación física: durante los {t[-1]:.0f} s de telemetría el aire extrae {ap5['w_drag'] / 1000:.1f} kJ "
        f"de energía mecánica de la sonda. Como P = ½·ρ·CD·A·v³, la potencia se concentra en los instantes de "
        f"mayor velocidad (inicio y final) y es mínima en el apogeo. Simpson y trapecios difieren solo un "
        f"{100 * abs(ap5['w_simpson'] - ap5['w_trapecios']) / ap5['w_simpson']:.2f} %, lo que indica que el paso de 0.5 s es suficiente."
    )
    return _formatear_texto(resultado, interpretacion)


def vista_impacto(ax, v_lim: float) -> str:
    """Apartado 6: instante de impacto con Newton-Raphson. Depende del Slider (v_lim)."""
    r = newton_raphson_impacto(t0=15.0, v_lim=v_lim)  # se recalcula con cada valor del Slider
    t_imp = r["t_impacto"]

    t = np.linspace(5, 25, 400)
    ax.plot(t, altura_fase_final(t, v_lim=v_lim), label="y(t)")
    ax.axhline(0, color="k", linewidth=0.8)
    # Puntos de las iteraciones de Newton (cómo se acerca a la raíz)
    t_iter = [h["t_k"] for h in r["historial"]]
    y_iter = [h["y_k"] for h in r["historial"]]
    ax.plot(t_iter, y_iter, "x", color="gray", label="Iteraciones de Newton")
    ax.plot(t_imp, 0, "ro", markersize=10, label=f"Impacto: t = {t_imp:.2f} s")
    ax.set_xlim(5, 25)
    ax.set_ylim(-150, 300)
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Altitud y (m)")
    ax.set_title(f"Apartado 6 - Predicción del impacto (v_lim = {v_lim:.1f} m/s)")
    ax.legend()
    ax.grid(True, alpha=0.3)

    resultado = (f"t_impacto = {t_imp:.4f} s   |   v_y al impactar = {r['v_impacto']:.2f} m/s "
                 f"({abs(r['v_impacto']) * 3.6:.1f} km/h)   |   Newton-Raphson: {r['iteraciones']} iteraciones")
    interpretacion = (
        f"Interpretación física: la sonda toca el suelo {t_imp - 5:.2f} s después del inicio del tramo final modelado. "
        f"Llega al {100 * abs(r['v_impacto']) / v_lim:.0f} % de la velocidad límite, así que el freno aerodinámico "
        f"ya ha estabilizado la caída. "
        f"Semilla t0 = 15 s: y(5) = 250 m > 0 e y(25) < 0 (Bolzano), y es estrictamente decreciente "
        f"(raíz única) y cóncava (Newton converge)."
    )
    return _formatear_texto(resultado, interpretacion)


# Vistas que solo dependen de los resultados `res` (la 6 se trata aparte por el Slider)
FUNCIONES_VISTA = {
    VISTAS[0]: vista_calibracion,
    VISTAS[1]: vista_regresion,
    VISTAS[2]: vista_atmosfera,
    VISTAS[3]: vista_cinematica,
    VISTAS[4]: vista_energia,
}


# ==============================================================================
# CONSTRUCCIÓN DE LA VENTANA ÚNICA
# ==============================================================================

def crear_dashboard(res: dict):
    """
    Construye la ventana con RadioButtons + Slider + panel de texto.

    Parámetros:
        res (dict): resultados de todos los apartados (los prepara main.py).

    Retorna:
        (fig, widgets): la figura y los widgets. Hay que guardar la referencia a los
        widgets (main.py lo hace) o matplotlib los elimina y la interfaz deja de responder.
    """
    fig = plt.figure(figsize=(13, 8))
    fig.suptitle("Misión ÍCARO - Dashboard de telemetría de la sonda", fontsize=14, fontweight="bold")

    # --- Distribución de la ventana (izquierda, derecha, abajo) ---
    ax_radio = fig.add_axes([0.02, 0.50, 0.22, 0.38])
    ax_main = fig.add_axes([0.32, 0.38, 0.65, 0.52])
    ax_slider = fig.add_axes([0.45, 0.29, 0.40, 0.03])
    ax_texto = fig.add_axes([0.03, 0.02, 0.94, 0.22])

    # --- Widgets ---
    radio = RadioButtons(ax_radio, VISTAS, active=0)
    ax_radio.set_title("Selecciona el apartado", fontsize=11)
    slider = Slider(ax_slider, "v_lim (m/s)", 30.0, 45.0, valinit=35.0, valstep=0.5)

    def actualizar(_=None):
        """Redibuja la vista seleccionada y actualiza el panel de texto."""
        vista = radio.value_selected
        es_impacto = (vista == VISTAS[5])

        # El Slider solo se ve y se puede usar en la vista 6
        ax_slider.set_visible(es_impacto)
        slider.set_active(es_impacto)

        ax_main.clear()
        if es_impacto:
            texto = vista_impacto(ax_main, slider.val)
        else:
            texto = FUNCIONES_VISTA[vista](ax_main, res)

        ax_texto.clear()
        ax_texto.axis("off")
        ax_texto.text(0.0, 1.0, texto, va="top", ha="left", fontsize=10,
                      transform=ax_texto.transAxes,
                      bbox=dict(boxstyle="round", facecolor="#f2f2f2", edgecolor="gray"))
        fig.canvas.draw_idle()

    radio.on_clicked(actualizar)   # al cambiar de apartado
    slider.on_changed(actualizar)  # al mover el slider

    actualizar()  # vista inicial
    return fig, (radio, slider)
