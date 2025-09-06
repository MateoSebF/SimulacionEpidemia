# -*- coding: utf-8 -*-
"""
Sistema de paredes simplificado para la simulación epidemiológica
"""
import pygame
import math
from enum import Enum
from dataclasses import dataclass
from typing import List, Tuple, Optional
from config.constants import *


class WallType(Enum):
    """Tipos de paredes disponibles"""
    SOLID = "solid"          # Paredes sólidas que bloquean completamente
    PERMEABLE = "permeable"  # Paredes permeables que reducen velocidad


@dataclass
class Wall:
    """
    Representa una pared en la simulación
    """
    x1: float
    y1: float
    x2: float
    y2: float
    wall_type: WallType
    transmission_reduction: float = 0.5  # Reducción en transmisión para paredes permeables
    speed_reduction: float = 0.3         # Reducción en velocidad para paredes permeables
    
    def get_length(self) -> float:
        """Calcula la longitud de la pared"""
        return math.sqrt((self.x2 - self.x1)**2 + (self.y2 - self.y1)**2)
    
    def get_normal_vector(self) -> Tuple[float, float]:
        """Obtiene el vector normal a la pared"""
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1
        length = self.get_length()
        if length == 0:
            return (0, 0)
        # Vector perpendicular normalizado
        return (-dy / length, dx / length)
    
    def distance_to_point(self, x: float, y: float) -> float:
        """Calcula la distancia mínima desde un punto a la pared"""
        # Vector de la pared
        wall_vec = (self.x2 - self.x1, self.y2 - self.y1)
        # Vector del punto al inicio de la pared
        point_vec = (x - self.x1, y - self.y1)
        
        wall_length_sq = wall_vec[0]**2 + wall_vec[1]**2
        if wall_length_sq == 0:
            return math.sqrt(point_vec[0]**2 + point_vec[1]**2)
        
        # Proyección del punto sobre la línea de la pared
        t = max(0, min(1, (point_vec[0] * wall_vec[0] + point_vec[1] * wall_vec[1]) / wall_length_sq))
        
        # Punto más cercano en la pared
        closest_x = self.x1 + t * wall_vec[0]
        closest_y = self.y1 + t * wall_vec[1]
        
        # Distancia al punto más cercano
        return math.sqrt((x - closest_x)**2 + (y - closest_y)**2)
    
    def intersects_circle(self, x: float, y: float, radius: float) -> bool:
        """Verifica si un círculo intersecta con la pared"""
        return self.distance_to_point(x, y) <= radius


class WallSystem:
    """
    Sistema de contención automática para mantener toda la población dentro del área
    """
    
    def __init__(self):
        self.walls: List[Wall] = []
        self.current_layout = "Contención Automática"
        # Crear automáticamente las paredes de contención
        self._create_containment_walls()
    
    def add_wall(self, x1: float, y1: float, x2: float, y2: float, 
                 wall_type: WallType = WallType.SOLID) -> Wall:
        """Agrega una nueva pared al sistema"""
        wall = Wall(x1, y1, x2, y2, wall_type)
        self.walls.append(wall)
        return wall
    
    def _create_containment_walls(self):
        """Crea las paredes de contención que siempre están activas"""
        # Margen desde el borde para contener a toda la población
        margin = 10  # Margen más pequeño para maximizar el área útil
        
        # Perímetro sólido que garantiza contención completa
        # Pared superior
        self.add_wall(margin, margin, ARENA_WIDTH - margin, margin, WallType.SOLID)
        # Pared derecha
        self.add_wall(ARENA_WIDTH - margin, margin, ARENA_WIDTH - margin, ARENA_HEIGHT - margin, WallType.SOLID)
        # Pared inferior
        self.add_wall(ARENA_WIDTH - margin, ARENA_HEIGHT - margin, margin, ARENA_HEIGHT - margin, WallType.SOLID)
        # Pared izquierda
        self.add_wall(margin, ARENA_HEIGHT - margin, margin, margin, WallType.SOLID)

    def check_collision(self, x: float, y: float, vx: float, vy: float, radius: float = 3.0) -> Tuple[float, float, float, float]:
        """
        Verifica colisiones y devuelve nueva posición y velocidad
        Retorna: (new_x, new_y, new_vx, new_vy)
        """
        new_x, new_y = x, y
        new_vx, new_vy = vx, vy
        
        for wall in self.walls:
            if wall.intersects_circle(x, y, radius):
                if wall.wall_type == WallType.SOLID:
                    # Rebote en pared sólida
                    normal = wall.get_normal_vector()
                    # Reflexión de velocidad
                    dot_product = vx * normal[0] + vy * normal[1]
                    new_vx = vx - 2 * dot_product * normal[0]
                    new_vy = vy - 2 * dot_product * normal[1]
                    
                    # Mover fuera de la pared
                    distance = wall.distance_to_point(x, y)
                    if distance < radius:
                        move_distance = radius - distance + 1
                        new_x = x + normal[0] * move_distance
                        new_y = y + normal[1] * move_distance
                        
                elif wall.wall_type == WallType.PERMEABLE:
                    # Reducir velocidad en pared permeable
                    new_vx *= (1 - wall.speed_reduction)
                    new_vy *= (1 - wall.speed_reduction)
        
        return new_x, new_y, new_vx, new_vy
    
    def get_transmission_factor(self, x1: float, y1: float, x2: float, y2: float) -> float:
        """
        Calcula el factor de reducción de transmisión entre dos puntos
        debido a paredes permeables en el camino
        """
        factor = 1.0
        
        for wall in self.walls:
            if wall.wall_type == WallType.PERMEABLE:
                # Verificar si la línea de transmisión cruza la pared
                if self._line_intersects_wall(x1, y1, x2, y2, wall):
                    factor *= (1 - wall.transmission_reduction)
            elif wall.wall_type == WallType.SOLID:
                # Las paredes sólidas bloquean completamente
                if self._line_intersects_wall(x1, y1, x2, y2, wall):
                    return 0.0
        
        return factor
    
    def _line_intersects_wall(self, x1: float, y1: float, x2: float, y2: float, wall: Wall) -> bool:
        """Verifica si una línea intersecta con una pared"""
        # Algoritmo de intersección de líneas
        def ccw(A, B, C):
            return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])
        
        A = (x1, y1)
        B = (x2, y2)
        C = (wall.x1, wall.y1)
        D = (wall.x2, wall.y2)
        
        return ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D)
    
    def get_current_layout_name(self) -> str:
        """Retorna el nombre del layout actual"""
        return getattr(self, 'current_layout', 'Desconocido')
    
    def draw(self, surface):
        """Dibuja todas las paredes en la superficie"""
        for wall in self.walls:
            color = GRAY if wall.wall_type == WallType.SOLID else (150, 150, 150)
            
            if wall.wall_type == WallType.SOLID:
                # Línea sólida
                pygame.draw.line(surface, color, 
                               (int(wall.x1), int(wall.y1)), 
                               (int(wall.x2), int(wall.y2)), 3)
            else:
                # Línea punteada para paredes permeables
                self._draw_dashed_line(surface, color,
                                     (int(wall.x1), int(wall.y1)),
                                     (int(wall.x2), int(wall.y2)), 3)
    
    def _draw_dashed_line(self, surface, color, start_pos, end_pos, width):
        """Dibuja una línea punteada"""
        x1, y1 = start_pos
        x2, y2 = end_pos
        
        # Calcular la longitud y dirección
        length = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        if length == 0:
            return
            
        # Normalizar el vector de dirección
        dx = (x2 - x1) / length
        dy = (y2 - y1) / length
        
        # Dibujar segmentos
        dash_length = 8
        gap_length = 4
        current_length = 0
        
        while current_length < length:
            # Inicio del segmento
            start_x = x1 + dx * current_length
            start_y = y1 + dy * current_length
            
            # Fin del segmento
            end_length = min(current_length + dash_length, length)
            end_x = x1 + dx * end_length
            end_y = y1 + dy * end_length
            
            pygame.draw.line(surface, color, (int(start_x), int(start_y)), (int(end_x), int(end_y)), width)
            
            # Avanzar al siguiente segmento
            current_length += dash_length + gap_length
