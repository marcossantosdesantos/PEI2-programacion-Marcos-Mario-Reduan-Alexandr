from numpy import array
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
altitudes_isa = array([0, 500, 1000, 1500, 2000, 2500])
densidades_isa = array([1.225, 1.167, 1.112, 1.058, 1.007, 0.957])
print("La densidad es:", my_interp(405.0, altitudes_isa, densidades_isa))
