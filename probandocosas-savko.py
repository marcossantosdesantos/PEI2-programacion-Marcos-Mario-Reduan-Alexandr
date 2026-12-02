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
   
    A = A.astype(float)
    b = b.astype(float)
    n = len(b)
    
    x = np.zeros(n) if x0 is None else x0.astype(float).copy()
    
    if np.any(np.diag(A) == 0):
        raise ValueError("Hay un cero en la diagonal principal; reordena las filas.")

    for k in range(1, max_iter + 1):
        x_anterior = x.copy()
        
        for i in range(n):
            suma_antes = np.dot(A[i, :i], x[:i])
            
            suma_despues = np.dot(A[i, i + 1:], x[i + 1:])
            
            x[i] = (b[i] - suma_antes - suma_despues) / A[i, i]
            
        error = np.linalg.norm(x - x_anterior, ord=np.inf)
        if error < tol:
            print(f"Convergencia alcanzada en {k} iteraciones.")
            return x
            
    raise RuntimeError(f"No convergió tras {max_iter} iteraciones.")


def my_lu(A, b):
    
    A = A.astype(float)
    b = b.astype(float)
    n = len(b)
    
    L = np.eye(n)
    U = np.zeros((n, n))
    
    for k in range(n):

        for j in range(k, n):
            U[k, j] = A[k, j] - np.dot(L[k, :k], U[:k, j])
            
        if U[k, k] == 0:
            raise ValueError("Pivote nulo encontrado. Se requiere pivoteo.")
            
        for i in range(k + 1, n):
            L[i, k] = (A[i, k] - np.dot(L[i, :k], U[:k, k])) / U[k, k]
            
    y = np.zeros(n)
    for i in range(n):
        y[i] = b[i] - np.dot(L[i, :i], y[:i])
        
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - np.dot(U[i, i + 1:], x[i + 1:])) / U[i, i]
        
    return x

def my_jacobi(A, b, x0=None, tol=1e-16, max_iter=100):

    A = A.astype(float)
    b = b.astype(float)
    n = len(b)
    
    x = np.zeros(n) if x0 is None else x0.astype(float).copy()
    
    if np.any(np.diag(A) == 0):
        raise ValueError("Hay un cero en la diagonal principal; reordena las filas.")

    D = np.diag(A)
    R = A - np.diagflat(D)

    for k in range(1, max_iter + 1):
        x_nuevo = (b - np.dot(R, x)) / D
        
        error = np.linalg.norm(x_nuevo - x, ord=np.inf)
        if error < tol:
            print(f"Convergencia alcanzada en {k} iteraciones.")
            return x_nuevo
            
        x = x_nuevo
        
    raise RuntimeError(f"No convergió tras {max_iter} iteraciones.")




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



# print (np.linalg.solve (M_calib, V_medido))
# print(my_Gauss(M_calib , V_medido))
# print (my_gauss_seidel(M_calib , V_medido))
# print (my_lu(M_calib,V_medido))
# Si la matriz es diagonalmente dominante, los métodos iterativos de Jacobi y Gauss-Seidel convergerán. 