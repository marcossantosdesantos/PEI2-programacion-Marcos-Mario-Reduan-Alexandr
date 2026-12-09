from numpy import array, zeros, linspace, sqrt
import numpy as np 
# 1. Matriz de acoplamiento del acelerometro 3D y voltajes medidos (mV)
M_calib = array ([[1.05 ,0.02 , -0.01] , [0.01 ,0.98 ,0.03] , [ -0.02 ,0.01 ,1.02]])
V_medido = array ([15.2 , -4.5 , 98.1])

# 2. Ensayos en tunel de viento : Presion dinamica (Pa) y Fuerza Drag (N)
q_tunel = array ([500 , 1000 , 1500 , 2000 , 2500 , 3000])
F_drag_tunel = array ([12.1 , 25.3 , 37.8 , 51.0 , 62.5 , 76.2])

# 3. Atmosfera Estandar (ISA): Altitud (m) y Densidad (kg/m^3)
altitudes_isa =  array ([0 , 500 , 1000 , 1500 , 2000 , 2500])
densidades_isa =  array ([1.225 , 1.167 , 1.112 , 1.058 , 1.007 , 0.957])

# 4. Telemetria del Radar : Tiempo (s), Posicion X (m) y Posicion Y (m)
t_tel = linspace (0 , 8 , 17)
x_tel = array([0 ,48 ,93 ,137 ,178 ,218 ,256 ,292 ,326 ,359 ,390 ,419 ,448 ,474 ,500 ,524 ,547])
y_tel = array([0 ,85 ,160 ,225 ,280 ,325 ,360 ,385 ,400 ,405 ,400 ,385 ,360 ,325 ,280 ,225 ,160])
###apartado3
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
###Apartado 4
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





print("La densidad del aire en el apogeo es:", my_interp(405.0, altitudes_isa, densidades_isa),"kg/m^3")
print("")
print("Las velocidades en x son:", my_gradient(x_tel, t_tel), " en m/s")
print("")
print("Las velocidades en y son:", my_gradient(y_tel, t_tel), " en m/s")
print("")
print("El módulo de la velocidad es:", my_modulo_v(my_gradient(x_tel, t_tel), my_gradient(y_tel, t_tel)), " en m/s")