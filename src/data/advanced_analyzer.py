# -*- coding: utf-8 -*-
"""
Análisis avanzado de datos que incluye recovery y efectos de paredes
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from collections import defaultdict
from src.data.collector import DataCollector


class AdvancedDataAnalyzer:
    """
    Analizador avanzado de datos que incluye recovery y efectos de paredes
    """
    
    def __init__(self, simulation_engine):
        self.simulation = simulation_engine
        self.data_collector = simulation_engine.data_collector
        self.recovery_system = simulation_engine.recovery_system
        self.wall_system = simulation_engine.wall_system
    
    def plot_comprehensive_analysis(self, save_path=None, use_manager=False):
        """Genera figuras de análisis comprensivo optimizadas (solo las más útiles)"""
        if use_manager:
            # Crear solo las figuras más importantes sin redundancias
            self._create_epidemiological_figures()       # Figuras 1 y 2
            self._create_recovery_analysis_figures()      # Figuras 3 y 4
            self._create_velocity_figure()                # Figura 5 (solo velocidad)
        else:
            # Comportamiento original: figura unificada optimizada
            self._create_unified_comprehensive_figure(save_path)
    
    def _create_epidemiological_figures(self):
        """Crea figuras relacionadas con epidemiología básica (separadas)"""
        from src.data.graphics_manager import graphics_manager
        
        # Figura 1: Curvas SEIRD
        fig1 = plt.figure(figsize=(12, 6))
        ax1 = plt.subplot(1, 1, 1)
        self._plot_seird_curves(ax1)
        plt.suptitle('Curvas Epidemiológicas SEIRD', fontsize=14, fontweight='bold')
        plt.tight_layout()
        graphics_manager.register_figure(fig1, "Curvas SEIRD", priority=1)
        
        # Figura 2: Infectados por edad
        fig2 = plt.figure(figsize=(10, 6))
        ax2 = plt.subplot(1, 1, 1)
        self._plot_infections_by_age(ax2)
        plt.suptitle('Infectados por Grupo Etario', fontsize=14, fontweight='bold')
        plt.tight_layout()
        graphics_manager.register_figure(fig2, "Infectados por Edad", priority=2)
    
    def _create_recovery_analysis_figures(self):
        """Crea figuras relacionadas con análisis de recuperación (solo las más útiles)"""
        from src.data.graphics_manager import graphics_manager
        
        # Figura: Análisis de recuperación combinado
        fig2 = plt.figure(figsize=(15, 8))
        
        # Distribución de tiempos de recuperación
        ax1 = plt.subplot(1, 2, 1)
        self._plot_recovery_times_distribution(ax1)
        
        # Efectos a largo plazo por edad
        ax2 = plt.subplot(1, 2, 2)
        self._plot_long_term_effects_by_age(ax2)
        
        plt.suptitle('Análisis de Recuperación y Efectos a Largo Plazo', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        graphics_manager.register_figure(fig2, "Análisis de Recuperación", priority=3)
    
    def _create_velocity_figure(self):
        """Crea solo la figura de velocidad de propagación (Figura 5)"""
        from src.data.graphics_manager import graphics_manager
        
        # Figura: Velocidad de propagación
        fig5 = plt.figure(figsize=(12, 6))
        
        ax = plt.subplot(1, 1, 1)
        self._plot_infection_velocity(ax)
        
        plt.suptitle('Velocidad de Propagación de la Infección', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        graphics_manager.register_figure(fig5, "Velocidad de Propagación", priority=4)
    
    def _create_velocity_and_summary_figures(self):
        """Crea figura de velocidad de propagación (Figura 5 solamente)"""
        from src.data.graphics_manager import graphics_manager
        
        # Figura 5: Velocidad de propagación
        fig5 = plt.figure(figsize=(12, 6))
        
        ax = plt.subplot(1, 1, 1)
        self._plot_infection_velocity(ax)
        
        plt.suptitle('Velocidad de Propagación de la Infección', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        graphics_manager.register_figure(fig5, "Velocidad de Propagación", priority=5)
    
    def _create_unified_comprehensive_figure(self, save_path=None):
        """Crea una figura unificada compacta con las 5 gráficas esenciales"""
        fig = plt.figure(figsize=(16, 10))
        
        # Reorganizar en 2x3 para las 5 figuras esenciales
        # 1. Curvas epidemiológicas básicas
        ax1 = plt.subplot(2, 3, 1)
        self._plot_seird_curves(ax1)
        ax1.set_title('Curvas SEIRD', fontsize=10, fontweight='bold')
        
        # 2. Infectados por grupo etario
        ax2 = plt.subplot(2, 3, 2)
        self._plot_infections_by_age(ax2)
        ax2.set_title('Infectados por Edad', fontsize=10, fontweight='bold')
        
        # 3. Distribución de tiempos de recuperación
        ax3 = plt.subplot(2, 3, 3)
        self._plot_recovery_times_distribution(ax3)
        ax3.set_title('Tiempos Recuperación', fontsize=10, fontweight='bold')
        
        # 4. Efectos a largo plazo por edad
        ax4 = plt.subplot(2, 3, 4)
        self._plot_long_term_effects_by_age(ax4)
        ax4.set_title('Efectos L.P. por Edad', fontsize=10, fontweight='bold')
        
        # 5. Velocidad de propagación
        ax5 = plt.subplot(2, 3, 5)
        self._plot_infection_velocity(ax5)
        ax5.set_title('Velocidad Propagación', fontsize=10, fontweight='bold')
        
        # Posición 6 queda vacía para mejor espaciado
        
        plt.suptitle(f'Resumen Epidemiológico - Layout: {self.wall_system.get_current_layout_name()}', 
                     fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()
        return fig
    
    def _plot_seird_curves(self, ax):
        """Gráfico básico SEIRD"""
        df = self.data_collector.get_dataframe()
        if df.empty:
            return
            
        ax.plot(df["tick"], df["S"], label="Susceptible", color='blue')
        ax.plot(df["tick"], df["E"], label="Expuesto", color='orange')
        ax.plot(df["tick"], df["I"], label="Infectado", color='red')
        ax.plot(df["tick"], df["R"], label="Recuperado", color='green')
        ax.plot(df["tick"], df["D"], label="Fallecido", color='black')
        
        ax.set_title("Curvas SEIRD")
        ax.set_xlabel("Tiempo (ticks)")
        ax.set_ylabel("Individuos")
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_infections_by_age(self, ax):
        """Infectados por grupo etario"""
        df = self.data_collector.get_dataframe()
        if df.empty:
            return
            
        age_columns = [col for col in df.columns if col.startswith("I_")]
        colors = ['red', 'orange', 'yellow', 'pink']
        
        for i, col in enumerate(age_columns):
            age_group = col.replace("I_", "")
            ax.plot(df["tick"], df[col], label=f'{age_group}', 
                   color=colors[i % len(colors)])
        
        ax.set_title("Infectados por Grupo Etario")
        ax.set_xlabel("Tiempo (ticks)")
        ax.set_ylabel("Infectados")
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_recovery_times_distribution(self, ax):
        """Distribución de tiempos de recuperación"""
        recovery_times = self.recovery_system.recovery_stats["recovery_times"]
        if not recovery_times:
            ax.text(0.5, 0.5, 'No hay datos de recuperación', 
                   transform=ax.transAxes, ha='center')
            return
            
        ax.hist(recovery_times, bins=20, alpha=0.7, color='green')
        ax.set_title("Distribución Tiempos de Recuperación")
        ax.set_xlabel("Tiempo (ticks)")
        ax.set_ylabel("Frecuencia")
        ax.grid(True, alpha=0.3)
    
    def _plot_long_term_effects_by_age(self, ax):
        """Efectos a largo plazo por edad"""
        recovery_stats = self.recovery_system.get_statistics()
        age_groups = []
        recovered_counts = []
        long_term_counts = []
        
        for age_group, stats in recovery_stats["by_age_group"].items():
            age_groups.append(age_group)
            recovered_counts.append(stats["recovered"])
            long_term_counts.append(stats["long_term"])
        
        if not age_groups:
            ax.text(0.5, 0.5, 'No hay datos de recuperación', 
                   transform=ax.transAxes, ha='center')
            return
        
        x = np.arange(len(age_groups))
        width = 0.35
        
        ax.bar(x - width/2, recovered_counts, width, label='Recuperados', color='green', alpha=0.7)
        ax.bar(x + width/2, long_term_counts, width, label='Efectos L.P.', color='gray', alpha=0.7)
        
        ax.set_title("Recuperación y Efectos a Largo Plazo")
        ax.set_xlabel("Grupo Etario")
        ax.set_ylabel("Número de Personas")
        ax.set_xticks(x)
        ax.set_xticklabels(age_groups)
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_infection_velocity(self, ax):
        """Velocidad de propagación de la infección"""
        df = self.data_collector.get_dataframe()
        if df.empty or len(df) < 2:
            return
            
        # Calcular velocidad de cambio en infectados
        df['infection_velocity'] = df['I'].diff()
        
        ax.plot(df["tick"], df['infection_velocity'], color='red')
        ax.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax.set_title("Velocidad de Propagación")
        ax.set_xlabel("Tiempo (ticks)")
        ax.set_ylabel("Cambio en Infectados")
        ax.grid(True, alpha=0.3)
    
    def _plot_intervention_effectiveness(self, ax):
        """Efectividad de intervenciones"""
        # Mostrar el impacto de paredes y otras intervenciones
        interventions = []
        effectiveness = []
        
        if self.simulation.params.distancing:
            interventions.append('Distanciamiento')
            effectiveness.append(self.simulation.params.distancing_factor * 100)
        
        if self.simulation.params.quarantine:
            interventions.append('Cuarentena')
            effectiveness.append(self.simulation.params.quarantine_rate * 100)
        
        if len(self.wall_system.walls) > 0:
            interventions.append('Paredes')
            # Estimar efectividad basada en número de paredes
            effectiveness.append(min(len(self.wall_system.walls) * 10, 100))
        
        if not interventions:
            ax.text(0.5, 0.5, 'No hay intervenciones activas', 
                   transform=ax.transAxes, ha='center')
            return
        
        colors = ['blue', 'orange', 'purple']
        bars = ax.bar(interventions, effectiveness, 
                     color=colors[:len(interventions)], alpha=0.7)
        
        ax.set_title("Efectividad de Intervenciones")
        ax.set_ylabel("Efectividad (%)")
        ax.set_ylim(0, 100)
        
        # Agregar valores en las barras
        for bar, value in zip(bars, effectiveness):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                   f'{value:.1f}%', ha='center', va='bottom')
    
    def _plot_spatial_distribution(self, ax):
        """Distribución espacial final"""
        if not self.simulation.population:
            return
            
        # Agrupar por estado
        status_positions = defaultdict(lambda: {'x': [], 'y': []})
        
        for person in self.simulation.population:
            status_positions[person.status]['x'].append(person.x)
            status_positions[person.status]['y'].append(person.y)
        
        colors = {'S': 'blue', 'E': 'orange', 'I': 'red', 'R': 'green', 'D': 'black'}
        
        for status, positions in status_positions.items():
            if positions['x']:
                ax.scatter(positions['x'], positions['y'], 
                          c=colors.get(status, 'gray'), alpha=0.6, s=10, label=status)
        
        # Dibujar paredes
        for wall in self.wall_system.walls:
            color = 'purple' if wall.wall_type.value == 'solid' else 'pink'
            ax.plot([wall.x1, wall.x2], [wall.y1, wall.y2], color=color, linewidth=2)
        
        ax.set_title("Distribución Espacial Final")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.legend()
        ax.set_aspect('equal')
    
    def _plot_recovery_metrics_by_age(self, ax):
        """Métricas de recuperación por edad"""
        recovery_stats = self.recovery_system.get_statistics()
        age_groups = list(recovery_stats["by_age_group"].keys())
        avg_times = [recovery_stats["by_age_group"][ag]["avg_time"] 
                    for ag in age_groups]
        
        if not any(avg_times):
            ax.text(0.5, 0.5, 'No hay datos de tiempos de recuperación', 
                   transform=ax.transAxes, ha='center')
            return
        
        bars = ax.bar(age_groups, avg_times, color='lightgreen', alpha=0.7)
        ax.set_title("Tiempo Promedio de Recuperación")
        ax.set_xlabel("Grupo Etario")
        ax.set_ylabel("Tiempo (ticks)")
        
        # Agregar valores en las barras
        for bar, value in zip(bars, avg_times):
            if value > 0:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                       f'{value:.0f}', ha='center', va='bottom')
    
    def _plot_summary_statistics(self, ax):
        """Resumen de estadísticas clave"""
        ax.axis('off')
        
        # Recopilar estadísticas
        basic_stats = self.data_collector.get_metrics()
        recovery_stats = self.recovery_system.get_statistics()
        
        summary_text = []
        summary_text.append("ESTADÍSTICAS FINALES")
        summary_text.append("-" * 20)
        
        if basic_stats:
            summary_text.append(f"Pico infectados: {basic_stats.get('peak_infected', 'N/A')}")
            summary_text.append(f"Total fallecidos: {basic_stats.get('total_dead', 'N/A')}")
            summary_text.append(f"Tasa de ataque: {basic_stats.get('attack_rate', 0):.2%}")
        
        summary_text.append("")
        summary_text.append("RECUPERACIÓN")
        summary_text.append("-" * 12)
        summary_text.append(f"Total recuperados: {recovery_stats.get('total_recovered', 0)}")
        summary_text.append(f"Con efectos L.P.: {recovery_stats.get('long_term_effects', 0)}")
        summary_text.append(f"Reinfecciones: {recovery_stats.get('reinfections', 0)}")
        
        summary_text.append("")
        summary_text.append("ENTORNO")
        summary_text.append("-" * 8)
        summary_text.append(f"Layout: {self.wall_system.get_current_layout_name()}")
        summary_text.append(f"Número de paredes: {len(self.wall_system.walls)}")
        
        # Mostrar texto
        y_pos = 0.95
        for line in summary_text:
            ax.text(0.1, y_pos, line, transform=ax.transAxes, 
                   fontsize=10, verticalalignment='top',
                   fontweight='bold' if line.isupper() else 'normal')
            y_pos -= 0.08
    
    def export_detailed_report(self, filename="detailed_report.txt"):
        """Exporta un reporte detallado en texto"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("REPORTE DETALLADO DE SIMULACIÓN EPIDEMIOLÓGICA\n")
            f.write("=" * 50 + "\n\n")
            
            # Parámetros de simulación
            f.write("PARÁMETROS DE SIMULACIÓN\n")
            f.write("-" * 25 + "\n")
            f.write(f"Beta base: {self.simulation.params.beta_base}\n")
            f.write(f"Tiempo incubación: {self.simulation.params.incubation_time}\n")
            f.write(f"Tiempo recuperación: {self.simulation.params.recovery_time}\n")
            f.write(f"Distanciamiento: {self.simulation.params.distancing}\n")
            f.write(f"Cuarentena: {self.simulation.params.quarantine}\n")
            f.write(f"Layout de paredes: {self.wall_system.get_current_layout_name()}\n")
            f.write(f"Número de paredes: {len(self.wall_system.walls)}\n\n")
            
            # Métricas básicas
            basic_stats = self.data_collector.get_metrics()
            f.write("MÉTRICAS EPIDEMIOLÓGICAS\n")
            f.write("-" * 25 + "\n")
            for key, value in basic_stats.items():
                f.write(f"{key}: {value}\n")
            f.write("\n")
            
            # Estadísticas de recuperación
            recovery_stats = self.recovery_system.get_statistics()
            f.write("ESTADÍSTICAS DE RECUPERACIÓN\n")
            f.write("-" * 28 + "\n")
            for key, value in recovery_stats.items():
                if key != "by_age_group":
                    f.write(f"{key}: {value}\n")
            
            f.write("\nPor grupo etario:\n")
            for age_group, stats in recovery_stats["by_age_group"].items():
                f.write(f"  {age_group}: {stats}\n")
        
        print(f"Reporte detallado guardado en: {filename}")
        return filename
