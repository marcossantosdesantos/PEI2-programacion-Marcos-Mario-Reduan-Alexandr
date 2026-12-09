import numpy as np 
from numpy import array, dot, zeros

def my_gauss_seidel(A, b, x0=None, tol=1e-16, max_iter=100):
    """
    Resolución iterativa de un sistema de ecuaciones lineales: A · x = b
    actualizando cada incógnita con los valores recién calculados en la misma iteración.

    Parámetros:
        A        : matriz cuadrada de coeficientes del sistema (n × n)
        b        : vector de términos independientes (n)
        x0       : aproximación inicial de la solución (por defecto, vector de ceros)
        tol      : tolerancia máxima admitida para el criterio de parada (norma infinito)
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

# 1. Matriz de acoplamiento del acelerometro 3D y voltajes medidos (mV)
M_calib = np . array ([[1.05 ,0.02 , -0.01] , 
                       [0.01 ,0.98 ,0.03] , 
                       [ -0.02 ,0.01 ,1.02]])
V_medido = np . array ([15.2 , -4.5 , 98.1])

# 2. Ensayos en tunel de viento : Presion dinamica (Pa) y Fuerza Drag (N)
q_tunel = np . array ([500 , 1000 , 1500 , 2000 , 2500 , 3000])
F_drag_tunel = np . array ([12.1 , 25.3 , 37.8 , 51.0 , 62.5 , 76.2])

# 3. Atmosfera Estandar (ISA): Altitud (m) y Densidad (kg/m^3)
altitudes_isa = np . array ([0 , 500 , 1000 , 1500 , 2000 , 2500])
densidades_isa = np . array ([1.225 , 1.167 , 1.112 , 1.058 , 1.007 , 0.957])

# 4. Telemetria del Radar : Tiempo (s), Posicion X (m) y Posicion Y (m)
t_tel = np . linspace (0 , 8 , 17)
x_tel = np . array([0 ,48 ,93 ,137 ,178 ,218 ,256 ,292 ,326 ,359 ,390 ,419 ,448 ,474 ,500 ,524 ,547])
y_tel = np . array([0 ,85 ,160 ,225 ,280 ,325 ,360 ,385 ,400 ,405 ,400 ,385 ,360 ,325 ,280 ,225 ,160])


print (my_gauss_seidel(M_calib , V_medido))
# Si la matriz es diagonalmente dominante, los métodos iterativos de Jacobi y Gauss-Seidel convergerán. 

# print (np.linalg.solve (M_calib, V_medido))
# Comprobado que da lo mismo con la de numpy

print (regresion_lineal(q_tunel, F_drag_tunel)) 
# Calcula e imprime la pendiente (CD·A) del ajuste lineal por el origen

# print (polyfit(q_tunel, F_drag_tunel, 1))  Ajuste lineal usando numpy.polyfit para comparación
# Para este apartado la recta es y = m·x, sin + b.
# La razón es física: el enunciado dice que F_D = (CD·A)·q. 
# Si no hay presión dinámica (q = 0), no hay resistencia (F_D = 0), así que la recta tiene que pasar por el origen. La pendiente m es directamente CD·A
# Por eso cualdo usamos polyfit el valor no es el mismo