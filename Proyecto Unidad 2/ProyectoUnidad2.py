
# ============================================================
# STUDYPREDICT
# Sistema de prediccion del rendimiento academico
# Regresion lineal mediante operaciones matriciales
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
import ipywidgets as widgets

from IPython.display import display, HTML, clear_output

# Activar widgets en Google Colab
try:
    from google.colab import output
    output.enable_custom_widget_manager()
except:
    pass

# ------------------------------------------------------------
# 1. CONFIGURACION VISUAL
# ------------------------------------------------------------

CAFE_OSCURO = "#493629"
CAFE = "#80634D"
CREMA = "#F3EBDD"
BEIGE = "#E5D7C3"
NEGRO = "#171717"
BLANCO = "#FFFCF7"

display(HTML("""
<style>
.jp-OutputArea-output {
    overflow-x: auto !important;
}
.widget-label {
    color: #493629 !important;
    font-weight: 600 !important;
}
.widget-button {
    border-radius: 8px !important;
    font-weight: bold !important;
}
.widget-inline-hbox {
    align-items: center !important;
}
</style>
"""))

def titulo(texto, subtitulo=""):
    display(HTML(f"""
    <div style="background:{NEGRO}; padding:24px;
                border-radius:12px; margin-bottom:15px;">
        <div style="color:{CREMA}; font-size:30px;
                    font-weight:bold; letter-spacing:1px;">
            {texto}
        </div>
        <div style="color:{BEIGE}; font-size:13px;
                    margin-top:7px;">
            {subtitulo}
        </div>
    </div>
    """))

def encabezado(texto):
    display(HTML(f"""
    <div style="color:{CAFE_OSCURO}; font-size:19px;
                font-weight:bold; margin:20px 0 10px 0;
                border-bottom:2px solid {BEIGE};
                padding-bottom:7px;">
        {texto}
    </div>
    """))

def tarjeta(nombre, valor):
    return widgets.HTML(f"""
    <div style="background:{BLANCO};
                border:1px solid {BEIGE};
                border-radius:10px;
                padding:15px;
                min-height:75px;">
        <div style="color:{CAFE}; font-size:11px;
                    font-weight:bold; letter-spacing:1px;">
            {nombre}
        </div>
        <div style="color:{NEGRO}; font-size:23px;
                    font-weight:bold; margin-top:8px;">
            {valor}
        </div>
    </div>
    """)

# ------------------------------------------------------------
# 2. ENCABEZADO DE LA APLICACION
# ------------------------------------------------------------

titulo(
    "StudyPredict.",
    "SISTEMA DE ANALISIS Y PREDICCION DEL RENDIMIENTO ACADEMICO"
)

display(HTML(f"""
<div style="background:{CREMA}; padding:16px;
            border-radius:10px; color:{NEGRO};
            font-size:14px; line-height:1.7;">
    <b>¿Que es StudyPredict?</b><br>
    Es una herramienta que analiza la relacion entre las horas
    dedicadas al estudio y las calificaciones obtenidas por los
    estudiantes mediante el metodo de regresion lineal.
    <br><br>
    <span style="color:{CAFE}; font-weight:bold;">
        ALGEBRA LINEAL &nbsp; | &nbsp; REGRESION LINEAL
    </span>
</div>
"""))

# ------------------------------------------------------------
# 3. REGISTRO DE ESTUDIANTES
# ------------------------------------------------------------

encabezado("01. Registro de estudiantes")

display(HTML(f"""
<p style="color:{CAFE}; font-size:13px;">
Selecciona la cantidad de estudiantes e ingresa sus respectivas
horas de estudio y calificaciones sobre 100 puntos.
</p>
"""))

cantidad = widgets.IntSlider(
    value=6,
    min=2,
    max=30,
    step=1,
    description="Estudiantes:",
    style={"description_width": "initial"},
    layout=widgets.Layout(width="100%"),
    continuous_update=False
)

filas = widgets.VBox(
    layout=widgets.Layout(width="100%", gap="7px")
)

# Valores iniciales de ejemplo
horas_ejemplo = [1, 2, 3, 4, 5, 6]
notas_ejemplo = [55, 60, 65, 72, 78, 85]

campos = []

def crear_filas(change=None):

    global campos

    anteriores = campos.copy()
    nuevas_filas = []
    nuevos_campos = []

    for i in range(cantidad.value):

        if i < len(anteriores):
            valor_horas = anteriores[i][0].value
            valor_nota = anteriores[i][1].value
        elif i < len(horas_ejemplo):
            valor_horas = horas_ejemplo[i]
            valor_nota = notas_ejemplo[i]
        else:
            valor_horas = i + 1
            valor_nota = 70

        campo_horas = widgets.FloatText(
            value=valor_horas,
            description="Horas:",
            style={"description_width": "initial"},
            layout=widgets.Layout(width="45%"),
            step=0.5
        )

        campo_nota = widgets.FloatText(
            value=valor_nota,
            description="Nota:",
            style={"description_width": "initial"},
            layout=widgets.Layout(width="45%"),
            step=0.5
        )

        nuevos_campos.append((campo_horas, campo_nota))

        nombre = widgets.HTML(
            f"<b style='color:{CAFE_OSCURO};'>Estudiante {i+1}</b>",
            layout=widgets.Layout(width="25%")
        )

        fila = widgets.HBox(
            [nombre, campo_horas, campo_nota],
            layout=widgets.Layout(
                width="100%",
                padding="8px",
                align_items="center"
            )
        )

        nuevas_filas.append(fila)

    campos = nuevos_campos
    filas.children = nuevas_filas

cantidad.observe(crear_filas, names="value")
crear_filas()

display(cantidad)
display(filas)

display(HTML(f"""
<div style="color:{CAFE}; font-size:11px; margin-top:5px;">
    Nota: Los datos iniciales son ejemplos modificables.
    Puedes ingresar valores decimales.
</div>
"""))

# ------------------------------------------------------------
# 4. BOTON DE ANALISIS
# ------------------------------------------------------------

encabezado("02. Analisis de regresion lineal")

boton_calcular = widgets.Button(
    description="CALCULAR Y ANALIZAR",
    button_style="",
    icon="calculator",
    layout=widgets.Layout(width="100%", height="48px")
)

boton_calcular.style.button_color = CAFE_OSCURO
boton_calcular.style.font_weight = "bold"

resultado = widgets.Output(
    layout=widgets.Layout(
        width="100%",
        padding="10px"
    )
)

# Variables que almacenan el modelo calculado
modelo = {
    "a": None,
    "b": None,
    "r2": None,
    "min_horas": None,
    "max_horas": None
}

# ------------------------------------------------------------
# 5. FUNCION PRINCIPAL DE REGRESION
# ------------------------------------------------------------

def calcular_analisis(boton):

    modelo["a"] = None
    modelo["b"] = None
    modelo["r2"] = None

    with resultado:
        clear_output(wait=True)

        try:
            # Obtener directamente los valores de los widgets
            horas = np.array([
                fila[0].value for fila in campos
            ], dtype=float)

            notas = np.array([
                fila[1].value for fila in campos
            ], dtype=float)

            # Validar datos
            if len(horas) < 2:
                raise ValueError(
                    "Se necesitan al menos dos estudiantes."
                )

            if not np.all(np.isfinite(horas)) or not np.all(np.isfinite(notas)):
                raise ValueError(
                    "Todos los campos deben contener numeros validos."
                )

            if np.any(horas < 0):
                raise ValueError(
                    "Las horas de estudio no pueden ser negativas."
                )

            if np.any((notas < 0) | (notas > 100)):
                raise ValueError(
                    "Las calificaciones deben estar entre 0 y 100."
                )

            if len(np.unique(horas)) < 2:
                raise ValueError(
                    "Las horas deben tener al menos dos valores diferentes."
                )

            # Construccion de matrices
            X = np.column_stack((
                np.ones(len(horas)),
                horas
            ))

            Y = notas.reshape(-1, 1)

            # Operaciones matriciales de algebra lineal
            XT = X.T

            XTX = XT @ X

            determinante = np.linalg.det(XTX)

            if abs(determinante) < 1e-10:
                raise ValueError(
                    "No es posible calcular la matriz inversa."
                )

            inversa = np.linalg.inv(XTX)

            XTY = XT @ Y

            beta = inversa @ XTY

            # Obtener los coeficientes
            a = float(beta[0, 0])
            b = float(beta[1, 0])

            # Calcular las predicciones del modelo
            estimaciones = a + b * horas

            # Calcular R cuadrado
            error = np.sum((notas - estimaciones) ** 2)
            total = np.sum((notas - np.mean(notas)) ** 2)

            if total > 0:
                r2 = 1 - error / total
            else:
                r2 = 1.0 if error < 1e-10 else 0.0

            # Guardar resultados
            modelo["a"] = a
            modelo["b"] = b
            modelo["r2"] = r2
            modelo["min_horas"] = float(np.min(horas))
            modelo["max_horas"] = float(np.max(horas))

            # ------------------------------------------------
            # RESULTADOS VISUALES
            # ------------------------------------------------

            encabezado("Resultados del analisis")

            display(widgets.GridBox(
                children=[
                    tarjeta("ESTUDIANTES", str(len(horas))),
                    tarjeta("PENDIENTE (b)", f"{b:.4f}"),
                    tarjeta("INTERCEPTO (a)", f"{a:.4f}"),
                    tarjeta("COEFICIENTE R²", f"{r2*100:.2f}%")
                ],
                layout=widgets.Layout(
                    grid_template_columns="repeat(2, minmax(0, 1fr))",
                    grid_gap="10px",
                    width="100%"
                )
            ))

            display(HTML(f"""
            <div style="background:{CREMA};
                        border-left:5px solid {CAFE};
                        border-radius:8px;
                        padding:17px;
                        margin-top:15px;">
                <div style="color:{CAFE}; font-size:11px;
                            font-weight:bold;">
                    ECUACION DE REGRESION LINEAL
                </div>
                <div style="font-size:25px;
                            color:{NEGRO};
                            font-weight:bold;
                            margin-top:8px;">
                    Y = {a:.4f} + ({b:.4f})X
                </div>
            </div>
            """))

            # Interpretacion automatica
            if b > 0.000001:
                interpretacion = (
                    f"Existe una tendencia positiva. Por cada hora "
                    f"adicional de estudio, el modelo estima un "
                    f"aumento de {b:.2f} puntos en la calificacion."
                )
            elif b < -0.000001:
                interpretacion = (
                    f"Existe una tendencia negativa. Por cada hora "
                    f"adicional de estudio, el modelo estima una "
                    f"disminucion de {abs(b):.2f} puntos."
                )
            else:
                interpretacion = (
                    "El modelo no presenta una pendiente significativa: "
                    "las horas de estudio no muestran una tendencia "
                    "lineal apreciable en estos datos."
                )

            display(HTML(f"""
            <div style="background:{BLANCO};
                        border:1px solid {BEIGE};
                        border-radius:8px;
                        padding:13px;
                        margin-top:12px;
                        color:{NEGRO};
                        font-size:13px;
                        line-height:1.6;">
                <b style="color:{CAFE};">Interpretacion</b><br>
                {interpretacion}
                <br><br>
                El coeficiente R² indica que el modelo explica
                aproximadamente el {r2*100:.2f}% de la variacion
                observada en las calificaciones.
            </div>
            """))

            # ------------------------------------------------
            # GRAFICA
            # ------------------------------------------------

            encabezado("03. Visualizacion de los resultados")

            fig, ax = plt.subplots(figsize=(9, 4.8))

            fig.patch.set_facecolor(CREMA)
            ax.set_facecolor(BLANCO)

            ax.scatter(
                horas,
                notas,
                color=CAFE_OSCURO,
                s=75,
                label="Estudiantes",
                zorder=3
            )

            x_linea = np.linspace(
                np.min(horas),
                np.max(horas),
                100
            )

            y_linea = a + b * x_linea

            ax.plot(
                x_linea,
                y_linea,
                color=CAFE,
                linewidth=2.5,
                label="Recta de regresion"
            )

            ax.set_title(
                "Horas de estudio vs. calificaciones",
                fontsize=14,
                color=NEGRO,
                pad=15
            )

            ax.set_xlabel(
                "Horas de estudio",
                color=CAFE_OSCURO
            )

            ax.set_ylabel(
                "Calificaciones",
                color=CAFE_OSCURO
            )

            ax.grid(
                True,
                linestyle="--",
                alpha=0.25,
                color=CAFE
            )

            ax.legend(frameon=False)

            for borde in ax.spines.values():
                borde.set_color(BEIGE)

            ax.tick_params(colors=CAFE_OSCURO)

            plt.tight_layout()
            plt.show()
            plt.close(fig)

            # ------------------------------------------------
            # TABLA DE DATOS
            # ------------------------------------------------

            encabezado("04. Comparacion de datos")

            filas_tabla = ""

            for i in range(len(horas)):
                filas_tabla += f"""
                <tr>
                    <td>Estudiante {i+1}</td>
                    <td>{horas[i]:.2f}</td>
                    <td>{notas[i]:.2f}</td>
                    <td>{estimaciones[i]:.2f}</td>
                </tr>
                """

            display(HTML(f"""
            <div style="overflow-x:auto;">
            <table style="width:100%; border-collapse:collapse;
                          background:{BLANCO}; font-size:12px;">
                <tr style="background:{CAFE_OSCURO}; color:{CREMA};">
                    <th style="padding:10px;">Estudiante</th>
                    <th>Horas</th>
                    <th>Nota real</th>
                    <th>Nota estimada</th>
                </tr>
                {filas_tabla}
            </table>
            </div>
            """))

            # ------------------------------------------------
            # PREDICCION
            # ------------------------------------------------

            encabezado("05. Prediccion academica")

            display(HTML(f"""
            <div style="color:{CAFE}; font-size:13px;">
                Introduce una cantidad de horas de estudio
                para estimar una nueva calificacion.
            </div>
            """))

            display(prediccion_horas)
            display(boton_predecir)
            display(salida_prediccion)

        except Exception as e:

            modelo["a"] = None
            modelo["b"] = None

            display(HTML(f"""
            <div style="background:#F8E8E5;
                        border-left:5px solid #A64B40;
                        border-radius:8px;
                        padding:14px;
                        color:#742F28;">
                <b>No se pudo realizar el analisis</b><br>
                {str(e)}
            </div>
            """))

boton_calcular.on_click(calcular_analisis)

display(boton_calcular)
display(resultado)

# ------------------------------------------------------------
# 6. WIDGETS DE PREDICCION
# ------------------------------------------------------------

prediccion_horas = widgets.FloatText(
    value=7,
    description="Horas:",
    style={"description_width": "initial"},
    layout=widgets.Layout(width="100%"),
    step=0.5
)

boton_predecir = widgets.Button(
    description="PREDECIR CALIFICACION",
    button_style="",
    icon="line-chart",
    layout=widgets.Layout(width="100%", height="42px")
)

boton_predecir.style.button_color = CAFE
boton_predecir.style.font_weight = "bold"

salida_prediccion = widgets.Output(
    layout=widgets.Layout(width="100%", padding="5px")
)

def realizar_prediccion(boton):

    with salida_prediccion:
        clear_output(wait=True)

        if modelo["a"] is None:
            print("Primero debes calcular la regresion.")
            return

        horas_nuevas = prediccion_horas.value

        if not np.isfinite(horas_nuevas) or horas_nuevas < 0:
            print("Ingresa una cantidad de horas valida.")
            return

        a = modelo["a"]
        b = modelo["b"]

        nota = a + b * horas_nuevas

        advertencia = ""

        if horas_nuevas < modelo["min_horas"] or horas_nuevas > modelo["max_horas"]:
            advertencia = """
            <div style="color:#80634D; font-size:11px;
                        margin-top:10px;">
                Advertencia: esta prediccion esta fuera del
                intervalo de horas utilizado para entrenar el modelo.
                Es una extrapolacion y puede ser menos confiable.
            </div>
            """

        if nota < 0 or nota > 100:
            advertencia += """
            <div style="color:#A64B40; font-size:12px;
                        margin-top:8px;">
                El resultado esta fuera de la escala habitual
                de calificaciones de 0 a 100.
            </div>
            """

        display(HTML(f"""
        <div style="background:{CREMA};
                    border:1px solid {BEIGE};
                    border-radius:10px;
                    padding:18px;
                    margin-top:10px;
                    text-align:center;">
            <div style="color:{CAFE}; font-size:12px;
                        font-weight:bold;">
                CALIFICACION ESTIMADA
            </div>
            <div style="color:{CAFE_OSCURO}; font-size:35px;
                        font-weight:bold; margin:10px;">
                {nota:.2f} / 100
            </div>
            <div style="color:{NEGRO}; font-size:13px;">
                Para {horas_nuevas:.2f} horas de estudio.
            </div>
            {advertencia}
        </div>
        """))

boton_predecir.on_click(realizar_prediccion)

# ------------------------------------------------------------
# 7. PROCESO MATEMATICO RESUMIDO
# ------------------------------------------------------------

encabezado("06. Proceso matematico")

display(HTML(f"""
<div style="background:{CREMA};
            border-radius:10px;
            padding:15px;
            color:{NEGRO};
            font-size:13px;
            line-height:1.8;">
    <b>¿Como funciona StudyPredict?</b><br>
    1. Se registran las horas de estudio y las calificaciones.<br>
    2. Se organizan los datos en matrices X e Y.<br>
    3. Se aplica el metodo de minimos cuadrados:<br>
    <div style="text-align:center; font-size:18px;
                font-weight:bold; color:{CAFE_OSCURO};
                padding:8px;">
        β = (XᵀX)⁻¹ XᵀY
    </div>
    4. Se obtiene la ecuacion de regresion lineal.<br>
    5. Se utiliza la ecuacion para estimar nuevas calificaciones.
</div>
"""))

# ------------------------------------------------------------
# 8. PIE DE PAGINA
# ------------------------------------------------------------

display(HTML(f"""
<div style="background:{NEGRO}; padding:15px;
            border-radius:10px; margin-top:20px;
            text-align:center;">
    <div style="color:{CREMA}; font-weight:bold;
                font-size:15px;">
        STUDYPREDICT
    </div>
    <div style="color:{BEIGE}; font-size:11px;
                margin-top:5px;">
        Proyecto academico de Algebra Lineal |
        Carrera de Computacion
    </div>
</div>
"""))
