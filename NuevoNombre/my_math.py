import numpy as np 
from numpy import array, dot, zeros, linspace, sqrt
def my_gauss_seidel(A, b, x0=None, tol=1e-16, max_iter=100):
    """
    Resolución iterativa de un sistema de ecuaciones lineales: A · x = b
    actualizando cada incógnita con los valores recién calculados en la misma iteración.

    Parámetros:
        A        : matriz cuadrada de coeficientes del sistema (n × n)
        b        : vector de términos independientes (n)
        x0       : aproximación inicial de la solución (por defecto, vector de ceros)
        tol      : tolerancia máxima admitida para el criterio de parada
        max_iter : número máximo de iteraciones permitidas antes de detenerse

    Devuelve:
        x        : vector con la solución aproximada del sistema lineal
    """
    A = A.astype(float)
    b = b.astype(float)
    n = len(b)
    
     # 1. Inicialización del vector solución
    x = np.zeros(n) if x0 is None else x0.astype(float).copy()
    
    # Comprobar que no haya ceros en la diagonal principal
    if np.any(np.diag(A) == 0):
        raise ValueError("Hay un cero en la diagonal principal; reordena las filas.")

    # 2. Bucle de iteraciones
    for k in range(1, max_iter + 1):
        x_anterior = x.copy()  # Guardamos x^(k) para comprobar convergencia al final
        
        # Recorremos cada ecuación i
        for i in range(n):
            # Suma de los términos anteriores a la diagonal (ya usan los nuevos valores x^(k+1))
            suma_antes = np.dot(A[i, :i], x[:i])
            
            # Suma de los términos posteriores a la diagonal (aún tienen los valores viejos x^(k))
            suma_despues = np.dot(A[i, i + 1:], x[i + 1:])
            
            # Actualizamos x[i] inmediatamente en el propio vector x
            x[i] = (b[i] - suma_antes - suma_despues) / A[i, i]
            
        # 3. Criterio de parada (error absoluto máximo entre iteraciones)
        error = np.linalg.norm(x - x_anterior, ord=np.inf)
        if error < tol:
            print(f"Convergencia alcanzada en {k} iteraciones.")
            return x
            
    raise RuntimeError(f"No convergió tras {max_iter} iteraciones.")

def regresion_lineal(x, y):
    """
    Ajuste por mínimos cuadrados de una recta por el origen: y = m·x
    usando las ecuaciones normales (Aᵀ A) m = Aᵀ Y.

    Parámetros:
        x : array con la variable independiente (aquí, presión dinámica q [Pa])
        y : array con la variable dependiente (aquí, fuerza de resistencia F_D [N])

    Devuelve:
        m : pendiente de la recta (aquí, CD·A [m²])
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    ATA = np.array([[np.dot(x, x)]])
    ATy = np.array([np.dot(x, y)])

    m = my_gauss_seidel(ATA, ATy)
    return m[0]

def my_interp(x_objetivo:float, x_conocidos:array, y_conocidos:array)->array:
    #### esta funcion de interpolacion 1D recibe:
    # el valor de x que deseamos estimar su valor de y
    # los valores de x para los que se conoce su y 
    # los valores de y que se conocen para los valores de x
    #### esta funcion devuelve:
    # el valor de y estimado para el valor de x buscado
    #####
    ###Localizamos el tramo [X0, X1] en el que se encuentra el valor de x objetivo
    for i in range(len(x_conocidos)-1):
     X0 , X1 = x_conocidos[i], x_conocidos[i+1]
    ###crea los extremos de todos los tramos posibles: [X0,X1][X1,X2]...[Xn-1,Xn]
     if X0 <= x_objetivo <= X1:
        ### comprueba que el par de valores de x conocidos contenga al valor de x objetivo
        Y0 , Y1 = y_conocidos[i], y_conocidos[i+1]
        ### define los valores de y conocidos que corresponden a los valores de x conocidos verificados
        m = (Y1 - Y0) / (X1 - X0)
        ### calcula la pendiente de la recta que une los dos puntos conocidos
        y_objetivo = Y0 + m * (x_objetivo - X0)
        ### calcula el valor de y objetivo a partir de la ecuacion de la recta
        return y_objetivo
    raise ValueError("El valor que se quiere interpolar no se encuentra dentro del rango de los valores conocidos")
### si el valor de x objetivo no se encuentra dentro del rango de los valores conocidos, se lanza un error
################
################

def my_gradient(f:array, t:array)->array:
    ###Derivación numérica mediante diferencias finitas (progresiva, central, regresiva).
    N = len(f)
    df = zeros(N)
    ##Creamos un vector de ceros del mismo tamaño que el vector de entrada f que comtendra las velocidades calculadas
    # Borde inicial (Progresiva)
    df[0] = (f[1] - f[0]) / (t[1] - t[0])
    #Dada la naturaleza de la derivacion numerica por diferencias finitas, se calcula la velocidad en el primer punto utilizando la diferencia entre el primer y segundo punto, dividiendo por la diferencia en t correspondiente.
    # Interior (Central)
    for i in range(1, N - 1):
        df[i] = (f[i+1] - f[i-1]) / (t[i+1] - t[i-1])
    ##En el interior del vector, se calcula la velocidad en cada punto utilizando la diferencia entre el punto siguiente y el punto anterior, dividiendo por la diferencia en t correspondiente.    
    # Borde final (Regresiva)
    df[-1] = (f[-1] - f[-2]) / (t[-1] - t[-2])
    #En el borde final del vector, la cvelocidad se calcula de manera analoga a la del borde inicial dado que no se puede hacer como en el interior del vector, ya que no hay un punto siguiente al ultimo punto.
    return df

def my_modulo_v(vx: array, vy: array,) -> array:
    ###Calcula el modulo de la velocidad a partir de sus componentes en x y y
    v_mod = sqrt(vx**2 + vy**2)
    return v_mod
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
