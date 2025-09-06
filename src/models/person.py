# -*- coding: utf-8 -*-
"""
Modelo de persona en la simulación epidemiológica
"""
import random
import math
import pygame
from config.constants import *
from src.models.parameters import SimulationParams


def clamp(v, lo, hi):
    """Limita un valor entre un mínimo y máximo"""
    return max(lo, min(hi, v))


def sample_age_group(age_distribution):
    """Selecciona un grupo etario basado en la distribución proporcionada"""
    r = random.random()
    acc = 0.0
    for name, p, (a, b) in age_distribution:
        acc += p
        if r <= acc:
            return name, random.randint(a, b)
    name, _, (a, b) = age_distribution[-1]
    return name, random.randint(a, b)


class Person:
    """
    Representa un individuo en la simulación epidemiológica con heterogeneidad intra-grupo
    """
    
    def __init__(self, x, y, status, params: SimulationParams):
        self.x = x
        self.y = y
        self.status = status
        self.infection_timer = 0
        self.exposed_timer = 0
        self.is_quarantined = False

        # Edad y características demográficas
        self.age_group, self.age = sample_age_group(params.age_distribution)
        prof = AGE_PROFILES[self.age_group]
        
        # === HETEROGENEIDAD INDIVIDUAL ===
        # Susceptibilidad individual
        self.base_susceptibility = max(0.1, random.gauss(prof["susc_mu"], prof["susc_sigma"]))
        
        # IFR individual
        self.base_ifr = max(0.0001, random.gauss(prof["ifr_base_mu"], prof["ifr_base_sigma"]))
        
        # Probabilidad de ser asintomático
        self.p_asymptomatic_individual = clamp(
            random.gauss(prof["p_asym_mu"], prof["p_asym_sigma"]), 0.05, 0.95
        )
        
        # Radio de contacto individual
        self.contact_radius = max(3.0, random.gauss(prof["contact_radius_mu"], prof["contact_radius_sigma"]))
        
        # Cumplimiento individual a medidas de salud pública
        self.compliance = clamp(
            random.gauss(prof["compliance_mu"], prof["compliance_sigma"]), 
            0.0, 1.0
        )
        
        # Velocidad según edad (mantenemos la lógica original)
        speed = random.gauss(prof["speed_mu"], prof["speed_sigma"])
        speed = clamp(speed, 0.3, 2.5)
        ang = random.uniform(0, 2*math.pi)
        self.vx = math.cos(ang) * speed
        self.vy = math.sin(ang) * speed

        # Comorbilidad y vacunación
        self.has_comorbidity = random.random() < params.p_comorbid_by_age[self.age_group]
        self.vaccinated = random.random() < params.p_vaccinated_by_age[self.age_group]
        
        # Eficacia vacunal individual (si está vacunado)
        if self.vaccinated:
            self.vaccine_susc_reduction = clamp(
                random.gauss(VACCINE_SUSC_REDUCTION_MU, VACCINE_SUSC_REDUCTION_SIGMA), 0.1, 0.9
            )
            self.vaccine_ifr_reduction = clamp(
                random.gauss(VACCINE_IFR_REDUCTION_MU, VACCINE_IFR_REDUCTION_SIGMA), 0.1, 0.9
            )
            self.vaccine_infectiousness_reduction = clamp(
                random.gauss(VACCINE_INFECTIOUSNESS_REDUCTION_MU, VACCINE_INFECTIOUSNESS_REDUCTION_SIGMA), 0.1, 0.8
            )
        else:
            self.vaccine_susc_reduction = 0.0
            self.vaccine_ifr_reduction = 0.0
            self.vaccine_infectiousness_reduction = 0.0

        # Tipo clínico al infectarse (se determinará cuando se infecte)
        self.is_asymptomatic = False

    def susceptibility_multiplier(self):
        """Calcula el multiplicador de susceptibilidad basado en características individuales"""
        base = self.base_susceptibility
        if self.has_comorbidity:
            base *= COMORBID_SUSC_MULT
        if self.vaccinated:
            base *= (1 - self.vaccine_susc_reduction)
        return base

    def infectiousness_multiplier(self):
        """Calcula el multiplicador de infectividad"""
        base = INFECTIOUSNESS_ASYMPT if self.is_asymptomatic else INFECTIOUSNESS_SYMPT
        if self.vaccinated:
            base *= (1 - self.vaccine_infectiousness_reduction)
        return base

    def ifr_effective(self):
        """Calcula la tasa de fatalidad por infección efectiva"""
        base = self.base_ifr
        if self.has_comorbidity:
            base *= COMORBID_IFR_MULT
        if self.vaccinated:
            base *= (1 - self.vaccine_ifr_reduction)
        return clamp(base, 0.0, 0.9)

    def move(self, params: SimulationParams, wall_system=None):
        """Actualiza la posición de la persona con soporte para paredes"""
        if self.status == DEAD or self.is_quarantined:
            return
            
        factor = params.distancing_factor if params.distancing else 1.0
        effective = 1.0 - (1.0 - factor) * self.compliance
        
        # Aplicar efectos de movilidad a largo plazo
        mobility_factor = 1.0
        if hasattr(self, 'has_long_term_effects') and self.has_long_term_effects:
            mobility_factor = 0.7  # Reducción por efectos a largo plazo
        
        new_vx = self.vx * effective * mobility_factor
        new_vy = self.vy * effective * mobility_factor
        
        # Calcular nueva posición
        new_x = self.x + new_vx
        new_y = self.y + new_vy
        
        # Verificar colisiones con paredes si hay sistema de paredes
        if wall_system:
            new_x, new_y, self.vx, self.vy = wall_system.check_collision(
                new_x, new_y, self.vx, self.vy, 3.0
            )
        else:
            # Rebote en los bordes (comportamiento original)
            if new_x < 2 or new_x > ARENA_WIDTH - 2:
                self.vx *= -1
            if new_y < 2 or new_y > ARENA_HEIGHT - 2:
                self.vy *= -1
        
        # Mantener dentro de los límites
        self.x = clamp(new_x, 2, ARENA_WIDTH - 2)
        self.y = clamp(new_y, 2, ARENA_HEIGHT - 2)

    def update_health(self, params: SimulationParams, recovery_system=None):
        """Actualiza el estado de salud de la persona con sistema de recuperación avanzado"""
        if self.status == EXPOSED:
            self.exposed_timer += 1
            if self.exposed_timer >= params.incubation_time:
                self.status = INFECTED
                # Usar probabilidad individual de ser asintomático
                self.is_asymptomatic = (random.random() < self.p_asymptomatic_individual)
                
                if params.quarantine and (random.random() < params.quarantine_rate * self.compliance):
                    self.is_quarantined = True

        elif self.status == INFECTED:
            self.infection_timer += 1
            
            # Usar sistema de recuperación avanzado si está disponible
            if recovery_system:
                if recovery_system.process_recovery(self, self.infection_timer):
                    if random.random() < self.ifr_effective():
                        self.status = DEAD
                    else:
                        self.status = RECOVERED
            else:
                # Sistema de recuperación original
                if self.infection_timer >= params.recovery_time:
                    if random.random() < self.ifr_effective():
                        self.status = DEAD
                    else:
                        self.status = RECOVERED
        
        elif self.status == RECOVERED:
            # Actualizar inmunidad temporal si hay sistema de recuperación
            if recovery_system:
                recovery_system.update_immunity(self)

    def draw(self, surface):
        """Dibuja la persona en la superficie dada con indicadores especiales"""
        color_map = {
            SUSCEPTIBLE: BLUE,
            EXPOSED: ORANGE,
            INFECTED: RED,
            RECOVERED: GREEN,
            DEAD: BLACK
        }
        color = color_map.get(self.status, BLACK)
        
        # Dibujar círculo principal
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), 3)
        
        # Indicadores especiales
        if self.is_quarantined:
            # Anillo rojo para cuarentena
            pygame.draw.circle(surface, RED, (int(self.x), int(self.y)), 6, 1)
        
        if hasattr(self, 'has_long_term_effects') and self.has_long_term_effects:
            # Anillo gris para efectos a largo plazo
            pygame.draw.circle(surface, GRAY, (int(self.x), int(self.y)), 8, 1)
        
        if hasattr(self, 'immunity_timer') and self.immunity_timer > 0:
            # Pequeño punto blanco para inmunidad temporal
            pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), 1)
