import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class TareaNoEncontradaError(Exception):
    """Excepción personalizada para cuando no se encuentra una tarea"""
    def __init__(self, mensaje="Tarea no encontrada"):
        self.mensaje = mensaje
        super().__init__(self.mensaje)


class Tarea:
    """Clase que representa una tarea"""
    def __init__(self, id_tarea, nombre, completada=False):
        self.id = id_tarea
        self.nombre = nombre
        self.completada = completada
    
    def to_linea(self):
        """Convierte la tarea a formato de línea para archivo"""
        return f"{self.id}|{self.nombre}|{self.completada}"
    
    @staticmethod
    def from_linea(linea):
        """Crea una tarea desde una línea del archivo"""
        partes = linea.strip().split('|')
        if len(partes) != 3:
            raise ValueError(f"Formato de línea inválido: {linea}")
        id_tarea = int(partes[0])
        nombre = partes[1]
        completada = partes[2] == 'True'
        return Tarea(id_tarea, nombre, completada)


class GestorTareas:
    """Gestiona las operaciones CRUD sobre las tareas"""
    
    def __init__(self, archivo="tareas.txt"):
        self.archivo = archivo
        self.tareas = []
        self.cargar_tareas()
    
    def cargar_tareas(self):
        """Carga las tareas desde el archivo de texto"""
        self.tareas = []
        try:
            if not os.path.exists(self.archivo):
                with open(self.archivo, 'w', encoding='utf-8') as f:
                    pass
                return
            
            with open(self.archivo, 'r', encoding='utf-8') as f:
                for linea in f:
                    if linea.strip():
                        try:
                            tarea = Tarea.from_linea(linea)
                            self.tareas.append(tarea)
                        except ValueError as e:
                            print(f"Error al leer línea: {e}")
            
        except FileNotFoundError:
            print(f"El archivo {self.archivo} no existe. Se creará uno nuevo.")
        except PermissionError:
            print(f"Error: No hay permisos para leer el archivo {self.archivo}")
        except Exception as e:
            print(f"Error inesperado al cargar tareas: {e}")
    
    def guardar_tareas(self):
        """Guarda las tareas en el archivo de texto"""
        try:
            with open(self.archivo, 'w', encoding='utf-8') as f:
                for tarea in self.tareas:
                    f.write(tarea.to_linea() + '\n')
            return True
        except PermissionError:
            return False
        except Exception as e:
            print(f"Error inesperado al guardar tareas: {e}")
            return False
    
    def obtener_nuevo_id(self):
        """Obtiene un nuevo ID único para una tarea"""
        if not self.tareas:
            return 1
        return max(tarea.id for tarea in self.tareas) + 1
    
    def agregar_tarea(self, nombre):
        """Agrega una nueva tarea"""
        if not nombre or not nombre.strip():
            raise ValueError("El nombre de la tarea no puede estar vacío")
        
        nuevo_id = self.obtener_nuevo_id()
        nueva_tarea = Tarea(nuevo_id, nombre.strip(), False)
        self.tareas.append(nueva_tarea)
        
        if self.guardar_tareas():
            return nueva_tarea
        else:
            self.tareas.remove(nueva_tarea)
            raise Exception("No se pudo guardar la tarea en el archivo")
    
    def obtener_tareas(self):
        """Devuelve la lista de tareas"""
        return self.tareas
    
    def buscar_tarea_por_id(self, id_tarea):
        """Busca una tarea por su ID"""
        for tarea in self.tareas:
            if tarea.id == id_tarea:
                return tarea
        return None
    
    def actualizar_tarea(self, id_tarea, nombre=None, completada=None):
        """Actualiza una tarea existente"""
        tarea = self.buscar_tarea_por_id(id_tarea)
        
        if tarea is None:
            raise TareaNoEncontradaError(f"No existe tarea con ID: {id_tarea}")
        
        if nombre is not None and nombre.strip():
            tarea.nombre = nombre.strip()
        
        if completada is not None:
            tarea.completada = completada
        
        if self.guardar_tareas():
            return tarea
        else:
            raise Exception("No se pudo guardar la actualización")
    
    def eliminar_tarea(self, id_tarea):
        """Elimina una tarea por su ID"""
        tarea = self.buscar_tarea_por_id(id_tarea)
        
        if tarea is None:
            raise TareaNoEncontradaError(f"No existe tarea con ID: {id_tarea}")
        
        self.tareas.remove(tarea)
        
        if self.guardar_tareas():
            return True
        else:
            self.tareas.append(tarea)
            raise Exception("No se pudo guardar la eliminación")


class AplicacionTareas:
    """Aplicación gráfica para Windows"""
    
    def __init__(self):
        self.ventana = tk.Tk()
        self.ventana.title("Gestor de Tareas")
        self.ventana.geometry("700x500")
        self.ventana.resizable(True, True)
        
        # Configurar estilo
        self.estilo = ttk.Style()
        self.estilo.theme_use('clam')
        
        # Inicializar gestor
        self.gestor = GestorTareas()
        
        # Configurar interfaz
        self.configurar_interfaz()
        
        # Cargar tareas iniciales
        self.actualizar_lista()
        
        # Manejar cierre de ventana
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
    
    def configurar_interfaz(self):
        """Configura todos los elementos de la interfaz"""
        
        # Frame principal
        main_frame = ttk.Frame(self.ventana, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.ventana.columnconfigure(0, weight=1)
        self.ventana.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Título
        titulo = ttk.Label(main_frame, text="📋 GESTOR DE TAREAS", 
                          font=('Arial', 16, 'bold'))
        titulo.grid(row=0, column=0, pady=10)
        
        # Frame de botones
        frame_botones = ttk.Frame(main_frame)
        frame_botones.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Botones
        btn_agregar = ttk.Button(frame_botones, text="➕ Agregar Tarea", 
                                 command=self.agregar_tarea)
        btn_agregar.grid(row=0, column=0, padx=5)
        
        btn_completar = ttk.Button(frame_botones, text="✓ Marcar Completada", 
                                   command=self.marcar_completada)
        btn_completar.grid(row=0, column=1, padx=5)
        
        btn_editar = ttk.Button(frame_botones, text="✏ Editar Tarea", 
                                command=self.editar_tarea)
        btn_editar.grid(row=0, column=2, padx=5)
        
        btn_eliminar = ttk.Button(frame_botones, text="🗑 Eliminar Tarea", 
                                  command=self.eliminar_tarea)
        btn_eliminar.grid(row=0, column=3, padx=5)
        
        btn_actualizar = ttk.Button(frame_botones, text="🔄 Actualizar", 
                                    command=self.actualizar_lista)
        btn_actualizar.grid(row=0, column=4, padx=5)
        
        # Frame de búsqueda
        frame_busqueda = ttk.Frame(main_frame)
        frame_busqueda.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(frame_busqueda, text="Buscar:").grid(row=0, column=0, padx=5)
        self.busqueda_var = tk.StringVar()
        self.busqueda_var.trace('w', lambda *args: self.actualizar_lista())
        entrada_busqueda = ttk.Entry(frame_busqueda, textvariable=self.busqueda_var, width=40)
        entrada_busqueda.grid(row=0, column=1, padx=5)
        
        # Treeview para mostrar tareas
        frame_lista = ttk.Frame(main_frame)
        frame_lista.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        frame_lista.columnconfigure(0, weight=1)
        frame_lista.rowconfigure(0, weight=1)
        
        # Scrollbars
        scroll_y = ttk.Scrollbar(frame_lista)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        scroll_x = ttk.Scrollbar(frame_lista, orient=tk.HORIZONTAL)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview
        self.tree = ttk.Treeview(frame_lista, 
                                 columns=('ID', 'Estado', 'Tarea'), 
                                 show='headings',
                                 yscrollcommand=scroll_y.set,
                                 xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        
        # Configurar columnas
        self.tree.heading('ID', text='ID')
        self.tree.heading('Estado', text='Estado')
        self.tree.heading('Tarea', text='Tarea')
        
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Estado', width=100, anchor='center')
        self.tree.column('Tarea', width=500, anchor='w')
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Etiqueta de estadísticas
        self.stats_label = ttk.Label(main_frame, text="", font=('Arial', 10))
        self.stats_label.grid(row=4, column=0, pady=5)
    
    def actualizar_lista(self):
        """Actualiza la lista de tareas en el Treeview"""
        # Limpiar lista actual
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Obtener tareas
        tareas = self.gestor.obtener_tareas()
        busqueda = self.busqueda_var.get().lower()
        
        # Filtrar tareas
        if busqueda:
            tareas = [t for t in tareas if busqueda in t.nombre.lower()]
        
        # Agregar tareas al treeview
        for tarea in tareas:
            estado = "✓ Completada" if tarea.completada else "✗ Pendiente"
            # Color según estado
            tag = 'completada' if tarea.completada else 'pendiente'
            self.tree.insert('', tk.END, values=(tarea.id, estado, tarea.nombre), tags=(tag,))
        
        # Configurar colores
        self.tree.tag_configure('completada', foreground='green')
        self.tree.tag_configure('pendiente', foreground='red')
        
        # Actualizar estadísticas
        total = len(self.gestor.obtener_tareas())
        completadas = sum(1 for t in self.gestor.obtener_tareas() if t.completada)
        pendientes = total - completadas
        self.stats_label.config(text=f"📊 Total: {total} | ✓ Completadas: {completadas} | ✗ Pendientes: {pendientes}")
    
    def agregar_tarea(self):
        """Agrega una nueva tarea"""
        try:
            nombre = simpledialog.askstring("Agregar Tarea", "Nombre de la tarea:", parent=self.ventana)
            
            if nombre:
                self.gestor.agregar_tarea(nombre)
                self.actualizar_lista()
                messagebox.showinfo("Éxito", "Tarea agregada correctamente")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo agregar la tarea: {e}")
    
    def marcar_completada(self):
        """Marca una tarea como completada"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una tarea primero")
            return
        
        try:
            # Obtener ID de la tarea seleccionada
            valores = self.tree.item(seleccion[0])['values']
            id_tarea = valores[0]
            
            # Confirmar
            if messagebox.askyesno("Confirmar", f"¿Marcar tarea '{valores[2]}' como completada?"):
                self.gestor.actualizar_tarea(id_tarea, completada=True)
                self.actualizar_lista()
                messagebox.showinfo("Éxito", "Tarea marcada como completada")
        except TareaNoEncontradaError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo completar la tarea: {e}")
    
    def editar_tarea(self):
        """Edita el nombre de una tarea"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una tarea primero")
            return
        
        try:
            valores = self.tree.item(seleccion[0])['values']
            id_tarea = valores[0]
            nombre_actual = valores[2]
            
            nuevo_nombre = simpledialog.askstring("Editar Tarea", 
                                                  "Nuevo nombre:", 
                                                  initialvalue=nombre_actual,
                                                  parent=self.ventana)
            
            if nuevo_nombre and nuevo_nombre != nombre_actual:
                self.gestor.actualizar_tarea(id_tarea, nombre=nuevo_nombre)
                self.actualizar_lista()
                messagebox.showinfo("Éxito", "Tarea actualizada correctamente")
        except TareaNoEncontradaError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo editar la tarea: {e}")
    
    def eliminar_tarea(self):
        """Elimina una tarea"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una tarea primero")
            return
        
        try:
            valores = self.tree.item(seleccion[0])['values']
            id_tarea = valores[0]
            nombre = valores[2]
            
            if messagebox.askyesno("Confirmar Eliminación", 
                                   f"¿Está seguro de eliminar la tarea:\n'{nombre}'?"):
                self.gestor.eliminar_tarea(id_tarea)
                self.actualizar_lista()
                messagebox.showinfo("Éxito", "Tarea eliminada correctamente")
        except TareaNoEncontradaError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar la tarea: {e}")
    
    def cerrar_aplicacion(self):
        """Cierra la aplicación"""
        if messagebox.askokcancel("Salir", "¿Desea salir de la aplicación?"):
            self.ventana.destroy()
    
    def ejecutar(self):
        """Ejecuta la aplicación"""
        self.ventana.mainloop()


# Punto de entrada
if __name__ == "__main__":
    app = AplicacionTareas()
    app.ejecutar()