# -*- coding: utf-8 -*-
"""
Sistema de recuperación avanzado con efectos a largo plazo
"""
import random
import math
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional
from config.constants import AGE_PROFILES


class RecoveryStatus(Enum):
    """Estados de recuperación"""
    NORMAL = "normal"                    # Recuperación normal
    SLOW = "slow"                       # Recuperación lenta
    LONG_TERM_EFFECTS = "long_term"     # Efectos a largo plazo
    REINFECTION_RISK = "reinfection"    # Riesgo de reinfección


@dataclass
class RecoveryProfile:
    """Perfil de recuperación individual"""
    base_recovery_time: int
    recovery_multiplier: float
    long_term_probability: float
    reinfection_probability: float
    mobility_reduction: float
    
    def calculate_recovery_time(self) -> int:
        """Calcula el tiempo real de recuperación"""
        # Usar distribución normal para variabilidad
        time = random.gauss(self.base_recovery_time, self.base_recovery_time * 0.2)
        time *= self.recovery_multiplier
        return max(50, int(time))  # Mínimo 50 ticks


class RecoverySystem:
    """
    Sistema avanzado de recuperación con efectos a largo plazo
    """
    
    def __init__(self):
        # Perfiles de recuperación por grupo etario
        self.recovery_profiles = {
            "0-17": RecoveryProfile(
                base_recovery_time=300,      # Recuperación rápida
                recovery_multiplier=0.8,     # 20% más rápido
                long_term_probability=0.05,  # 5% efectos a largo plazo
                reinfection_probability=0.15, # 15% riesgo reinfección
                mobility_reduction=0.1       # Reducción mínima de movilidad
            ),
            "18-49": RecoveryProfile(
                base_recovery_time=500,      # Recuperación normal
                recovery_multiplier=1.0,     # Tiempo base
                long_term_probability=0.12,  # 12% efectos a largo plazo
                reinfection_probability=0.10, # 10% riesgo reinfección
                mobility_reduction=0.2       # Reducción moderada
            ),
            "50-64": RecoveryProfile(
                base_recovery_time=700,      # Recuperación más lenta
                recovery_multiplier=1.3,     # 30% más lento
                long_term_probability=0.20,  # 20% efectos a largo plazo
                reinfection_probability=0.08, # 8% riesgo reinfección
                mobility_reduction=0.3       # Reducción considerable
            ),
            "65+": RecoveryProfile(
                base_recovery_time=900,      # Recuperación muy lenta
                recovery_multiplier=1.6,     # 60% más lento
                long_term_probability=0.35,  # 35% efectos a largo plazo
                reinfection_probability=0.05, # 5% riesgo reinfección
                mobility_reduction=0.4       # Reducción alta
            )
        }
        
        # Tracking de estadísticas
        self.recovery_stats = {
            "total_recovered": 0,
            "long_term_effects": 0,
            "reinfections": 0,
            "by_age_group": {
                "0-17": {"recovered": 0, "long_term": 0, "avg_time": 0},
                "18-49": {"recovered": 0, "long_term": 0, "avg_time": 0},
                "50-64": {"recovered": 0, "long_term": 0, "avg_time": 0},
                "65+": {"recovered": 0, "long_term": 0, "avg_time": 0}
            },
            "recovery_times": []
        }
        
        # Inmunidad temporal (en ticks)
        self.immunity_duration = {
            "0-17": 3000,   # ~50 segundos a 60 FPS
            "18-49": 4000,  # ~67 segundos
            "50-64": 5000,  # ~83 segundos
            "65+": 6000     # ~100 segundos
        }
    
    def process_recovery(self, person, recovery_time: int) -> bool:
        """
        Procesa la recuperación de una persona
        Retorna True si la persona se recupera
        """
        if not hasattr(person, 'recovery_profile'):
            # Asignar perfil de recuperación si no existe
            profile = self.recovery_profiles[person.age_group]
            person.recovery_time_target = profile.calculate_recovery_time()
            person.recovery_profile = profile
            person.has_long_term_effects = False
            person.immunity_timer = 0
            person.original_speed_x = person.vx
            person.original_speed_y = person.vy
        
        # Verificar si es momento de recuperarse
        if person.infection_timer >= person.recovery_time_target:
            # Determinar si tendrá efectos a largo plazo
            if random.random() < person.recovery_profile.long_term_probability:
                person.has_long_term_effects = True
                # Reducir movilidad permanentemente
                reduction = person.recovery_profile.mobility_reduction
                person.vx *= (1 - reduction)
                person.vy *= (1 - reduction)
                self.recovery_stats["long_term_effects"] += 1
                self.recovery_stats["by_age_group"][person.age_group]["long_term"] += 1
            
            # Iniciar inmunidad temporal
            person.immunity_timer = self.immunity_duration[person.age_group]
            
            # Actualizar estadísticas
            self.recovery_stats["total_recovered"] += 1
            self.recovery_stats["by_age_group"][person.age_group]["recovered"] += 1
            self.recovery_stats["recovery_times"].append(person.infection_timer)
            
            # Calcular tiempo promedio de recuperación por grupo
            group_stats = self.recovery_stats["by_age_group"][person.age_group]
            if group_stats["recovered"] > 0:
                total_times = sum(t for t in self.recovery_stats["recovery_times"] 
                                if hasattr(person, 'age_group') and person.age_group == person.age_group)
                group_stats["avg_time"] = total_times / group_stats["recovered"]
            
            return True
        
        return False
    
    def update_immunity(self, person):
        """Actualiza el estado de inmunidad temporal"""
        if hasattr(person, 'immunity_timer') and person.immunity_timer > 0:
            person.immunity_timer -= 1
            
            # Verificar si la inmunidad ha expirado
            if person.immunity_timer <= 0:
                # Posible reinfección
                profile = self.recovery_profiles[person.age_group]
                if random.random() < profile.reinfection_probability:
                    person.status = "S"  # Vuelve a ser susceptible
                    self.recovery_stats["reinfections"] += 1
                    # Limpiar efectos de recuperación
                    if hasattr(person, 'recovery_profile'):
                        delattr(person, 'recovery_profile')
                        delattr(person, 'recovery_time_target')
    
    def get_recovery_factor_for_age(self, age_group: str) -> float:
        """Obtiene el factor de recuperación para un grupo etario"""
        return self.recovery_profiles.get(age_group, self.recovery_profiles["18-49"]).recovery_multiplier
    
    def get_statistics(self) -> Dict:
        """Obtiene estadísticas detalladas del sistema de recuperación"""
        stats = self.recovery_stats.copy()
        
        # Calcular estadísticas adicionales
        if self.recovery_stats["recovery_times"]:
            stats["avg_recovery_time"] = sum(self.recovery_stats["recovery_times"]) / len(self.recovery_stats["recovery_times"])
            stats["min_recovery_time"] = min(self.recovery_stats["recovery_times"])
            stats["max_recovery_time"] = max(self.recovery_stats["recovery_times"])
        else:
            stats["avg_recovery_time"] = 0
            stats["min_recovery_time"] = 0
            stats["max_recovery_time"] = 0
        
        # Porcentajes
        if stats["total_recovered"] > 0:
            stats["long_term_percentage"] = (stats["long_term_effects"] / stats["total_recovered"]) * 100
            stats["reinfection_rate"] = (stats["reinfections"] / stats["total_recovered"]) * 100
        else:
            stats["long_term_percentage"] = 0
            stats["reinfection_rate"] = 0
        
        return stats
    
    def reset_statistics(self):
        """Reinicia las estadísticas"""
        self.recovery_stats = {
            "total_recovered": 0,
            "long_term_effects": 0,
            "reinfections": 0,
            "by_age_group": {
                "0-17": {"recovered": 0, "long_term": 0, "avg_time": 0},
                "18-49": {"recovered": 0, "long_term": 0, "avg_time": 0},
                "50-64": {"recovered": 0, "long_term": 0, "avg_time": 0},
                "65+": {"recovered": 0, "long_term": 0, "avg_time": 0}
            },
            "recovery_times": []
        }
    
    def print_recovery_summary(self):
        """Imprime un resumen de las estadísticas de recuperación"""
        stats = self.get_statistics()
        
        print("\n" + "="*60)
        print("ESTADÍSTICAS DE RECUPERACIÓN AVANZADA")
        print("="*60)
        
        print(f"Total recuperados: {stats['total_recovered']}")
        print(f"Con efectos a largo plazo: {stats['long_term_effects']} ({stats['long_term_percentage']:.1f}%)")
        print(f"Reinfecciones: {stats['reinfections']} ({stats['reinfection_rate']:.1f}%)")
        print(f"Tiempo promedio de recuperación: {stats['avg_recovery_time']:.1f} ticks")
        print(f"Rango de tiempos: {stats['min_recovery_time']}-{stats['max_recovery_time']} ticks")
        
        print("\nPor grupo etario:")
        print("-" * 40)
        for age_group, group_stats in stats["by_age_group"].items():
            print(f"{age_group:6s}: {group_stats['recovered']:3d} recuperados, "
                  f"{group_stats['long_term']:2d} con efectos largo plazo, "
                  f"tiempo promedio: {group_stats['avg_time']:.1f}")
        
        print("="*60)
