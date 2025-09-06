# -*- coding: utf-8 -*-
"""
Colector y analizador de datos de la simulación epidemiológica
"""
import pandas as pd
import matplotlib.pyplot as plt
from config.constants import SUSCEPTIBLE, EXPOSED, INFECTED, RECOVERED, DEAD
from src.data.graphics_manager import graphics_manager


class DataCollector:
    """
    Recolecta y analiza datos de la simulación epidemiológica
    """
    
    def __init__(self):
        self.rows = []

    def record(self, tick, population, age_distribution):
        """Registra el estado actual de la simulación"""
        counts = {SUSCEPTIBLE: 0, EXPOSED: 0, INFECTED: 0, RECOVERED: 0, DEAD: 0}
        I_by_age = {name: 0 for name, _, _ in age_distribution}
        
        for person in population:
            counts[person.status] += 1
            if person.status == INFECTED:
                I_by_age[person.age_group] += 1
                
        row = {"tick": tick, **counts}
        for k, v in I_by_age.items():
            row[f"I_{k}"] = v
        self.rows.append(row)

    def get_dataframe(self):
        """Retorna los datos como DataFrame de pandas"""
        return pd.DataFrame(self.rows)

    def save(self, path="sim_data.csv"):
        """Guarda los datos en un archivo CSV"""
        df = self.get_dataframe()
        df.to_csv(path, index=False)
        return path

    def get_metrics(self):
        """Calcula métricas importantes de la simulación"""
        df = self.get_dataframe()
        if df.empty:
            return {}
            
        peak_infected = int(df[INFECTED].max())
        time_to_peak = int(df.loc[df[INFECTED].idxmax(), "tick"])
        total_dead = int(df[DEAD].iloc[-1])
        final_susceptible = int(df[SUSCEPTIBLE].iloc[-1])
        initial_susceptible = int(df[SUSCEPTIBLE].iloc[0])
        attack_rate = 1 - final_susceptible / initial_susceptible
        duration = int(df.index[-1])
        
        return {
            "peak_infected": peak_infected,
            "time_to_peak_tick": time_to_peak,
            "total_dead": total_dead,
            "attack_rate": attack_rate,
            "duration_ticks": duration
        }

    def plot(self, title="Curva SEIRD", use_manager=False):
        """Genera gráficos de la simulación"""
        df = self.get_dataframe()
        if df.empty:
            return None

        # Gráfico principal SEIRD
        fig = plt.figure(figsize=(12, 8))
        
        plt.subplot(2, 1, 1)
        plt.plot(df["tick"], df[SUSCEPTIBLE], label="Susceptible", color='blue')
        plt.plot(df["tick"], df[EXPOSED], label="Expuesto", color='orange')
        plt.plot(df["tick"], df[INFECTED], label="Infectado", color='red')
        plt.plot(df["tick"], df[RECOVERED], label="Recuperado", color='green')
        plt.plot(df["tick"], df[DEAD], label="Fallecido", color='black')
        
        plt.xlabel("Tiempo (ticks)")
        plt.ylabel("Número de individuos")
        plt.title(f"{title} - Curvas Epidemiológicas")
        plt.legend()
        plt.grid(True, alpha=0.3)

        # Gráfico de infectados por grupo etario
        age_columns = [col for col in df.columns if col.startswith("I_")]
        if age_columns:
            plt.subplot(2, 1, 2)
            for col in age_columns:
                age_group = col.replace("I_", "")
                plt.plot(df["tick"], df[col], label=f"Infectados {age_group}")
                
            plt.xlabel("Tiempo (ticks)")
            plt.ylabel("Infectados por grupo")
            plt.title("Infectados por Grupo Etario")
            plt.legend()
            plt.grid(True, alpha=0.3)

        plt.tight_layout()
        
        if use_manager:
            # Registrar en el gestor sin mostrar
            graphics_manager.register_figure(fig, "Curvas SEIRD Básicas", priority=1)
            return fig
        else:
            # Comportamiento original
            plt.show()
            return fig
