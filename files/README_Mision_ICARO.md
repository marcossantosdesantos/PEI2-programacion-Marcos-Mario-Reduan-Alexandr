# Misión ÍCARO — Guion para presentar el programa

**Enfoque:** explicar y demostrar el software que habéis desarrollado, no recitar los seis apartados del enunciado.  
**Duración objetivo:** 10 minutos.  
**Reparto:** Ponente 1 (diapositivas 1–5 y primera mitad del cierre, aprox. 5:05) y Ponente 2 (diapositivas 6–9 y segunda mitad del cierre, aprox. 4:55).

## Idea que debe quedar clara

Misión ÍCARO es un programa modular que recibe datos de instrumentación, ejecuta una cadena de cálculos numéricos y presenta los resultados en un dashboard único. La historia de la exposición es: **qué problema resuelve → cómo se ejecuta → cómo está organizado → qué decisiones de programación contiene → cómo se usa y qué permite explorar**.

No hace falta recitar todos los resultados numéricos. Utilizadlos solo cuando ayuden a explicar una funcionalidad concreta, sobre todo el cambio de tiempo de impacto al mover el Slider.

## Reparto y cronometraje

| Diapositivas | Ponente | Tiempo |
|---|---|---:|
| 1–5 | Ponente 1 | 4:50 |
| 6–9 | Ponente 2 | 4:40 |
| 10 | Ambos ponentes | 0:30 |
| **Total** | **Dos ponentes** | **10:00** |

---

## Guion diapositiva a diapositiva

### 1. Misión ÍCARO — Ponente 1 · 0:25

**Qué decir**

> Buenos días. Vamos a presentar Misión ÍCARO, pero nos vamos a centrar en el programa que hemos desarrollado: cómo organiza los datos de vuelo, cómo ejecuta los cálculos y cómo permite consultar y explorar los resultados desde una única interfaz.

**Qué hacer:** presentar el título y marcar desde el principio que se explicará el funcionamiento del software, no una resolución paso a paso del enunciado.

**Transición:** «Empezamos por el problema que tiene que resolver el programa».

### 2. El reto — Ponente 1 · 1:05

**Qué decir**

> El programa parte de varias fuentes de datos que no tienen el mismo formato ni describen lo mismo. Tenemos lecturas de un acelerómetro, medidas de fuerza y presión obtenidas en el túnel de viento, una tabla de atmósfera estándar y posiciones registradas por radar. Por separado, esos datos solo describen partes del vuelo. El objetivo del software es conectarlos para obtener una lectura coherente: caracterizar el lanzamiento, reconstruir el movimiento, estimar la energía que extrae el arrastre y calcular el instante de impacto. Por eso no lo hemos planteado como seis scripts independientes, sino como un flujo de cálculo que termina en una herramienta de consulta.

**Qué señalar:** recorred las cuatro tarjetas de entrada y terminad en `main.py` y las tres salidas principales.

**Transición:** «Ahora veremos qué ocurre cuando alguien ejecuta el programa».

### 3. Cómo se utiliza — Ponente 1 · 1:05

**Qué decir**

> El punto de entrada es `main.py`. El usuario no necesita abrir cada módulo por separado: ejecuta `python main.py`. Primero se cargan los arrays de entrada. Después, `calcular_resultados()` llama a las funciones de los distintos módulos y reúne las salidas en un diccionario llamado `resultados`. Por último, ese diccionario se entrega a `crear_dashboard()` y se abre la ventana de Matplotlib. Hemos querido que la ejecución sea directa: un único archivo coordina el proceso y la interfaz recibe los resultados ya preparados.

**Qué señalar:** el comando de ejecución y, después, las dos líneas de código de la parte inferior. Explicad el orden, no cada instrucción de Python.

**Transición:** «Para que ese flujo sea manejable, distribuimos el código por responsabilidades».

### 4. Arquitectura del código — Ponente 1 · 1:10

**Qué decir**

> `main.py` funciona como orquestador. No contiene toda la matemática: importa funciones de los módulos especializados. `alexparte1.py` agrupa la resolución del sistema lineal y la regresión; `marcos.py` contiene la interpolación y el cálculo de velocidades por diferencias finitas; `mario_persona3.py` calcula la energía disipada y resuelve el impacto con Newton-Raphson. Finalmente, `dashboard.py` se encarga de la representación. Para los cinco primeros análisis dibuja los resultados que recibe; en la vista de impacto también vuelve a calcular la raíz cuando cambia el parámetro del Slider. Esta separación hace que los cálculos y la interfaz no estén mezclados en un solo bloque.

**Qué señalar:** primero `main.py`, después los tres módulos matemáticos y, al final, `dashboard.py`. No leáis toda la descripción de cada tarjeta.

**Transición:** «La ventaja de separar los módulos es que podemos encadenar sus resultados de forma clara».

### 5. Flujo de cálculo — Ponente 1 · 1:05

**Qué decir**

> El flujo tiene tres momentos. Primero caracterizamos la sonda: corregimos la lectura del acelerómetro y estimamos el parámetro aerodinámico a partir de los ensayos. Después reconstruimos el estado del vuelo: usamos la altura máxima para interpolar la densidad y la telemetría del radar para derivar las velocidades. Por último evaluamos el efecto del arrastre y la fase final. Aquí se ve por qué los resultados se necesitan entre sí: para calcular la energía usamos el producto aerodinámico, la densidad adoptada como media y el módulo de la velocidad. El programa reúne estas magnitudes y las pasa a la parte que las necesita.

**Qué señalar:** seguid las tres tarjetas de izquierda a derecha y destacad el ejemplo inferior `CᴅA + ρ + v(t) → Pdrag(t) → integral`.

**Cambio de ponente:** «Ya hemos visto cómo se organiza el programa. Ahora vamos a explicar algunas decisiones de implementación y, sobre todo, cómo se utiliza la interfaz».

---

### 6. Decisiones de implementación — Ponente 2 · 1:10

**Qué decir**

> Hay varias decisiones que merece la pena destacar porque afectan a cómo se comporta el programa. En Gauss-Seidel, cada incógnita se actualiza con los valores que ya se han calculado dentro de la iteración, y el algoritmo comprueba la convergencia. En las velocidades, no podemos aplicar la misma fórmula en todos los puntos: usamos diferencias centrales en el interior y progresivas o regresivas en los extremos. Para la energía usamos Simpson y lo comparamos con trapecios como comprobación independiente; además, validamos que el número de subintervalos sea adecuado para Simpson. Y para el impacto usamos Newton-Raphson, con una estimación inicial de 15 segundos, tolerancia y control de una derivada demasiado pequeña.

**Qué señalar:** las cuatro tarjetas. No desarrolléis las demostraciones matemáticas; el objetivo es explicar por qué esas decisiones están en el código.

**Transición:** «Una vez calculados los resultados, la parte que utiliza el usuario es el dashboard».

### 7. El dashboard — Ponente 2 · 1:15

**Qué decir**

> Esta es la ventana principal del programa. A la izquierda están los `RadioButtons`, que permiten cambiar entre los seis análisis sin abrir ventanas distintas. En el centro se actualiza la gráfica correspondiente, con títulos, ejes, unidades y leyenda. Abajo aparece un panel de texto que combina el valor numérico con una interpretación física. Esto es importante: no dejamos al usuario únicamente con una curva o una cifra, sino que mostramos qué representa. La captura corresponde a la vista de cinemática: se comparan las componentes horizontal y vertical de la velocidad con el módulo total, y se marca el instante del apogeo.

**Qué señalar:** menú, gráfica y panel inferior, en ese orden. No os detengáis a explicar los seis análisis uno por uno.

**Transición:** «Además de cambiar de vista, hay un parámetro que se puede modificar y que provoca un nuevo cálculo».

### 8. Interactividad del impacto — Ponente 2 · 1:05

**Qué decir**

> En la sexta vista aparece el Slider de la velocidad límite del modelo de caída. Su rango va de 30 a 45 metros por segundo, en pasos de medio metro por segundo. Al moverlo, el programa vuelve a llamar a Newton-Raphson con ese valor, recalcula la raíz de la altura y actualiza tanto la gráfica como el panel inferior. En estas dos capturas se ve el efecto: con 35 metros por segundo, el impacto se estima en unos 15,95 segundos; con 40, baja a unos 14,43 segundos. Lo relevante no es memorizar esas cifras, sino comprobar que la interfaz permite explorar cómo cambia la predicción cuando cambia un parámetro del modelo.

**Qué señalar:** primero el valor del Slider en ambas capturas; luego el punto rojo donde la curva cruza la altura cero; por último, el resultado del panel.

**Transición:** «Vamos a reproducir ese recorrido directamente en el programa».

### 9. Demostración en directo — Ponente 2 · 1:10

**Qué decir mientras se realizan las acciones**

> Primero ejecutamos `main.py`; la ventana se abre con la vista inicial. Seleccionamos cinemática para comprobar que el menú cambia la gráfica dentro de la misma interfaz. Después seleccionamos impacto. Ahora movemos la velocidad límite de 35 a 40 metros por segundo. Como veis, no estamos cambiando manualmente el resultado: el programa vuelve a calcular el instante de impacto y redibuja la curva y el punto de corte. Finalmente, regresamos a 35 y leemos el valor y su interpretación en el panel inferior. Esa es la interacción principal que queríamos enseñar.

**Acciones exactas**

1. Dejad una terminal preparada en la carpeta del proyecto. Ejecutad `python main.py` al empezar la demostración. Si el ordenador del aula tarda en abrir la ventana, dejadla abierta desde antes y comenzad directamente por el paso 2.
2. En `4. Cinemática`, señalad las tres curvas y la línea vertical del apogeo.
3. Seleccionad `6. Impacto`.
4. Moved el Slider de `35` a `40` m/s. Debe cambiar el tiempo de impacto de aproximadamente `15,95 s` a `14,43 s`.
5. Devolved el Slider a `35` m/s y dejad el programa en esa vista.

**Plan de contingencia:** si el programa no se abre en el aula, utilizad las dos capturas de la diapositiva 8. No intentéis depurar delante del tribunal.

**Transición:** «Para terminar, resumimos qué aporta el programa y bajo qué hipótesis debemos interpretar sus resultados».

### 10. Cierre y alcance — Ponentes 1 y 2 · 0:30

**Ponente 2**

> En resumen, hemos desarrollado un programa modular que conecta varias operaciones numéricas y las presenta en una sola interfaz. La navegación permite consultar los distintos análisis y el Slider añade una pequeña capacidad de experimentación sobre el modelo de impacto.

**Ponente 1**

> Los resultados deben interpretarse dentro de las hipótesis utilizadas: para la energía tomamos la densidad interpolada en el apogeo como aproximación de la densidad media, y para el impacto empleamos el modelo analítico de la fase final, válido para tiempos mayores que cinco segundos. Con esto queda presentado el funcionamiento de Misión ÍCARO. Muchas gracias.

---

## Preparación técnica antes de exponer

### Ejecutar el programa

Desde la carpeta donde están juntos los módulos:

```bash
python main.py
```

Dependencias principales:

```bash
python -m pip install numpy matplotlib
```

Comprobad antes de la exposición que `main.py`, `alexparte1.py`, `marcos.py`, `mario_persona3.py` y `dashboard.py` están en la misma carpeta y que la ventana se abre correctamente.

### Qué hace exactamente el Slider

- Solo aparece en la vista `6. Impacto`.
- Cambia `v_lim` entre 30 y 45 m/s, con incrementos de 0,5 m/s.
- Al cambiarlo se recalcula el impacto con Newton-Raphson y se actualizan la curva, el marcador de impacto y el texto inferior.
- No recalcula el resto de apartados ni modifica la telemetría original.

### Dos precisiones para responder con rigor

- La energía se integra sobre los ocho segundos de telemetría disponibles y utiliza `rho_apogeo` como aproximación de `rho_media`.
- El impacto se calcula con la función analítica de altura de la fase final, válida para `t > 5 s`. La implementación entregada ejecuta Newton-Raphson; no presentéis una rutina de bisección como parte del programa.

### Consejos para que la presentación funcione

- No leáis el texto de las diapositivas. La diapositiva muestra el esquema; el README contiene la explicación oral.
- En las diapositivas 4 y 5 señalad el recorrido, no cada palabra de las tarjetas.
- La demostración debe durar alrededor de un minuto. No cambiéis otros parámetros ni naveguéis por todas las vistas.
- Ensayad la transición entre los dos ponentes: el Ponente 1 termina la diapositiva 5 y cede la palabra justo antes de hablar de las decisiones de implementación.
- Si vais cortos de tiempo, recortad contexto repetido, no la explicación de la arquitectura ni la demostración del Slider.
