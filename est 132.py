import tkinter as tk
from tkinter import ttk, messagebox
import random
import math

# 1. DATOS DEL TORNEO (variables globales)
equipos = []
partidos = []
ultimo_resultado = "Ninguno"

# 2. FUNCIONES DE LÓGICA Y CÁLCULOS
def generar_rol(lista_de_equipos):
    # método del círculo
    copia = []
    for nombre in lista_de_equipos:
        copia.append(nombre)
    if len(copia) % 2 == 1:
        copia.append("DESCANSA")

    total = len(copia)
    mitad = total // 2
    lista_partidos = []
    numero_id = 1

    for jornada in range(1, total):
        for i in range(mitad):
            equipo_a = copia[i]
            equipo_b = copia[total - 1 - i]
            if equipo_a != "DESCANSA" and equipo_b != "DESCANSA":
                if jornada % 2 == 1:
                    local, visitante = equipo_a, equipo_b
                else:
                    local, visitante = equipo_b, equipo_a
                partido = {"id": numero_id, "jornada": jornada, "local": local, "visitante": visitante, "goles_local": 0, "goles_visitante": 0, "jugado": False}
                lista_partidos.append(partido)
                numero_id = numero_id + 1

        ultimo = copia[total - 1]
        for k in range(total - 1, 1, -1):
            copia[k] = copia[k - 1]
        copia[1] = ultimo

    return lista_partidos


def debe_ir_antes(fila_a, fila_b):
    #Compara dos equipos según las reglas de desempate del torneo.
    if fila_a["puntos"] != fila_b["puntos"]:
        return fila_a["puntos"] > fila_b["puntos"]
    if fila_a["dg"] != fila_b["dg"]:
        return fila_a["dg"] > fila_b["dg"]
    if fila_a["gf"] != fila_b["gf"]:
        return fila_a["gf"] > fila_b["gf"]
    return fila_a["nombre"].lower() < fila_b["nombre"].lower()


def calcular_tabla():
    #Calcula las estadísticas de cada equipo y devuelve la tabla ordenada.
    resumen = {}
    for nombre in equipos:
        resumen[nombre] = {"pj": 0, "pg": 0, "pe": 0, "pp": 0, "gf": 0, "gc": 0, "puntos": 0}

    for partido in partidos:
        if partido["jugado"]:
            local = resumen[partido["local"]]
            visitante = resumen[partido["visitante"]]
            gl = partido["goles_local"]
            gv = partido["goles_visitante"]

            local["pj"] = local["pj"] + 1
            visitante["pj"] = visitante["pj"] + 1
            local["gf"] = local["gf"] + gl
            local["gc"] = local["gc"] + gv
            visitante["gf"] = visitante["gf"] + gv
            visitante["gc"] = visitante["gc"] + gl

            if gl > gv:
                local["pg"] = local["pg"] + 1
                visitante["pp"] = visitante["pp"] + 1
                local["puntos"] = local["puntos"] + 3
            elif gl < gv:
                visitante["pg"] = visitante["pg"] + 1
                local["pp"] = local["pp"] + 1
                visitante["puntos"] = visitante["puntos"] + 3
            else:
                local["pe"] = local["pe"] + 1
                visitante["pe"] = visitante["pe"] + 1
                local["puntos"] = local["puntos"] + 1
                visitante["puntos"] = visitante["puntos"] + 1

    filas = []
    for nombre in equipos:
        datos = resumen[nombre]
        dg = datos["gf"] - datos["gc"]
        if datos["pj"] > 0:
            eficiencia = (datos["puntos"] / (3 * datos["pj"])) * 100
            promedio_gf = datos["gf"] / datos["pj"]
        else:
            eficiencia = 0.0
            promedio_gf = 0.0
        fila = {"nombre": nombre, "pj": datos["pj"], "pg": datos["pg"], "pe": datos["pe"], "pp": datos["pp"], "gf": datos["gf"], "gc": datos["gc"], "dg": dg, "puntos": datos["puntos"], "promedio_gf": promedio_gf, "eficiencia": eficiencia}
        filas.append(fila)

    cantidad = len(filas)
    for i in range(cantidad):
        for j in range(i + 1, cantidad):
            if debe_ir_antes(filas[j], filas[i]):
                auxiliar = filas[i]
                filas[i] = filas[j]
                filas[j] = auxiliar

    return filas


def calcular_estadisticas_torneo():
    #Calcula y devuelve el texto con las estadísticas generales del campeonato.
    total_partidos = len(partidos)
    goles_por_partido = []
    total_goles = 0

    for partido in partidos:
        if partido["jugado"]:
            goles_del_partido = partido["goles_local"] + partido["goles_visitante"]
            goles_por_partido.append(goles_del_partido)
            total_goles = total_goles + goles_del_partido

    jugados = len(goles_por_partido)
    pendientes = total_partidos - jugados

    if jugados > 0:
        promedio = total_goles / jugados
        texto_promedio = f"{promedio:.2f}"
    else:
        promedio = 0.0
        texto_promedio = "0.00"

    if jugados >= 2:
        suma_cuadrados = 0.0
        for goles in goles_por_partido:
            diferencia = goles - promedio
            suma_cuadrados = suma_cuadrados + (diferencia * diferencia)
        desviacion = math.sqrt(suma_cuadrados / (jugados - 1))
        texto_desviacion = f"{desviacion:.2f}"
    else:
        texto_desviacion = "N/A"

    filas = calcular_tabla()
    equipos_con_partidos = []
    for fila in filas:
        if fila["pj"] >= 1:
            equipos_con_partidos.append(fila)

    texto_goleador = "N/A"
    texto_mejor_arco = "N/A"

    if len(equipos_con_partidos) > 0:
        maximo_goles = equipos_con_partidos[0]["gf"]
        for fila in equipos_con_partidos:
            if fila["gf"] > maximo_goles:
                maximo_goles = fila["gf"]

        nombres_goleadores = []
        for fila in equipos_con_partidos:
            if fila["gf"] == maximo_goles:
                nombres_goleadores.append(fila["nombre"])
        texto_goleador = f"{', '.join(nombres_goleadores)} ({maximo_goles} goles)"

        menor_promedio_gc = equipos_con_partidos[0]["gc"] / equipos_con_partidos[0]["pj"]
        for fila in equipos_con_partidos:
            promedio_gc = fila["gc"] / fila["pj"]
            if promedio_gc < menor_promedio_gc:
                menor_promedio_gc = promedio_gc

        nombres_mejor_arco = []
        for fila in equipos_con_partidos:
            promedio_gc = fila["gc"] / fila["pj"]
            if promedio_gc == menor_promedio_gc:
                nombres_mejor_arco.append(fila["nombre"])
        texto_mejor_arco = f"{', '.join(nombres_mejor_arco)} ({menor_promedio_gc:.2f} goles recibidos/partido)"

    texto = f"Partidos totales:{total_partidos}\nPartidos disputados:{jugados}\nPartidos pendientes:{pendientes}\n\nTotal de goles anotados:{total_goles}\nPromedio de goles por partido:{texto_promedio}\nDesviación estándar (muestral):  {texto_desviacion}\n\nEquipo más goleador:{texto_goleador}\nValla menos vencida:{texto_mejor_arco}"
    return texto


# 3. FUNCIONES PARA ACTUALIZAR LA PANTALLA
def actualizar_lista_equipos():
    lista_equipos.delete(0, tk.END)
    for nombre in equipos:
        lista_equipos.insert(tk.END, nombre)


def actualizar_tabla_partidos(id_seleccionado=None):
    for fila_id in tabla_partidos.get_children():
        tabla_partidos.delete(fila_id)

    for partido in partidos:
        if partido["jugado"]:
            marcador = f"{partido['goles_local']} - {partido['goles_visitante']}"
            estado = "Jugado"
        else:
            marcador = "Pendiente"
            estado = "Pendiente"
        tabla_partidos.insert("", tk.END, iid=str(partido["id"]), values=(partido["id"], partido["jornada"], partido["local"], partido["visitante"], marcador, estado))

    if id_seleccionado is not None:
        clave = str(id_seleccionado)
        if tabla_partidos.exists(clave):
            tabla_partidos.selection_set(clave)
            tabla_partidos.see(clave)


def actualizar_tabla_posiciones():
    for fila_id in tabla_posiciones.get_children():
        tabla_posiciones.delete(fila_id)

    posicion = 1
    for fila in calcular_tabla():
        tabla_posiciones.insert("", tk.END, values=(posicion, fila["nombre"], fila["pj"], fila["pg"], fila["pe"], fila["pp"], fila["gf"], fila["gc"], fila["dg"], fila["puntos"], f"{fila['promedio_gf']:.2f}", f"{fila['eficiencia']:.1f}%"))
        posicion = posicion + 1


def actualizar_estadisticas():
    etiqueta_estadisticas.config(text=calcular_estadisticas_torneo())


def actualizar_barra_estado():
    jugados = 0
    for partido in partidos:
        if partido["jugado"]:
            jugados = jugados + 1
    barra_estado.config(text=f"Equipos: {len(equipos)}  |  Partidos jugados: {jugados}/{len(partidos)}  |  Último resultado: {ultimo_resultado}")


def actualizar_todo(id_seleccionado=None):
    actualizar_lista_equipos()
    actualizar_tabla_partidos(id_seleccionado)
    actualizar_tabla_posiciones()
    actualizar_estadisticas()
    actualizar_barra_estado()


def limpiar_controles_marcador():
    caja_goles_local.delete(0, tk.END)
    caja_goles_visitante.delete(0, tk.END)
    etiqueta_partido.config(text="(seleccione un partido)")


def confirmar_si_hay_fixture():
    if len(partidos) > 0:
        return messagebox.askyesno("Fixture existente", "Ya existe un fixture. Si continúa, se borrará junto con los marcadores.\n¿Desea continuar?")
    return True

# 4. ACCIONES DE LOS BOTONES
def agregar_equipo():
    global ultimo_resultado
    nombre = caja_equipo.get().strip()
    if nombre == "":
        messagebox.showwarning("Aviso", "Escriba el nombre del equipo.")
        return
    for equipo in equipos:
        if equipo.lower() == nombre.lower():
            messagebox.showwarning("Aviso", "Ese equipo ya está inscrito.")
            return
    if not confirmar_si_hay_fixture():
        return
    partidos.clear()
    ultimo_resultado = "Ninguno"
    limpiar_controles_marcador()
    equipos.append(nombre)
    caja_equipo.delete(0, tk.END)
    actualizar_todo()


def eliminar_equipo():
    global ultimo_resultado
    seleccion = lista_equipos.curselection()
    if not seleccion:
        messagebox.showwarning("Aviso", "Seleccione un equipo de la lista.")
        return
    if not confirmar_si_hay_fixture():
        return
    partidos.clear()
    ultimo_resultado = "Ninguno"
    limpiar_controles_marcador()
    equipos.pop(seleccion[0])
    actualizar_todo()


def cargar_ejemplo():
    global ultimo_resultado
    if not confirmar_si_hay_fixture():
        return
    partidos.clear()
    equipos.clear()
    ejemplo = ["Estadistica", "Fisica", "Matematica", "Informatica", "Quimica", "Biologia"]
    for nombre in ejemplo:
        equipos.append(nombre)
    ultimo_resultado = "Ninguno"
    limpiar_controles_marcador()
    actualizar_todo()


def generar_fixture():
    global ultimo_resultado
    if len(equipos) < 2:
        messagebox.showwarning("Aviso", "Se necesitan al menos 2 equipos.")
        return
    if len(partidos) > 0:
        if not messagebox.askyesno("Regenerar fixture", "Ya existe un fixture. ¿Desea regenerarlo? Se reiniciarán todos los marcadores."):
            return
    partidos.clear()
    for partido in generar_rol(equipos):
        partidos.append(partido)
    ultimo_resultado = "Ninguno"
    limpiar_controles_marcador()
    actualizar_todo()


def obtener_partido_seleccionado():
    seleccion = tabla_partidos.selection()
    if not seleccion:
        return None
    id_buscado = int(seleccion[0])
    for partido in partidos:
        if partido["id"] == id_buscado:
            return partido
    return None


def registrar_resultado(partido, goles_local, goles_visitante):
    global ultimo_resultado
    partido["goles_local"] = goles_local
    partido["goles_visitante"] = goles_visitante
    partido["jugado"] = True
    ultimo_resultado = f"{partido['local']} {goles_local} - {goles_visitante} {partido['visitante']}"
    actualizar_todo(partido["id"])


def guardar_resultado():
    partido = obtener_partido_seleccionado()
    if partido is None:
        messagebox.showwarning("Aviso", "Seleccione un partido de la tabla.")
        return
    try:
        gl = int(caja_goles_local.get().strip())
        gv = int(caja_goles_visitante.get().strip())
    except ValueError:
        messagebox.showerror("Error", "Los goles deben ser números enteros.")
        return
    if gl < 0 or gv < 0:
        messagebox.showerror("Error", "Los goles no pueden ser negativos.")
        return
    registrar_resultado(partido, gl, gv)


def simular_partido():
    partido = obtener_partido_seleccionado()
    if partido is None:
        messagebox.showwarning("Aviso", "Seleccione un partido de la tabla.")
        return
    bolsa_goles = [0, 0, 1, 1, 1, 1, 2, 2, 2, 3, 3, 4, 5]
    gl = random.choice(bolsa_goles)
    gv = random.choice(bolsa_goles)
    caja_goles_local.delete(0, tk.END)
    caja_goles_local.insert(0, str(gl))
    caja_goles_visitante.delete(0, tk.END)
    caja_goles_visitante.insert(0, str(gv))
    registrar_resultado(partido, gl, gv)


def al_seleccionar_partido(evento):
    partido = obtener_partido_seleccionado()
    if partido is None:
        return
    caja_goles_local.delete(0, tk.END)
    caja_goles_visitante.delete(0, tk.END)
    if partido["jugado"]:
        caja_goles_local.insert(0, str(partido["goles_local"]))
        caja_goles_visitante.insert(0, str(partido["goles_visitante"]))
    etiqueta_partido.config(text=f"{partido['local']}  vs  {partido['visitante']}")


# 5. INTERFAZ

ventana = tk.Tk()
ventana.title("Fixture de Fútbol y Estadística de Torneo")
ventana.minsize(1020, 620)

barra_estado = tk.Label(ventana, text="", anchor="w", relief="sunken", bd=1)
barra_estado.pack(side="bottom", fill="x")

# ----- PANEL IZQUIERDO: INSCRIPCIÓN DE EQUIPOS -----
panel_izquierdo = ttk.LabelFrame(ventana, text="Inscripción de Equipos")
panel_izquierdo.pack(side="left", fill="y", padx=8, pady=8)

ttk.Label(panel_izquierdo, text="Nombre del Equipo:").pack(anchor="w", padx=8, pady=(8, 0))
caja_equipo = ttk.Entry(panel_izquierdo, width=28)
caja_equipo.pack(padx=8, pady=4)

tk.Button(panel_izquierdo, text="Agregar Equipo", command=agregar_equipo, bg="#15803D", fg="white", activebackground="#166534", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=4, cursor="hand2").pack(fill="x", padx=8, pady=2)
tk.Button(panel_izquierdo, text="Eliminar Equipo", command=eliminar_equipo, bg="#DC2626", fg="white", activebackground="#B91C1C", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=4, cursor="hand2").pack(fill="x", padx=8, pady=2)
tk.Button(panel_izquierdo, text="Cargar Ejemplo (6 Equipos)", command=cargar_ejemplo, bg="#1D4ED8", fg="white", activebackground="#1E40AF", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=4, cursor="hand2").pack(fill="x", padx=8, pady=2)

ttk.Label(panel_izquierdo, text="Equipos Inscritos:").pack(anchor="w", padx=8, pady=(10, 0))
lista_equipos = tk.Listbox(panel_izquierdo, height=15, exportselection=False)
lista_equipos.pack(fill="both", expand=True, padx=8, pady=4)

tk.Button(panel_izquierdo, text="Generar Fixture (Todos contra Todos)", command=generar_fixture, bg="#14532D", fg="white", activebackground="#166534", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=6, cursor="hand2").pack(fill="x", padx=8, pady=8)

# PANEL DERECHO (SUPERIOR E INFERIOR)
panel_derecho = tk.Frame(ventana)
panel_derecho.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=8)

# PANEL DERECHO SUPERIOR: FIXTURE Y RESULTADOS
panel_superior = ttk.LabelFrame(panel_derecho, text="Fixture y Registro de Resultados")
panel_superior.pack(fill="both", expand=True)

marco_tabla_partidos = tk.Frame(panel_superior)
marco_tabla_partidos.pack(fill="both", expand=True, padx=8, pady=4)

columnas_partidos = ("ID", "Jornada", "Local", "Visitante", "Marcador", "Estado")
anchos_partidos = (40, 70, 175, 175, 100, 90)
tabla_partidos = ttk.Treeview(marco_tabla_partidos, columns=columnas_partidos, show="headings", height=8, selectmode="browse")

for i in range(len(columnas_partidos)):
    tabla_partidos.heading(columnas_partidos[i], text=columnas_partidos[i])
    tabla_partidos.column(columnas_partidos[i], width=anchos_partidos[i], anchor="center")

barra_partidos = ttk.Scrollbar(marco_tabla_partidos, orient="vertical", command=tabla_partidos.yview)
tabla_partidos.configure(yscrollcommand=barra_partidos.set)
tabla_partidos.pack(side="left", fill="both", expand=True)
barra_partidos.pack(side="right", fill="y")
tabla_partidos.bind("<<TreeviewSelect>>", al_seleccionar_partido)

panel_controles = tk.Frame(panel_superior)
panel_controles.pack(fill="x", padx=8, pady=6)

etiqueta_partido = ttk.Label(panel_controles, text="(seleccione un partido)", width=30)
etiqueta_partido.pack(side="left")

ttk.Label(panel_controles, text="Goles Local:").pack(side="left", padx=(8, 2))
caja_goles_local = ttk.Entry(panel_controles, width=5)
caja_goles_local.pack(side="left")

ttk.Label(panel_controles, text="Goles Visitante:").pack(side="left", padx=(8, 2))
caja_goles_visitante = ttk.Entry(panel_controles, width=5)
caja_goles_visitante.pack(side="left")

tk.Button(panel_controles, text="Guardar Resultado", command=guardar_resultado, bg="#15803D", fg="white", activebackground="#166534", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=4, cursor="hand2").pack(side="left", padx=(12, 4))
tk.Button(panel_controles, text="Simular Partido", command=simular_partido, bg="#D97706", fg="white", activebackground="#B45309", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=4, cursor="hand2").pack(side="left")

# PANEL DERECHO INFERIOR: PESTAÑAS
pestanas = ttk.Notebook(panel_derecho)
pestanas.pack(fill="both", expand=True, pady=(8, 0))

pestana_posiciones = tk.Frame(pestanas)
pestanas.add(pestana_posiciones, text="Tabla de Posiciones y Rendimiento")

columnas_posiciones = ("Pos", "Equipo", "PJ", "PG", "PE", "PP", "GF", "GC", "DG", "PTS", "Prom. GF", "Eficiencia %")
tabla_posiciones = ttk.Treeview(pestana_posiciones, columns=columnas_posiciones, show="headings", height=8)

for columna in columnas_posiciones:
    tabla_posiciones.heading(columna, text=columna)
    if columna == "Equipo":
        tabla_posiciones.column(columna, width=150, anchor="w")
    elif columna == "Prom. GF" or columna == "Eficiencia %":
        tabla_posiciones.column(columna, width=85, anchor="center")
    else:
        tabla_posiciones.column(columna, width=45, anchor="center")

tabla_posiciones.pack(fill="both", expand=True, padx=4, pady=4)

pestana_estadisticas = tk.Frame(pestanas)
pestanas.add(pestana_estadisticas, text="Estadísticas del Torneo")

etiqueta_estadisticas = tk.Label(pestana_estadisticas, text="", justify="left", anchor="nw", font=("Courier New", 11))
etiqueta_estadisticas.pack(fill="both", expand=True, padx=12, pady=12)
actualizar_todo()
ventana.mainloop()