# -*- coding: utf-8 -*-
"""
Clase de parámetros para la simulación epidemiológica
"""
from dataclasses import dataclass
from config.constants import COMPLIANCE_MEAN_DEFAULT, COMPLIANCE_STD_DEFAULT


@dataclass
class SimulationParams:
    """
    Parámetros de configuración para la simulación epidemiológica SEIRD
    """
    # Parámetros epidemiológicos
    beta_base: float = 0.20
    incubation_time: int = 200
    recovery_time: int = 500
    
    # Intervenciones
    distancing: bool = False
    distancing_factor: float = 0.30
    quarantine: bool = False
    quarantine_rate: float = 0.50
    
    # Distribución etaria (lista de tuplas)
    age_distribution: list = None
    
    # Vacunación por edad
    p_vaccinated_by_age: dict = None
    
    # Comorbilidad por edad
    p_comorbid_by_age: dict = None
    
    # Cumplimiento
    compliance_mean: float = COMPLIANCE_MEAN_DEFAULT
    compliance_std: float = COMPLIANCE_STD_DEFAULT
    
    # Semilla para reproducibilidad
    seed: int | None = 42
