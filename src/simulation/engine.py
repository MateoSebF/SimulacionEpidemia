# -*- coding: utf-8 -*-
"""
Motor principal de la simulación epidemiológica SEIRD
"""
import random
from config.constants import *
from src.models.person import Person, clamp
from src.models.parameters import SimulationParams
from src.data.collector import DataCollector
from src.simulation.wall_system import WallSystem
from src.simulation.recovery_system import RecoverySystem


class SimulationEngine:
    """
    Motor principal que ejecuta la simulación epidemiológica
    """
    
    def __init__(self, params: SimulationParams, population_size, initial_infected):
        # Configurar semilla para reproducibilidad
        if params.seed is not None:
            random.seed(params.seed)
            
        self.params = params
        self.tick = 0
        self.population = []
        self.data_collector = DataCollector()
        
        # Sistemas avanzados
        self.wall_system = WallSystem()
        self.recovery_system = RecoverySystem()
        
        # Crear población inicial
        self._initialize_population(population_size, initial_infected)

    def _initialize_population(self, population_size, initial_infected):
        """Inicializa la población con individuos susceptibles e infectados"""
        for i in range(population_size):
            x = random.randint(5, ARENA_WIDTH - 5)
            y = random.randint(5, ARENA_HEIGHT - 5)
            status = INFECTED if i < initial_infected else SUSCEPTIBLE
            person = Person(x, y, status, self.params)
            self.population.append(person)

    def step(self):
        """Ejecuta un paso de la simulación"""
        # Mover individuos
        for person in self.population:
            person.move(self.params, self.wall_system)
            
        # Propagar infección
        self._spread_infection()
        
        # Actualizar estado de salud
        for person in self.population:
            person.update_health(self.params, self.recovery_system)
            
        # Recolectar datos
        self.data_collector.record(self.tick, self.population, self.params.age_distribution)
        self.tick += 1

    def _spread_infection(self):
        """Maneja la propagación de la infección entre individuos"""
        # Obtener individuos infectados (no en cuarentena) y susceptibles
        infected_individuals = [
            p for p in self.population 
            if p.status == INFECTED and not p.is_quarantined
        ]
        susceptible_individuals = [
            p for p in self.population 
            if p.status == SUSCEPTIBLE
        ]
        
        if not infected_individuals or not susceptible_individuals:
            return

        # Verificar contactos e infecciones
        for infected in infected_individuals:
            infectiousness = infected.infectiousness_multiplier()
            
            for susceptible in susceptible_individuals:
                if susceptible.status != SUSCEPTIBLE:
                    continue
                    
                # Verificar distancia de contacto (usando radio individual del infectado)
                distance_squared = (infected.x - susceptible.x)**2 + (infected.y - susceptible.y)**2
                if distance_squared >= infected.contact_radius**2:
                    continue
                    
                # Verificar efectos de paredes en la transmisión
                wall_transmission_factor = self.wall_system.get_transmission_factor(
                    infected.x, infected.y, susceptible.x, susceptible.y
                )
                if wall_transmission_factor == 0.0:
                    continue  # Pared sólida bloquea transmisión
                    
                # Calcular probabilidad de transmisión
                susceptibility = susceptible.susceptibility_multiplier()
                
                # Efectos del distanciamiento social
                if self.params.distancing:
                    infected_distancing_effect = 1.0 - (1.0 - self.params.distancing_factor) * infected.compliance
                    susceptible_distancing_effect = 1.0 - (1.0 - self.params.distancing_factor) * susceptible.compliance
                else:
                    infected_distancing_effect = susceptible_distancing_effect = 1.0
                
                # Calcular beta efectivo
                beta_effective = (self.params.beta_base * 
                                susceptibility * 
                                infectiousness * 
                                infected_distancing_effect * 
                                susceptible_distancing_effect *
                                wall_transmission_factor)  # Factor de paredes
                beta_effective = clamp(beta_effective, 0.0, 1.0)
                
                # Determinar si ocurre infección
                if random.random() < beta_effective:
                    susceptible.status = EXPOSED
                    susceptible.exposed_timer = 0

    def get_current_counts(self):
        """Obtiene los conteos actuales por estado"""
        counts = {SUSCEPTIBLE: 0, EXPOSED: 0, INFECTED: 0, RECOVERED: 0, DEAD: 0}
        for person in self.population:
            counts[person.status] += 1
        return counts

    def is_epidemic_over(self):
        """Determina si la epidemia ha terminado"""
        counts = self.get_current_counts()
        return counts[EXPOSED] == 0 and counts[INFECTED] == 0

    def get_metrics(self):
        """Obtiene las métricas de la simulación incluyendo recovery stats"""
        base_metrics = self.data_collector.get_metrics()
        recovery_metrics = self.recovery_system.get_statistics()
        
        # Combinar métricas
        combined_metrics = {**base_metrics, **recovery_metrics}
        return combined_metrics

    def save_data(self, filename="simulation_data.csv"):
        """Guarda los datos de la simulación"""
        return self.data_collector.save(filename)

    def plot_results(self, title="Simulación SEIRD", use_manager=False):
        """Genera gráficos de los resultados"""
        return self.data_collector.plot(title, use_manager=use_manager)
        
    def print_full_summary(self):
        """Imprime resumen completo incluyendo recovery"""
        print("RESUMEN COMPLETO DE LA SIMULACIÓN")
        print("="*50)
        
        # Métricas básicas
        basic_metrics = self.data_collector.get_metrics()
        print("Métricas epidemiológicas:")
        for key, value in basic_metrics.items():
            print(f"  {key}: {value}")
        
        # Estadísticas de recuperación
        self.recovery_system.print_recovery_summary()
        
        # Estadísticas de contención
        print(f"\nContención: Población mantenida dentro del área")
        print(f"Número de paredes de contención: {len(self.wall_system.walls)}")
