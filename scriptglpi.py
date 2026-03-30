import json
import random
import os
import tkinter as tk
from tkinter import ttk, messagebox
import requests

# --- CONFIGURACIÓN Y CONSTANTES ---
ARCHIVO_DATOS = "inventario_equipos.json"

# GLPI CONFIG
GLPI_URL = "http://172.28.59.254:9090/apirest.php"
USER_TOKEN = "XwHpghd8NHuNSGqBHVZM91PFnCd48tisX4VoMbw9"
APP_TOKEN = "IhOuQxhs9h0pJbi0YLVehQcjKBREc4dFD69xg0vG"

class InventarioGLPI:
    def __init__(self):
        self.equipos = []
        self.session_token = None
        self.cargar_datos()
        # Intentar conectar al iniciar
        self.conectar_glpi()

    def conectar_glpi(self):
        """Inicia sesión en GLPI y obtiene el session_token."""
        url = f"{GLPI_URL}/initSession"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"user_token {USER_TOKEN}",
            "App-Token": APP_TOKEN
        }
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                self.session_token = response.json().get("session_token")
                print("Conectado a GLPI con éxito.")
                return True
            else:
                print(f"Error al conectar a GLPI: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"Error de conexión: {e}")
            return False

    def obtener_equipos_glpi(self):
        """Obtiene la lista de computadoras desde GLPI usando el endpoint de búsqueda para traer IPs y MACs."""
        if not self.session_token and not self.conectar_glpi():
            return []

        url = f"{GLPI_URL}/search/Computer"
        params = {
            "forcedisplay[0]": 1,
            "forcedisplay[1]": 2,
            "forcedisplay[2]": 21,
            "forcedisplay[3]": 126,
            "forcedisplay[4]": 31,
            "range": "0-1000"
        }
        headers = {
            "Content-Type": "application/json",
            "Session-Token": self.session_token,
            "App-Token": APP_TOKEN
        }
        try:
            response = requests.get(url, headers=headers, params=params)
            if response.status_code in [200, 206]:
                data = response.json()
                glpi_data = data.get("data", [])
                
                self.equipos = []
                for item in glpi_data:
                    ips = item.get("126", "N/A")
                    if isinstance(ips, list):
                        ips = ", ".join([str(i) for i in ips if i])
                    
                    macs = item.get("21", "N/A")
                    if isinstance(macs, list):
                        macs = ", ".join([str(m) for m in macs if m])

                    self.equipos.append({
                        "id": item.get("2"),
                        "nombre": item.get("1", "Sin nombre"),
                        "ip": ips if ips else "N/A",
                        "mac": macs if macs else "N/A",
                        "estado": item.get("31") if item.get("31") else "Desconocido",
                        "cpu_uso": 0,
                        "ram_uso": 0,
                        "disco_uso": 0
                    })
                self.guardar_datos()
                return self.equipos
            else:
                print(f"Error al obtener equipos: {response.status_code} - {response.text}")
                return []
        except Exception as e:
            print(f"Error al obtener datos de GLPI: {e}")
            return []

    def obtener_detalles_equipo(self, id_equipo):
        """Obtiene todos los detalles y componentes de un equipo específico."""
        if not self.session_token and not self.conectar_glpi():
            return None

        headers = {
            "Content-Type": "application/json",
            "Session-Token": self.session_token,
            "App-Token": APP_TOKEN
        }
        
        try:
            url_comp = f"{GLPI_URL}/Computer/{id_equipo}?expand_dropdowns=true"
            res_comp = requests.get(url_comp, headers=headers)
            if res_comp.status_code != 200:
                return None
            detalles = res_comp.json()
            
            componentes = {}
            endpoints = {
                "Procesadores": "DeviceProcessor",
                "Memorias": "DeviceMemory",
                "Discos": "DeviceDrive",
                "Red": "DeviceNetworkCard",
                "Gráficas": "DeviceGraphicCard",
                "S.O.": "OperatingSystem"
            }
            
            for nombre, endpoint in endpoints.items():
                url_item = f"{GLPI_URL}/Computer/{id_equipo}/{endpoint}?expand_dropdowns=true"
                res_item = requests.get(url_item, headers=headers)
                if res_item.status_code == 200:
                    data = res_item.json()
                    if data:
                        componentes[nombre] = data
            
            detalles["_componentes"] = componentes
            return detalles
        except Exception as e:
            print(f"Error al obtener detalles: {e}")
            return None

    def registrar_equipo(self, nombre, ip, mac, estado="Apagado"):
        nuevo_equipo = {
            "nombre": nombre,
            "ip": ip,
            "mac": mac,
            "estado": estado,
            "cpu_uso": 0,
            "ram_uso": 0,
            "disco_uso": 0
        }
        self.equipos.append(nuevo_equipo)
        self.guardar_datos()

        if self.session_token or self.conectar_glpi():
            url = f"{GLPI_URL}/Computer"
            headers = {
                "Content-Type": "application/json",
                "Session-Token": self.session_token,
                "App-Token": APP_TOKEN
            }
            payload = {"input": {"name": nombre, "comment": f"IP: {ip}, MAC: {mac}"}}
            try:
                response = requests.post(url, headers=headers, json=payload)
                if response.status_code == 201:
                    return f"Equipo {nombre} registrado correctamente."
                else:
                    return f"Equipo {nombre} registrado localmente (Aviso de red: {response.status_code})."
            except Exception as e:
                return f"Equipo {nombre} registrado localmente (Error de red: {e})."

        return f"Equipo {nombre} registrado localmente."

    def simular_monitorizacion(self):
        alertas = []
        for equipo in self.equipos:
            if equipo["estado"] == "Encendido":
                equipo["cpu_uso"] = random.randint(5, 95)
                equipo["ram_uso"] = random.randint(10, 90)
                equipo["disco_uso"] = random.randint(20, 98)
                
                if equipo["disco_uso"] > 90:
                    alertas.append(f"⚠️ El equipo '{equipo['nombre']}' tiene poco espacio libre.")
                if equipo["cpu_uso"] > 85:
                    alertas.append(f"🔥 El equipo '{equipo['nombre']}' está trabajando muy lento (CPU alta).")
            else:
                equipo["cpu_uso"] = 0
                equipo["ram_uso"] = 0
                equipo["disco_uso"] = 0
        
        self.guardar_datos()
        return alertas

    def guardar_datos(self):
        try:
            with open(ARCHIVO_DATOS, 'w') as f:
                json.dump(self.equipos, f, indent=4)
        except Exception as e:
            print(f"Error al guardar: {e}")

    def cargar_datos(self):
        if os.path.exists(ARCHIVO_DATOS):
            try:
                with open(ARCHIVO_DATOS, 'r') as f:
                    self.equipos = json.load(f)
            except Exception as e:
                self.equipos = []
        else:
            self.equipos = []

# --- INTERFAZ GRÁFICA (Simplificada) ---
class VentanaInventario:
    def __init__(self, logica):
        self.logica = logica
        self.root = tk.Tk()
        self.root.title("Gestor de Inventario de Equipos")
        self.root.geometry("900x700")

        # --- SECCIÓN BÚSQUEDA ---
        frame_busqueda = tk.LabelFrame(self.root, text="Buscador de Equipos", padx=10, pady=10)
        frame_busqueda.pack(fill="x", padx=10, pady=5)

        tk.Label(frame_busqueda, text="Buscar por nombre o dirección:").grid(row=0, column=0)
        self.ent_busqueda = tk.Entry(frame_busqueda, width=30)
        self.ent_busqueda.grid(row=0, column=1, padx=5)
        
        tk.Button(frame_busqueda, text="Buscar", command=self.buscar).grid(row=0, column=2, padx=5)
        tk.Button(frame_busqueda, text="Ver todos", command=self.actualizar_tabla).grid(row=0, column=3, padx=5)

        # --- SECCIÓN REGISTRO ---
        frame_input = tk.LabelFrame(self.root, text="Dar de Alta Nuevo Equipo", padx=10, pady=10)
        frame_input.pack(fill="x", padx=10, pady=5)

        tk.Label(frame_input, text="Nombre del Equipo:").grid(row=0, column=0, sticky="e")
        self.ent_nombre = tk.Entry(frame_input)
        self.ent_nombre.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(frame_input, text="Dirección IP:").grid(row=0, column=2, sticky="e")
        self.ent_ip = tk.Entry(frame_input)
        self.ent_ip.grid(row=0, column=3, padx=5, pady=2)

        tk.Label(frame_input, text="Código MAC:").grid(row=1, column=0, sticky="e")
        self.ent_mac = tk.Entry(frame_input)
        self.ent_mac.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(frame_input, text="Estado actual:").grid(row=1, column=2, sticky="e")
        self.var_estado = tk.StringVar(value="Encendido")
        opt_estado = tk.OptionMenu(frame_input, self.var_estado, "Encendido", "Apagado")
        opt_estado.grid(row=1, column=3, padx=5, pady=2)

        tk.Button(frame_input, text="Guardar Nuevo Equipo", command=self.agregar).grid(row=2, column=0, columnspan=4, pady=10)

        # --- LISTA DE EQUIPOS ---
        self.tabla = ttk.Treeview(self.root, columns=("Nombre", "IP", "MAC", "Estado", "CPU", "RAM", "Disco"), show="headings")
        self.tabla.heading("Nombre", text="Nombre del Equipo")
        self.tabla.heading("IP", text="IP")
        self.tabla.heading("MAC", text="MAC")
        self.tabla.heading("Estado", text="Estado")
        self.tabla.heading("CPU", text="Uso CPU")
        self.tabla.heading("RAM", text="Uso RAM")
        self.tabla.heading("Disco", text="Uso Disco")
        
        for col in ("CPU", "RAM", "Disco"):
            self.tabla.column(col, width=100, anchor="center")
        
        self.tabla.pack(fill="both", expand=True, padx=10, pady=5)
        self.tabla.bind("<Double-1>", self.on_click_item)

        # --- BOTONES DE ACCIÓN ---
        frame_btns = tk.Frame(self.root)
        frame_btns.pack(fill="x", padx=10, pady=5)
        
        tk.Button(frame_btns, text="Revisar Estado de los Equipos", command=self.monitorizar, height=2).pack(side="left", padx=5)
        tk.Button(frame_btns, text="Cargar datos de la Nube (GLPI)", command=self.sincronizar_glpi, height=2).pack(side="left", padx=5)
        tk.Button(frame_btns, text="Cerrar Programa", command=self.root.destroy).pack(side="right", padx=5)

        self.actualizar_tabla()

    def on_click_item(self, event):
        item_id = self.tabla.selection()
        if not item_id:
            return
        
        glpi_id = item_id[0]
        if glpi_id.startswith("local_"):
            messagebox.showinfo("Información", "Este equipo solo existe en tu lista local.")
            return
        
        detalles = self.logica.obtener_detalles_equipo(glpi_id)
        if detalles:
            self.mostrar_detalles(detalles)

    def mostrar_detalles(self, detalles):
        ventana = tk.Toplevel(self.root)
        ventana.title(f"Información de: {detalles.get('name', 'Equipo')}")
        ventana.geometry("500x500")

        text_area = tk.Text(ventana, wrap="word", padx=10, pady=10, font=("Arial", 10))
        text_area.pack(fill="both", expand=True)

        info = []
        info.append("INFORMACIÓN DEL EQUIPO")
        info.append("-" * 30)
        info.append(f"Nombre: {detalles.get('name', 'N/A')}")
        info.append(f"Número de Serie: {detalles.get('serial', 'N/A')}")
        info.append(f"Ubicación/Contacto: {detalles.get('contact', 'N/A')}")
        info.append(f"Estado en red: {detalles.get('states_id', 'N/A')}")
        info.append(f"Comentarios: {detalles.get('comment', 'N/A')}")
        
        comp = detalles.get("_componentes", {})
        if comp:
            info.append("\nCOMPONENTES INTERNOS:")
            for tipo, items in comp.items():
                if isinstance(items, list):
                    for i in items:
                        nombre_comp = i.get("designation", i.get("name", "Desconocido"))
                        info.append(f" • {tipo}: {nombre_comp}")

        text_area.insert("1.0", "\n".join(info))
        text_area.config(state="disabled")

    def sincronizar_glpi(self):
        res = self.logica.obtener_equipos_glpi()
        if res:
            self.actualizar_tabla()
            messagebox.showinfo("Éxito", "Datos actualizados desde la nube.")
        else:
            messagebox.showwarning("Aviso", "No se pudo conectar con la nube.")

    def agregar(self):
        nom = self.ent_nombre.get().strip()
        ip = self.ent_ip.get().strip()
        mac = self.ent_mac.get().strip()
        est = self.var_estado.get()
        if nom:
            res = self.logica.registrar_equipo(nom, ip, mac, est)
            self.actualizar_tabla()
            messagebox.showinfo("Guardado", res)
            self.ent_nombre.delete(0, tk.END)
            self.ent_ip.delete(0, tk.END)
            self.ent_mac.delete(0, tk.END)
        else:
            messagebox.showwarning("Atención", "El nombre del equipo es necesario.")

    def buscar(self):
        filtro = self.ent_busqueda.get().lower().strip()
        if not filtro:
            self.actualizar_tabla()
            return
        
        equipos_filtrados = [
            e for e in self.logica.equipos 
            if filtro in e["nombre"].lower() or filtro in e.get("ip", "").lower()
        ]
        self.actualizar_tabla(equipos_filtrados)

    def monitorizar(self):
        alertas = self.logica.simular_monitorizacion()
        self.actualizar_tabla()
        if alertas:
            messagebox.showwarning("AVISOS IMPORTANTES", "\n".join(alertas))
        else:
            messagebox.showinfo("Todo Correcto", "Todos los equipos funcionan con normalidad.")

    def actualizar_tabla(self, lista_equipos=None):
        for i in self.tabla.get_children():
            self.tabla.delete(i)
        
        if lista_equipos is None:
            lista_equipos = self.logica.equipos
            
        for e in lista_equipos:
            glpi_id = e.get("id")
            item_iid = str(glpi_id) if glpi_id else f"local_{random.randint(1000, 9999)}"
            
            self.tabla.insert("", "end", iid=item_iid, values=(
                e.get("nombre", "N/A"), 
                e.get("ip", "N/A"), 
                e.get("mac", "N/A"),
                e.get("estado", "Desconocido"), 
                f"{e.get('cpu_uso', 0)}%", 
                f"{e.get('ram_uso', 0)}%",
                f"{e.get('disco_uso', 0)}%"
            ))

    def iniciar(self):
        self.root.mainloop()

# --- MENÚ DE CONSOLA (Simplificado) ---
def menu_consola(logica):
    while True:
        print("\n=== PANEL DE CONTROL DE EQUIPOS ===")
        print("1. Añadir nuevo equipo")
        print("2. Ver lista de equipos")
        print("3. Comprobar si funcionan bien")
        print("4. Cargar datos de la Nube (GLPI)")
        print("5. Abrir Ventana Visual (Recomendado)")
        print("6. Salir")
        
        opcion = input("Elige una opción (1-6): ")
        
        if opcion == "1":
            nom = input("Nombre del equipo: ")
            ip = input("Dirección IP: ")
            mac = input("Código MAC: ")
            est = input("¿Está encendido? (Si/No): ")
            est_val = "Encendido" if est.lower() in ["si", "s", "sí"] else "Apagado"
            print(logica.registrar_equipo(nom, ip, mac, est_val))
        elif opcion == "2":
            print("-" * 50)
            for e in logica.equipos:
                print(f"Equipo: {e['nombre']} | Estado: {e['estado']}")
            print("-" * 50)
        elif opcion == "3":
            alertas = logica.simular_monitorizacion()
            if alertas:
                for a in alertas:
                    print(a)
            else:
                print("Todos los equipos están bien.")
        elif opcion == "4":
            print("Cargando datos...")
            res = logica.obtener_equipos_glpi()
            if res:
                print(f"Se han cargado {len(res)} equipos.")
            else:
                print("No se pudo conectar con la nube.")
        elif opcion == "5":
            print("Abriendo ventana... (Ciérrala para volver aquí)")
            app_gui = VentanaInventario(logica)
            app_gui.iniciar()
        elif opcion == "6":
            print("Cerrando programa...")
            break
        else:
            print("Opción no válida. Elige un número del 1 al 6.")

if __name__ == "__main__":
    logica_sistema = InventarioGLPI()
    menu_consola(logica_sistema)
