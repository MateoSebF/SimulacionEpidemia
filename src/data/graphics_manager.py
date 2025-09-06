# -*- coding: utf-8 -*-
"""
Gestor centralizado de gráficas para evitar amontonamiento
"""
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk
import threading
import queue
import time


class GraphicsManager:
    """
    Gestor centralizado que organiza todas las gráficas de la simulación
    """
    
    def __init__(self):
        self.figures = []
        self.current_figure = None
        self.figure_queue = queue.Queue()
        self.show_delay = 1.5  # Segundos entre gráficas
        
    def register_figure(self, fig, title="Gráfica", priority=0):
        """Registra una figura para mostrar de forma organizada"""
        self.figures.append({
            'figure': fig,
            'title': title,
            'priority': priority
        })
        
    def show_all_organized(self, save_dir=None, create_dashboard=False):
        """Muestra todas las gráficas de forma organizada y espaciada"""
        if not self.figures:
            print("No hay gráficas para mostrar")
            return
            
        # Ordenar por prioridad
        self.figures.sort(key=lambda x: x['priority'])
        
        print(f"\n{'='*60}")
        print(f"📊 MOSTRANDO {len(self.figures)} GRÁFICAS DE FORMA ORGANIZADA")
        print(f"{'='*60}")
        
        # Crear dashboard unificado si se solicita
        if create_dashboard:
            dashboard_fig = self.create_unified_dashboard(
                save_path=f"{save_dir}/dashboard_unificado.png" if save_dir else None
            )
            if dashboard_fig:
                print(f"📋 Dashboard unificado creado")
        
        for i, fig_info in enumerate(self.figures, 1):
            fig = fig_info['figure']
            title = fig_info['title']
            
            print(f"\n🔢 [{i}/{len(self.figures)}] {title}")
            
            # Configurar posición de la ventana
            manager = fig.canvas.manager
            if hasattr(manager, 'window'):
                # Posicionar ventanas en cascada
                x_offset = (i - 1) * 50
                y_offset = (i - 1) * 50
                manager.window.wm_geometry(f"+{100 + x_offset}+{100 + y_offset}")
            
            # Guardar si se especifica directorio
            if save_dir:
                import os
                os.makedirs(save_dir, exist_ok=True)
                filename = f"{save_dir}/grafica_{i:02d}_{title.replace(' ', '_').replace('/', '_')}.png"
                fig.savefig(filename, dpi=300, bbox_inches='tight')
                print(f"   💾 Guardada en: {filename}")
            
            # Mostrar la gráfica
            plt.figure(fig.number)
            plt.show(block=False)
            
            # Pausa entre gráficas para evitar amontonamiento
            if i < len(self.figures):
                print(f"   ⏳ Esperando {self.show_delay}s antes de la siguiente...")
                time.sleep(self.show_delay)
        
        print(f"\n✅ TODAS LAS GRÁFICAS MOSTRADAS")
        print(f"💡 Presiona Ctrl+C en la terminal para cerrar todas las ventanas")
        print(f"{'='*60}")
        
        # Mantener todas las ventanas abiertas
        plt.show()
    
    def create_unified_dashboard(self, save_path=None):
        """Crea un dashboard unificado con todas las gráficas"""
        if not self.figures:
            return None
            
        # Calcular grid óptimo
        n_figs = len(self.figures)
        if n_figs <= 2:
            rows, cols = 1, n_figs
            figsize = (15, 8)
        elif n_figs <= 4:
            rows, cols = 2, 2
            figsize = (16, 12)
        elif n_figs <= 6:
            rows, cols = 2, 3
            figsize = (20, 12)
        elif n_figs <= 9:
            rows, cols = 3, 3
            figsize = (22, 16)
        else:
            rows, cols = 4, 3
            figsize = (24, 18)
        
        # Crear figura unificada
        unified_fig = plt.figure(figsize=figsize)
        unified_fig.suptitle('Dashboard Completo de Simulación SEIRD', 
                           fontsize=16, fontweight='bold', y=0.95)
        
        # Usar GridSpec para mejor control
        gs = gridspec.GridSpec(rows, cols, hspace=0.3, wspace=0.3)
        
        # Transferir cada gráfica al dashboard
        for i, fig_info in enumerate(self.figures[:rows*cols]):
            original_fig = fig_info['figure']
            title = fig_info['title']
            
            # Crear subplot en el dashboard
            ax = unified_fig.add_subplot(gs[i // cols, i % cols])
            
            # Copiar el contenido de la figura original
            self._copy_axes_content(original_fig.axes[0], ax)
            ax.set_title(title, fontsize=10, fontweight='bold')
        
        # Ajustar layout
        plt.tight_layout()
        
        # Guardar si se especifica
        if save_path:
            unified_fig.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"📊 Dashboard unificado guardado en: {save_path}")
        
        return unified_fig
    
    def _copy_axes_content(self, source_ax, target_ax):
        """Copia el contenido de un axes a otro con mejor manejo de errores"""
        try:
            # Copiar líneas (para gráficas de líneas como SEIRD)
            for line in source_ax.get_lines():
                target_ax.plot(line.get_xdata(), line.get_ydata(), 
                             color=line.get_color(), label=line.get_label(),
                             linestyle=line.get_linestyle(), 
                             linewidth=line.get_linewidth(),
                             alpha=line.get_alpha())
            
            # Copiar barras (para histogramas y gráficas de barras)
            for patch in source_ax.patches:
                if hasattr(patch, 'get_height') and hasattr(patch, 'get_x'):
                    # Es una barra - crear una nueva
                    x = patch.get_x()
                    width = patch.get_width()
                    height = patch.get_height()
                    target_ax.bar(x + width/2, height, width=width, 
                                color=patch.get_facecolor(), alpha=patch.get_alpha())
            
            # Copiar scatter plots
            for collection in source_ax.collections:
                # Manejar diferentes tipos de colecciones
                if hasattr(collection, 'get_offsets'):
                    offsets = collection.get_offsets()
                    if len(offsets) > 0:
                        colors = collection.get_facecolors()
                        sizes = collection.get_sizes() if hasattr(collection, 'get_sizes') else [20]
                        target_ax.scatter(offsets[:, 0], offsets[:, 1], 
                                        c=colors, s=sizes, alpha=collection.get_alpha())
            
            # Copiar etiquetas y configuración
            target_ax.set_xlabel(source_ax.get_xlabel(), fontsize=8)
            target_ax.set_ylabel(source_ax.get_ylabel(), fontsize=8)
            target_ax.set_title(source_ax.get_title(), fontsize=9)
            
            # Copiar límites si son válidos
            xlim = source_ax.get_xlim()
            ylim = source_ax.get_ylim()
            if xlim[0] != xlim[1]:
                target_ax.set_xlim(xlim)
            if ylim[0] != ylim[1]:
                target_ax.set_ylim(ylim)
            
            # Copiar leyenda si existe
            legend = source_ax.get_legend()
            if legend:
                target_ax.legend(fontsize=6, loc='best')
            
            # Agregar grid si existe
            if source_ax.get_gridlines():
                target_ax.grid(True, alpha=0.3)
            
            # Ajustar tamaño de ticks
            target_ax.tick_params(labelsize=7)
                
        except Exception as e:
            # Si falla la copia, mostrar información de error
            error_msg = f'Error copiando gráfica:\n{str(e)[:40]}...'
            target_ax.text(0.5, 0.5, error_msg, 
                          transform=target_ax.transAxes, ha='center', va='center',
                          fontsize=8, bbox=dict(boxstyle="round,pad=0.3", facecolor="lightcoral"))
    
    def clear_all(self):
        """Limpia todas las figuras registradas"""
        for fig_info in self.figures:
            plt.close(fig_info['figure'])
        self.figures.clear()
        
    def show_progressive(self, delay=2.0):
        """Muestra las gráficas progresivamente con delay"""
        self.show_delay = delay
        self.show_all_organized()


# Instancia global del gestor
graphics_manager = GraphicsManager()
