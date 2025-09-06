# -*- coding: utf-8 -*-
"""
Constantes y configuraciones del sistema de simulación epidemiológica SEIRD
"""

# =========================
# Pantalla / layout
# =========================
WIDTH, HEIGHT = 1000, 720
ARENA_WIDTH, ARENA_HEIGHT = 800, 720
UI_PANEL_WIDTH = 195
FPS = 60

# =========================
# Población / constantes
# =========================
DEFAULT_POPULATION_SIZE = 300
DEFAULT_INITIAL_INFECTED = 6
INFECTION_RADIUS = 10

# =========================
# Colores (esquema mejorado)
# =========================
WHITE = (255, 255, 255)
BG = (248, 249, 251)
BLUE = (0, 122, 255)     # S
ORANGE = (255, 149, 0)   # E
RED = (255, 59, 48)      # I
GREEN = (52, 199, 89)    # R
BLACK = (28, 28, 30)     # D
GRAY = (142, 142, 147)
DARK = (44, 44, 46)
PANEL_BG = (235, 236, 240)

# Colores para interfaz mejorada
PRIMARY = (52, 58, 64)      # Gris oscuro principal
SECONDARY = (108, 117, 125)  # Gris medio
SUCCESS = (25, 135, 84)      # Verde
DANGER = (220, 53, 69)       # Rojo
WARNING = (255, 193, 7)      # Amarillo
INFO = (13, 202, 240)        # Cian
LIGHT = (248, 249, 250)      # Gris muy claro
DARK_BLUE = (13, 110, 253)   # Azul

# Colores de fondo
CARD_BG = WHITE
ACCENT = DARK_BLUE
HOVER = (232, 232, 232)      # Color hover
BORDER = (206, 212, 218)     # Color bordes

# =========================
# Estados de la simulación
# =========================
SUSCEPTIBLE = "S"
EXPOSED = "E"
INFECTED = "I"
RECOVERED = "R"
DEAD = "D"

# =========================
# Perfiles por edad (medias y desviaciones para heterogeneidad)
# =========================
AGE_PROFILES = {
    "0-17": {
        "susc_mu": 0.8, "susc_sigma": 0.15,
        "ifr_base_mu": 0.0002, "ifr_base_sigma": 0.0001,
        "p_asym_mu": 0.60, "p_asym_sigma": 0.10,
        "speed_mu": 1.6, "speed_sigma": 0.4,
        "contact_radius_mu": 10.0, "contact_radius_sigma": 2.0,
        "compliance_mu": 0.7, "compliance_sigma": 0.25
    },
    "18-49": {
        "susc_mu": 1.0, "susc_sigma": 0.20,
        "ifr_base_mu": 0.001, "ifr_base_sigma": 0.0005,
        "p_asym_mu": 0.40, "p_asym_sigma": 0.12,
        "speed_mu": 1.4, "speed_sigma": 0.3,
        "contact_radius_mu": 10.0, "contact_radius_sigma": 2.5,
        "compliance_mu": 0.7, "compliance_sigma": 0.20
    },
    "50-64": {
        "susc_mu": 1.1, "susc_sigma": 0.25,
        "ifr_base_mu": 0.006, "ifr_base_sigma": 0.003,
        "p_asym_mu": 0.30, "p_asym_sigma": 0.10,
        "speed_mu": 1.1, "speed_sigma": 0.25,
        "contact_radius_mu": 9.0, "contact_radius_sigma": 2.0,
        "compliance_mu": 0.75, "compliance_sigma": 0.18
    },
    "65+": {
        "susc_mu": 1.3, "susc_sigma": 0.30,
        "ifr_base_mu": 0.04, "ifr_base_sigma": 0.02,
        "p_asym_mu": 0.20, "p_asym_sigma": 0.08,
        "speed_mu": 0.8, "speed_sigma": 0.2,
        "contact_radius_mu": 8.0, "contact_radius_sigma": 1.5,
        "compliance_mu": 0.80, "compliance_sigma": 0.15
    },
}

# =========================
# Presets de distribución etaria
# =========================
AGE_PRESETS = {
    "Default": [("0-17", 0.20, (0, 17)), ("18-49", 0.50, (18, 49)), ("50-64", 0.20, (50, 64)), ("65+", 0.10, (65, 90))],
    "Young":   [("0-17", 0.35, (0, 17)), ("18-49", 0.45, (18, 49)), ("50-64", 0.15, (50, 64)), ("65+", 0.05, (65, 90))],
    "Old":     [("0-17", 0.10, (0, 17)), ("18-49", 0.40, (18, 49)), ("50-64", 0.25, (50, 64)), ("65+", 0.25, (65, 90))],
}

# =========================
# Parámetros de comorbilidad y vacunación
# =========================
P_COMORBID_BY_AGE_DEFAULT = {"0-17": 0.05, "18-49": 0.15, "50-64": 0.30, "65+": 0.45}
COMORBID_IFR_MULT = 2.0
COMORBID_SUSC_MULT = 1.2

# Vacunación: efectos (con variabilidad individual)
VACCINE_SUSC_REDUCTION_MU = 0.5
VACCINE_SUSC_REDUCTION_SIGMA = 0.15
VACCINE_IFR_REDUCTION_MU = 0.6
VACCINE_IFR_REDUCTION_SIGMA = 0.15
VACCINE_INFECTIOUSNESS_REDUCTION_MU = 0.3
VACCINE_INFECTIOUSNESS_REDUCTION_SIGMA = 0.10

# =========================
# Heterogeneidad en radio de contacto
# =========================
DEFAULT_CONTACT_RADIUS = 10.0

# =========================
# Cumplimiento individual
# =========================
COMPLIANCE_MEAN_DEFAULT = 0.7
COMPLIANCE_STD_DEFAULT = 0.2

# =========================
# Infectividad relativa
# =========================
INFECTIOUSNESS_SYMPT = 1.0
INFECTIOUSNESS_ASYMPT = 0.5
