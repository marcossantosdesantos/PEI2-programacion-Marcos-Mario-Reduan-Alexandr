import numpy as np 
from numpy import array, dot, zeros,

def my_Gauss(A, b):
    A = array(A, dtype=float)
    b = array(b, dtype=float)

    N = len(b)
    x = zeros(N)

    for i in range(0, N):
        for k in range(i + 1, N):
            C = A[k, i] / A[i, i]
            A[k, :] = A[k, :] - C * A[i, :]
            b[k] = b[k] - C * b[i]

    for i in range(N - 1, -1, -1):
        x[i] = (b[i] - dot(A[i, i + 1 : N], x[i + 1 : N])) / A[i, i]

    return x

import numpy as np

def my_gauss_seidel(A, b, x0=None, tol=1e-6, max_iter=100):
    """
    Resuelve el sistema lineal A * x = b mediante el método de Gauss-Seidel.
    
    Parámetros:
    - A: matriz de coeficientes (n x n)
    - b: vector de términos independientes (n)
    - x0: aproximación inicial (por defecto, vector de ceros)
    - tol: tolerancia para el criterio de parada
    - max_iter: número máximo de iteraciones permitidas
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


def my_lu(A, b):
    """
    Factoriza A = L * U (método de Doolittle) y resuelve A * x = b
    en una única función.
    """
    A = A.astype(float)
    b = b.astype(float)
    n = len(b)
    
    L = np.eye(n)
    U = np.zeros((n, n))
    
    # 1. Factorización LU
    for k in range(n):
        # Fila k de U
        for j in range(k, n):
            U[k, j] = A[k, j] - np.dot(L[k, :k], U[:k, j])
            
        if U[k, k] == 0:
            raise ValueError("Pivote nulo encontrado. Se requiere pivoteo.")
            
        # Columna k de L
        for i in range(k + 1, n):
            L[i, k] = (A[i, k] - np.dot(L[i, :k], U[:k, k])) / U[k, k]
            
    # 2. Sustitución progresiva: L * y = b
    y = np.zeros(n)
    for i in range(n):
        y[i] = b[i] - np.dot(L[i, :i], y[:i])
        
    # 3. Sustitución regresiva: U * x = y
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - np.dot(U[i, i + 1:], x[i + 1:])) / U[i, i]
        
    return x



# 1. Matriz de acoplamiento del acelerometro 3D y voltajes medidos (mV)
M_calib = np . array ([[1.05 ,0.02 , -0.01] , [0.01 ,0.98 ,0.03] , [ -0.02 ,0.01 ,1.02]])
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


a = np.linalg.solve (M_calib, V_medido)
# print (a)
# print(my_Gauss(M_calib , V_medido))
# print (my_gauss_seidel(M_calib , V_medido))
# print (my_lu(M_calib,V_medido))