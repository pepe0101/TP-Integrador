import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os


class Conneccion():
    def __init__(self):
        # DB en la misma carpeta que este archivo
        self.base_datos = os.path.join(os.path.dirname(__file__), 'gym.db')
        self.conexion = sqlite3.connect(self.base_datos)
        self.cursor = self.conexion.cursor()

    def cerrar_con(self):
        self.conexion.commit()
        self.conexion.close()

#  para los Combo s

def listar_socios_simple():
    conn = Conneccion()
    cur = conn.cursor
    try:
        conn.cursor.execute("SELECT id, nombre || ' ' || apellido FROM socios ORDER BY nombre;")
        res = conn.cursor.fetchall()
        conn.cerrar_con()
        return res
    except:
        try:
            conn.cerrar_con()
        except:
            pass
        return []

def listar_planes_simple():
    conn = Conneccion()
    try:
        conn.cursor.execute("SELECT id, nombre_plan FROM planes ORDER BY nombre_plan;")
        res = conn.cursor.fetchall()
        conn.cerrar_con()
        return res
    except:
        try:
            conn.cerrar_con()
        except:
            pass
        return []

def listar_actividades_simple():
    conn = Conneccion()
    try:
        conn.cursor.execute("SELECT id, nombre_actividad FROM actividades ORDER BY nombre_actividad;")
        res = conn.cursor.fetchall()
        conn.cerrar_con()
        return res
    except:
        try:
            conn.cerrar_con()
        except:
            pass
        return []

class SocioManager:
    def __init__(self):
        self.items = []
        self.cargar()

    def cargar(self):
        x = listar_socios_simple()
        self.items = [{'id': 0, 'name': 'Seleccione Uno'}]
        for s in x:
            self.items.append({'id': s[0], 'name': s[1]})

    def get_nombres(self):
        return [i['name'] for i in self.items]

    def get_id_por_indice(self, idx):
        if 0 <= idx < len(self.items):
            return self.items[idx]['id']
        return None

    def get_indice_por_id(self, id_):
        for i, it in enumerate(self.items):
            if it['id'] == id_:
                return i
        return 0

class PlanManager:
    def __init__(self):
        self.items = []
        self.cargar()
    def cargar(self):
        x = listar_planes_simple()
        self.items = [{'id': 0, 'name': 'Seleccione Uno'}]
        for s in x:
            self.items.append({'id': s[0], 'name': s[1]})
    def get_nombres(self):
        return [i['name'] for i in self.items]
    def get_id_por_indice(self, idx):
        if 0 <= idx < len(self.items):
            return self.items[idx]['id']
        return None
    def get_indice_por_id(self, id_):
        for i, it in enumerate(self.items):
            if it['id'] == id_:
                return i
        return 0

class ActividadManager:
    def __init__(self):
        self.items = []
        self.cargar()
    def cargar(self):
        x = listar_actividades_simple()
        self.items = [{'id': 0, 'name': 'Seleccione Uno'}]
        for s in x:
            self.items.append({'id': s[0], 'name': s[1]})
    def get_nombres(self):
        return [i['name'] for i in self.items]
    def get_id_por_indice(self, idx):
        if 0 <= idx < len(self.items):
            return self.items[idx]['id']
        return None
    def get_indice_por_id(self, id_):
        for i, it in enumerate(self.items):
            if it['id'] == id_:
                return i
        return 0


def crear_tablas():
    conn = Conneccion()
    sql = '''
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS socios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        apellido TEXT,
        dni TEXT,
        telefono TEXT
    );

    CREATE TABLE IF NOT EXISTS planes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_plan TEXT,
        descripcion TEXT,
        duracion_meses INTEGER,
        precio REAL
    );

    CREATE TABLE IF NOT EXISTS actividades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_actividad TEXT,
        categoria TEXT,
        nivel TEXT,
        profesor TEXT
    );

    CREATE TABLE IF NOT EXISTS inscripciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        socio_id INTEGER,
        plan_id INTEGER,
        actividad_id INTEGER,
        fecha_inicio TEXT,
        FOREIGN KEY(socio_id) REFERENCES socios(id) ON DELETE CASCADE,
        FOREIGN KEY(plan_id) REFERENCES planes(id) ON DELETE CASCADE,
        FOREIGN KEY(actividad_id) REFERENCES actividades(id) ON DELETE CASCADE
    );
    '''
    try:
        conn.cursor.executescript(sql)
        conn.cerrar_con()
    except Exception as e:
        try:
            conn.cerrar_con()
        except:
            pass
        print("Error crear_tablas:", e)


class Inscripcion:
    def __init__(self, socio_id, plan_id, actividad_id, fecha_inicio):
        self.socio_id = socio_id
        self.plan_id = plan_id
        self.actividad_id = actividad_id
        self.fecha_inicio = fecha_inicio

def guardar_inscripcion(insc):
    conn = Conneccion()
    try:
        conn.cursor.execute(
            "INSERT INTO inscripciones (socio_id, plan_id, actividad_id, fecha_inicio) VALUES (?,?,?,?)",
            (insc.socio_id, insc.plan_id, insc.actividad_id, insc.fecha_inicio)
        )
        conn.cerrar_con()
    except Exception as e:
        try:
            conn.cerrar_con()
        except:
            pass
        print("guardar_inscripcion error:", e)

def listar_inscripciones():
    conn = Conneccion()
    rows = []
    try:
        conn.cursor.execute("""
            SELECT insc.id,
                   socios.nombre || ' ' || socios.apellido AS socio,
                   planes.nombre_plan AS plan,
                   actividades.nombre_actividad AS actividad,
                   insc.fecha_inicio
            FROM inscripciones insc
            LEFT JOIN socios ON socios.id = insc.socio_id
            LEFT JOIN planes ON planes.id = insc.plan_id
            LEFT JOIN actividades ON actividades.id = insc.actividad_id
            ORDER BY insc.id DESC;
        """)
        rows = conn.cursor.fetchall()
        conn.cerrar_con()
        return rows
    except Exception as e:
        try:
            conn.cerrar_con()
        except:
            pass
        print("listar_inscripciones error:", e)
        return []

def editar_inscripcion(insc, id_):
    conn = Conneccion()
    try:
        conn.cursor.execute("""
            UPDATE inscripciones
            SET socio_id = ?, plan_id = ?, actividad_id = ?, fecha_inicio = ?
            WHERE id = ?
        """, (insc.socio_id, insc.plan_id, insc.actividad_id, insc.fecha_inicio, id_))
        conn.cerrar_con()
    except Exception as e:
        try:
            conn.cerrar_con()
        except:
            pass
        print("editar_inscripcion error:", e)

def borrar_inscripcion(id_):
    conn = Conneccion()
    try:
        conn.cursor.execute("DELETE FROM inscripciones WHERE id = ?", (id_,))
        conn.cerrar_con()
    except Exception as e:
        try:
            conn.cerrar_con()
        except:
            pass
        print("borrar_inscripcion error:", e)

# Para poblar combos 
def insertar_demo_si_vacio():
    conn = Conneccion()
    try:
        cur = conn.cursor
        # Compruebo si hay socios
        conn.cursor.execute("SELECT COUNT(*) FROM socios;")
        if conn.cursor.fetchone()[0] == 0:
            conn.cursor.executemany("INSERT INTO socios (nombre,apellido,dni,telefono) VALUES (?,?,?,?)", [
                ('Juan','Perez','12345678','111-1111'),
                ('Ana','Gomez','87654321','222-2222'),
            ])
        conn.cursor.execute("SELECT COUNT(*) FROM planes;")
        if conn.cursor.fetchone()[0] == 0:
            conn.cursor.executemany("INSERT INTO planes (nombre_plan,descripcion,duracion_meses,precio) VALUES (?,?,?,?)", [
                ('Basico','Acceso gimnasio',1,300.0),
                ('Premium','Acceso + clases',3,800.0),
            ])
        conn.cursor.execute("SELECT COUNT(*) FROM actividades;")
        if conn.cursor.fetchone()[0] == 0:
            conn.cursor.executemany("INSERT INTO actividades (nombre_actividad,categoria,nivel,profesor) VALUES (?,?,?,?)", [
                ('Spinning','Cardio','Intermedio','Carlos'),
                ('Yoga','Flexibilidad','Inicial','Mariana'),
            ])
        conn.cerrar_con()
    except Exception as e:
        try:
            conn.cerrar_con()
        except:
            pass
        print("insertar_demo_si_vacio error:", e)


def barrita_menu(root):
    barra = tk.Menu(root)
    root.config(menu=barra, width=300, height=300)
    menu_inicio = tk.Menu(barra, tearoff=0)
    menu_consultas = tk.Menu(barra, tearoff=0)

    barra.add_cascade(label='Inicio', menu=menu_inicio)
    barra.add_cascade(label='Consultas', menu=menu_consultas)
    barra.add_cascade(label='Acerca de..', menu=menu_inicio)
    barra.add_cascade(label='Ayuda', menu=menu_inicio)

    # submenu inicio
    menu_inicio.add_command(label='Conectar DB', command=lambda: crear_tablas())
    menu_inicio.add_command(label='Cargar datos demo', command=lambda: (crear_tablas(), insertar_demo_si_vacio(), messagebox.showinfo("Demo","Datos demo insertados")))
    menu_inicio.add_command(label='Salir', command=root.destroy)

    # submenu consultas
    menu_consultas.add_command(label='Agregar Inscripción', command=lambda: root.event_generate("<<AbrirInscripciones>>"))
    menu_consultas.add_command(label='Modificar Inscripción')
    menu_consultas.add_command(label='Eliminar Inscripción')


class Frame(tk.Frame):
    def __init__(self, root=None):
        super().__init__(root, width=680, height=420)
        self.root = root
        self.pack()
        self.id_insc = None
        self.fondo = "#FBFCDD"
        self.config(bg=self.fondo)

        # managers
        self.socio_manager = SocioManager()
        self.plan_manager = PlanManager()
        self.actividad_manager = ActividadManager()

        self.label_form()
        self.input_form()
        self.botones_principales()
        self.mostrar_tabla()

        # menú abrir agregar
        self.root.bind("<<AbrirInscripciones>>", lambda e: self.habilitar_campos())

    def label_form(self):
        # Label
        self.label_socio = tk.Label(self, text="Socio: ")
        self.label_socio.config(font=('Arial', 12, 'bold'), bg=self.fondo, fg="#1931E8")
        self.label_socio.grid(row=0, column=0, padx=10, pady=6)

        self.label_plan = tk.Label(self, text="Plan: ")
        self.label_plan.config(font=('Arial', 12, 'bold'), bg=self.fondo, fg="#1931E8")
        self.label_plan.grid(row=1, column=0, padx=10, pady=6)

        self.label_actividad = tk.Label(self, text="Actividad: ")
        self.label_actividad.config(font=('Arial', 12, 'bold'), bg=self.fondo, fg="#1931E8")
        self.label_actividad.grid(row=2, column=0, padx=10, pady=6)

        self.label_fecha = tk.Label(self, text="Fecha inicio: ")
        self.label_fecha.config(font=('Arial', 12, 'bold'), bg=self.fondo, fg="#1931E8")
        self.label_fecha.grid(row=3, column=0, padx=10, pady=6)

    def input_form(self):
        # Combo Socio
        self.entry_socio = ttk.Combobox(self, state="readonly", width=40)
        self.entry_socio['values'] = self.socio_manager.get_nombres()
        self.entry_socio.current(0)
        self.entry_socio.config(state='disabled')
        self.entry_socio.grid(row=0, column=1, padx=10, pady=6)

        # Plan combo
        self.entry_plan = ttk.Combobox(self, state="readonly", width=40)
        self.entry_plan['values'] = self.plan_manager.get_nombres()
        self.entry_plan.current(0)
        self.entry_plan.config(state='disabled')
        self.entry_plan.grid(row=1, column=1, padx=10, pady=6)

        # Actividad combo
        self.entry_actividad = ttk.Combobox(self, state="readonly", width=40)
        self.entry_actividad['values'] = self.actividad_manager.get_nombres()
        self.entry_actividad.current(0)
        self.entry_actividad.config(state='disabled')
        self.entry_actividad.grid(row=2, column=1, padx=10, pady=6)

        # Fecha inicio (string)
        self.fecha_inicio = tk.StringVar()
        self.entry_fecha = tk.Entry(self, textvariable=self.fecha_inicio, width=43)
        self.entry_fecha.config(state='disabled')
        self.entry_fecha.grid(row=3, column=1, padx=10, pady=6)

    def botones_principales(self):
        self.btn_alta = tk.Button(self, text='Nuevo', command=self.habilitar_campos)
        self.btn_alta.config(width=20, font=('Arial', 12, 'bold'), fg ='#FFFFFF', bg='#1C500B', cursor='hand2')
        self.btn_alta.grid(row=4, column=0, padx=10, pady=12)

        self.btn_modi = tk.Button(self, text='Guardar', command=self.guardar_campos)
        self.btn_modi.config(width=20, font=('Arial', 12, 'bold'), fg ='#FFFFFF', bg='#0D2A83', cursor='hand2', state='disabled')
        self.btn_modi.grid(row=4, column=1, padx=10, pady=12)

        self.btn_cance = tk.Button(self, text='Cancelar', command=self.bloquear_campos)
        self.btn_cance.config(width=20, font=('Arial', 12, 'bold'), fg ='#FFFFFF', bg='#A90A0A', cursor='hand2', state='disabled')
        self.btn_cance.grid(row=4, column=2, padx=10, pady=12)

    def mostrar_tabla(self):
        
        self.lista = listar_inscripciones()

        
        cols = ("id","socio","plan","actividad","fecha")
        self.tabla = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c, h in zip(cols, ("ID","Socio","Plan","Actividad","Fecha inicio")):
            self.tabla.heading(c, text=h)
            self.tabla.column(c, width=120 if c!="socio" else 180, anchor="center")
        self.tabla.grid(row=6, column=0, columnspan=4, sticky='nse', padx=10, pady=10)

        
        self.scroll = ttk.Scrollbar(self, orient='vertical', command=self.tabla.yview)
        self.scroll.grid(row=6, column=4, sticky='ns')
        self.tabla.configure(yscrollcommand=self.scroll.set)

        # Insertar datos
        for item in self.lista:
            # item = (id, socio, plan, actividad, fecha)
            self.tabla.insert('', 'end', values=item)

        # Botones editar / delete
        self.btn_editar = tk.Button(self, text='Editar', command=self.editar_registro)
        self.btn_editar.config(width=20, font=('Arial', 12, 'bold'), fg ='#FFFFFF', bg='#1C500B', cursor='hand2')
        self.btn_editar.grid(row=7, column=0, padx=10, pady=8)

        self.btn_delete = tk.Button(self, text='Delete', command=self.eliminar_registro)
        self.btn_delete.config(width=20, font=('Arial', 12, 'bold'), fg ='#FFFFFF', bg='#A90A0A', cursor='hand2')
        self.btn_delete.grid(row=7, column=1, padx=10, pady=8)

        
        self.tabla.bind("<<TreeviewSelect>>", lambda e: self.cargar_seleccion())

    def cargar_seleccion(self):
        sel = self.tabla.selection()
        if not sel:
            return
        vals = self.tabla.item(sel[0])['values']
        # 
        self.id_insc = vals[0]
        # 
        self.socio_manager.cargar()
        self.plan_manager.cargar()
        self.actividad_manager.cargar()
        # buscar id x nombre
        socio_nombre = vals[1]
        plan_nombre = vals[2]
        actividad_nombre = vals[3]

        idx_s = self.socio_manager.get_nombres().index(socio_nombre) if socio_nombre in self.socio_manager.get_nombres() else 0
        idx_p = self.plan_manager.get_nombres().index(plan_nombre) if plan_nombre in self.plan_manager.get_nombres() else 0
        idx_a = self.actividad_manager.get_nombres().index(actividad_nombre) if actividad_nombre in self.actividad_manager.get_nombres() else 0

        # edición y setear valores
        self.habilitar_campos()
        self.entry_socio.current(idx_s)
        self.entry_plan.current(idx_p)
        self.entry_actividad.current(idx_a)
        self.entry_fecha.delete(0, tk.END)
        self.entry_fecha.insert(0, vals[4])
        # dejar guardar habilitado (ya lo hace habilitar_campos)

    def editar_registro(self):
       
        if not self.id_insc:
            messagebox.showwarning("Atención", "Selecciona un registro para editar")
            return
        # obtener id
        socio_id = self.socio_manager.get_id_por_indice(self.entry_socio.current())
        plan_id = self.plan_manager.get_id_por_indice(self.entry_plan.current())
        actividad_id = self.actividad_manager.get_id_por_indice(self.entry_actividad.current())
        fecha = self.entry_fecha.get()
        if not (socio_id and plan_id and actividad_id and fecha):
            messagebox.showwarning("Atención", "Completa todos los campos")
            return
        insc = Inscripcion(socio_id, plan_id, actividad_id, fecha)
        editar_inscripcion(insc, int(self.id_insc))
        messagebox.showinfo("OK", "Inscripción actualizada")
        self.refrescar_tabla()
        self.bloquear_campos()

    def eliminar_registro(self):
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning("Atención", "Selecciona un registro para eliminar")
            return
        id_ = self.tabla.item(sel[0])['values'][0]
        resp = messagebox.askyesno("Confirmar", "Desea borrar el registro ?")
        if resp:
            borrar_inscripcion(int(id_))
            messagebox.showinfo("OK", "Registro borrado")
            self.refrescar_tabla()
            self.bloquear_campos()

    def guardar_campos(self):
        # guarda nuevo o edita si hay id
        socio_id = self.socio_manager.get_id_por_indice(self.entry_socio.current())
        plan_id = self.plan_manager.get_id_por_indice(self.entry_plan.current())
        actividad_id = self.actividad_manager.get_id_por_indice(self.entry_actividad.current())
        fecha = self.entry_fecha.get()
        if not (socio_id and plan_id and actividad_id and fecha):
            messagebox.showwarning("Atención", "Completa todos los campos")
            return
        insc = Inscripcion(socio_id, plan_id, actividad_id, fecha)
        if self.id_insc is None:
            guardar_inscripcion(insc)
            messagebox.showinfo("OK", "Inscripción guardada")
        else:
            editar_inscripcion(insc, int(self.id_insc))
            messagebox.showinfo("OK", "Inscripción editada")
        self.refrescar_tabla()
        self.bloquear_campos()

    def habilitar_campos(self):
        # recargar managers antes de habilitar (por si se insertaron datos)
        self.socio_manager.cargar()
        self.plan_manager.cargar()
        self.actividad_manager.cargar()

        self.entry_socio.config(state='readonly')
        self.entry_plan.config(state='readonly')
        self.entry_actividad.config(state='readonly')
        self.entry_fecha.config(state='normal')
        self.btn_modi.config(state='normal')
        self.btn_cance.config(state='normal')
        self.btn_alta.config(state='disabled')

    def bloquear_campos(self):
        self.entry_socio.config(state='disabled')
        self.entry_plan.config(state='disabled')
        self.entry_actividad.config(state='disabled')
        self.entry_fecha.config(state='disabled')
        self.btn_modi.config(state='disabled')
        self.btn_cance.config(state='disabled')
        self.btn_alta.config(state='normal')

        # resetea campos
        self.entry_socio.current(0)
        self.entry_plan.current(0)
        self.entry_actividad.current(0)
        self.entry_fecha.delete(0, tk.END)
        self.id_insc = None

    def refrescar_tabla(self):
        # eliminar tabla antigua y volver a crearla para evitar duplicados
        try:
            self.tabla.destroy()
            self.scroll.destroy()
        except:
            pass
        self.mostrar_tabla()


def main():
    ventana = tk.Tk()
    ventana.title('Gimnasio - Inscripciones')
    ventana.resizable(0,0)

    barrita_menu(ventana)
    # crear tablas por defecto
    crear_tablas()
    # opcional: insertar demo si quieres
    # insertar_demo_si_vacio()

    app = Frame(root=ventana)
    ventana.mainloop()

if __name__ == '__main__':
    main()
