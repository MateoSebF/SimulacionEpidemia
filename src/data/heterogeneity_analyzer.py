# -*- coding: utf-8 -*-
"""
Análisis de heterogeneidad intra-grupo para la simulación epidemiológica
"""
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
from config.constants import AGE_PROFILES
from src.data.graphics_manager import graphics_manager


class HeterogeneityAnalyzer:
    """
    Analiza y visualiza la heterogeneidad intra-grupo en la población
    """
    
    def __init__(self, population):
        self.population = population
        
    def analyze_population_heterogeneity(self):
        """Analiza la heterogeneidad de la población actual"""
        data_by_age = defaultdict(lambda: defaultdict(list))
        
        for person in self.population:
            age_group = person.age_group
            data_by_age[age_group]['susceptibility'].append(person.base_susceptibility)
            data_by_age[age_group]['ifr'].append(person.base_ifr)
            data_by_age[age_group]['p_asymptomatic'].append(person.p_asymptomatic_individual)
            data_by_age[age_group]['contact_radius'].append(person.contact_radius)
            data_by_age[age_group]['compliance'].append(person.compliance)
            
            if person.vaccinated:
                data_by_age[age_group]['vaccine_susc_reduction'].append(person.vaccine_susc_reduction)
                data_by_age[age_group]['vaccine_ifr_reduction'].append(person.vaccine_ifr_reduction)
                data_by_age[age_group]['vaccine_infectiousness_reduction'].append(person.vaccine_infectiousness_reduction)
        
        return data_by_age
    
    def plot_heterogeneity_distributions(self, save_path=None, use_manager=False):
        """Genera gráficos de las distribuciones de heterogeneidad"""
        data = self.analyze_population_heterogeneity()
        
        # Configurar la figura
        fig, axes = plt.subplots(3, 2, figsize=(15, 18))
        fig.suptitle('Heterogeneidad Intra-Grupo Etario', fontsize=16, fontweight='bold')
        
        # Variables a graficar
        variables = [
            ('susceptibility', 'Susceptibilidad'),
            ('ifr', 'IFR'),
            ('p_asymptomatic', 'P(Asintomático)'),
            ('contact_radius', 'Radio de Contacto'),
            ('compliance', 'Cumplimiento'),
            ('vaccine_susc_reduction', 'Reducción Suscept. (Vacuna)')
        ]
        
        colors = ['blue', 'orange', 'green', 'red']
        age_groups = sorted(data.keys())
        
        for idx, (var_key, var_name) in enumerate(variables):
            row, col = idx // 2, idx % 2
            ax = axes[row, col]
            
            for i, age_group in enumerate(age_groups):
                if var_key in data[age_group] and len(data[age_group][var_key]) > 0:
                    values = data[age_group][var_key]
                    ax.hist(values, bins=20, alpha=0.6, label=f'{age_group}', 
                           color=colors[i % len(colors)], density=True)
            
            ax.set_title(f'Distribución de {var_name}')
            ax.set_xlabel(var_name)
            ax.set_ylabel('Densidad')
            ax.legend()
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        if use_manager:
            # Registrar en el gestor sin mostrar
            graphics_manager.register_figure(fig, "Análisis de Heterogeneidad", priority=3)
            return fig
        else:
            # Comportamiento original
            plt.show()
            return fig
    
    def get_heterogeneity_stats(self):
        """Obtiene estadísticas descriptivas de la heterogeneidad"""
        data = self.analyze_population_heterogeneity()
        stats = {}
        
        for age_group in data:
            stats[age_group] = {}
            for variable in data[age_group]:
                values = data[age_group][variable]
                if len(values) > 0:
                    stats[age_group][variable] = {
                        'mean': np.mean(values),
                        'std': np.std(values),
                        'min': np.min(values),
                        'max': np.max(values),
                        'median': np.median(values),
                        'count': len(values)
                    }
        
        return stats
    
    def print_heterogeneity_summary(self):
        """Imprime un resumen de la heterogeneidad poblacional"""
        stats = self.get_heterogeneity_stats()
        
        print("\n" + "="*60)
        print("RESUMEN DE HETEROGENEIDAD POBLACIONAL")
        print("="*60)
        
        for age_group in sorted(stats.keys()):
            print(f"\nGrupo etario: {age_group}")
            print("-" * 40)
            
            group_stats = stats[age_group]
            
            # Variables principales
            main_vars = ['susceptibility', 'ifr', 'p_asymptomatic', 'contact_radius', 'compliance']
            
            for var in main_vars:
                if var in group_stats:
                    s = group_stats[var]
                    print(f"{var.replace('_', ' ').title():20s}: "
                          f"μ={s['mean']:.4f}, σ={s['std']:.4f}, "
                          f"rango=[{s['min']:.4f}, {s['max']:.4f}]")
            
            # Variables de vacunación (si hay vacunados)
            vac_vars = ['vaccine_susc_reduction', 'vaccine_ifr_reduction', 'vaccine_infectiousness_reduction']
            vac_count = sum(1 for var in vac_vars if var in group_stats)
            
            if vac_count > 0:
                print(f"{'Vacunados en grupo':20s}: {group_stats[vac_vars[0]]['count']} personas")
                for var in vac_vars:
                    if var in group_stats:
                        s = group_stats[var]
                        print(f"  {var.replace('vaccine_', '').replace('_', ' ').title():18s}: "
                              f"μ={s['mean']:.4f}, σ={s['std']:.4f}")
        
        print("\n" + "="*60)
    
    def compare_with_theoretical(self):
        """Compara las distribuciones observadas con las teóricas"""
        data = self.analyze_population_heterogeneity()
        
        print("\n" + "="*70)
        print("COMPARACIÓN CON DISTRIBUCIONES TEÓRICAS")
        print("="*70)
        
        for age_group in sorted(data.keys()):
            print(f"\nGrupo: {age_group}")
            print("-" * 50)
            
            theoretical = AGE_PROFILES[age_group]
            observed = self.get_heterogeneity_stats()[age_group]
            
            # Comparar parámetros principales
            comparisons = [
                ('susceptibility', 'susc_mu', 'susc_sigma'),
                ('ifr', 'ifr_base_mu', 'ifr_base_sigma'),
                ('p_asymptomatic', 'p_asym_mu', 'p_asym_sigma'),
                ('contact_radius', 'contact_radius_mu', 'contact_radius_sigma'),
                ('compliance', 'compliance_mu', 'compliance_sigma')
            ]
            
            for obs_key, theo_mu_key, theo_sigma_key in comparisons:
                if obs_key in observed:
                    obs_mean = observed[obs_key]['mean']
                    obs_std = observed[obs_key]['std']
                    theo_mean = theoretical[theo_mu_key]
                    theo_std = theoretical[theo_sigma_key]
                    
                    print(f"{obs_key.replace('_', ' ').title():15s}: "
                          f"Obs(μ={obs_mean:.4f}, σ={obs_std:.4f}) vs "
                          f"Teo(μ={theo_mean:.4f}, σ={theo_std:.4f})")
        
        print("\n" + "="*70)
