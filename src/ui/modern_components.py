# -*- coding: utf-8 -*-
"""
Componentes de interfaz de usuario modernos y atractivos
"""
import pygame
import math
from config.constants import *


class ModernInputBox:
    """Caja de entrada moderna con mejor diseño"""
    
    def __init__(self, x, y, w, h, text='', numeric=False, placeholder=''):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.placeholder = placeholder
        self.active = False
        self.numeric = numeric
        self.font = pygame.font.SysFont("Segoe UI", 16)
        self.label_font = pygame.font.SysFont("Segoe UI", 14, bold=True)
        self.hover = False
        self._render()

    def _render(self):
        """Renderiza el texto actual"""
        display_text = self.text if self.text else self.placeholder
        color = DARK if self.text else SECONDARY
        self.txt_surface = self.font.render(display_text, True, color)

    def handle_event(self, event):
        """Maneja eventos de entrada"""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
            
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                self.active = False
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                ch = event.unicode
                if not self.numeric or ch.isdigit() or ch == '.' or ch == '-':
                    self.text += ch
            self._render()

    def draw(self, screen, label=None):
        """Dibuja la caja de entrada moderna"""
        # Dibujar etiqueta
        if label:
            label_surface = self.label_font.render(label, True, PRIMARY)
            screen.blit(label_surface, (self.rect.x, self.rect.y - 22))
        
        # Color del borde según estado
        border_color = ACCENT if self.active else BORDER if not self.hover else SECONDARY
        bg_color = WHITE
        
        # Fondo con sombra sutil
        shadow_rect = self.rect.move(2, 2)
        pygame.draw.rect(screen, (0, 0, 0, 20), shadow_rect, border_radius=8)
        
        # Fondo principal
        pygame.draw.rect(screen, bg_color, self.rect, border_radius=8)
        pygame.draw.rect(screen, border_color, self.rect, 2, border_radius=8)
        
        # Texto
        text_x = self.rect.x + 12
        text_y = self.rect.y + (self.rect.height - self.txt_surface.get_height()) // 2
        screen.blit(self.txt_surface, (text_x, text_y))

    def get_value(self, cast_type=float):
        """Obtiene el valor convertido al tipo especificado"""
        try:
            return cast_type(self.text) if self.text else None
        except:
            return None


class ModernCheckBox:
    """Caja de verificación moderna con animación"""
    
    def __init__(self, x, y, label, initial=False):
        self.rect = pygame.Rect(x, y, 20, 20)
        self.label = label
        self.checked = initial
        self.font = pygame.font.SysFont("Segoe UI", 16)
        self.label_font = pygame.font.SysFont("Segoe UI", 14, bold=True)
        self.hover = False
        self.animation_progress = 1.0 if initial else 0.0

    def handle_event(self, event):
        """Maneja eventos de clic"""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
            
        if event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos):
            self.checked = not self.checked

    def update(self, dt):
        """Actualiza la animación"""
        target = 1.0 if self.checked else 0.0
        speed = 8.0  # Velocidad de animación
        if self.animation_progress < target:
            self.animation_progress = min(target, self.animation_progress + speed * dt)
        elif self.animation_progress > target:
            self.animation_progress = max(target, self.animation_progress - speed * dt)

    def draw(self, screen):
        """Dibuja la caja de verificación moderna"""
        # Color según estado
        bg_color = ACCENT if self.checked else WHITE
        border_color = ACCENT if self.checked or self.hover else BORDER
        
        # Dibujar checkbox
        pygame.draw.rect(screen, bg_color, self.rect, border_radius=4)
        pygame.draw.rect(screen, border_color, self.rect, 2, border_radius=4)
        
        # Checkmark animado
        if self.animation_progress > 0:
            check_color = WHITE if self.checked else ACCENT
            alpha = int(255 * self.animation_progress)
            check_surf = pygame.Surface((16, 16), pygame.SRCALPHA)
            
            # Dibujar checkmark
            points = [(4, 8), (7, 11), (12, 4)]
            if len(points) >= 2:
                pygame.draw.lines(check_surf, (*check_color, alpha), False, points, 3)
            
            screen.blit(check_surf, (self.rect.x + 2, self.rect.y + 2))
        
        # Label
        label_surface = self.font.render(self.label, True, DARK)
        screen.blit(label_surface, (self.rect.right + 12, self.rect.y - 1))


class ModernButton:
    """Botón moderno con efectos hover"""
    
    def __init__(self, x, y, w, h, text, style='primary'):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.style = style
        self.font = pygame.font.SysFont("Segoe UI", 16, bold=True)
        self.hover = False
        self.pressed = False
        self.was_clicked = False
        
        # Colores según estilo
        self.colors = {
            'primary': {'bg': ACCENT, 'text': WHITE, 'hover': (11, 94, 215)},
            'success': {'bg': SUCCESS, 'text': WHITE, 'hover': (21, 115, 71)},
            'danger': {'bg': DANGER, 'text': WHITE, 'hover': (176, 42, 55)},
            'secondary': {'bg': SECONDARY, 'text': WHITE, 'hover': (86, 94, 100)},
        }

    def handle_event(self, event):
        """Maneja eventos del botón"""
        self.was_clicked = False
        
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
                
        if event.type == pygame.MOUSEBUTTONUP:
            if self.pressed and self.rect.collidepoint(event.pos):
                self.was_clicked = True
            self.pressed = False

    def draw(self, screen):
        """Dibuja el botón moderno"""
        colors = self.colors[self.style]
        bg_color = colors['hover'] if self.hover else colors['bg']
        
        # Sombra
        shadow_rect = self.rect.move(0, 2 if not self.pressed else 1)
        pygame.draw.rect(screen, (0, 0, 0, 30), shadow_rect, border_radius=8)
        
        # Botón principal
        button_rect = self.rect.move(0, 1 if self.pressed else 0)
        pygame.draw.rect(screen, bg_color, button_rect, border_radius=8)
        
        # Texto centrado
        text_surface = self.font.render(self.text, True, colors['text'])
        text_rect = text_surface.get_rect(center=button_rect.center)
        screen.blit(text_surface, text_rect)


class ModernSlider:
    """Slider moderno para valores numéricos"""
    
    def __init__(self, x, y, w, min_val, max_val, initial_val, step=0.1):
        self.rect = pygame.Rect(x, y, w, 24)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.step = step
        self.dragging = False
        self.font = pygame.font.SysFont("Segoe UI", 14)
        self.label_font = pygame.font.SysFont("Segoe UI", 14, bold=True)

    def handle_event(self, event):
        """Maneja eventos del slider"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self._update_value_from_mouse(event.pos[0])
                
        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
            
        if event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_value_from_mouse(event.pos[0])

    def _update_value_from_mouse(self, mouse_x):
        """Actualiza el valor basado en la posición del mouse"""
        relative_x = mouse_x - self.rect.x
        relative_x = max(0, min(self.rect.width, relative_x))
        
        # Calcular valor
        ratio = relative_x / self.rect.width
        new_value = self.min_val + ratio * (self.max_val - self.min_val)
        
        # Aplicar step
        self.value = round(new_value / self.step) * self.step
        self.value = max(self.min_val, min(self.max_val, self.value))

    def draw(self, screen, label=None):
        """Dibuja el slider moderno"""
        # Etiqueta
        if label:
            label_surface = self.label_font.render(f"{label}: {self.value:.2f}", True, PRIMARY)
            screen.blit(label_surface, (self.rect.x, self.rect.y - 22))
        
        # Track del slider
        track_rect = pygame.Rect(self.rect.x, self.rect.y + 10, self.rect.width, 4)
        pygame.draw.rect(screen, BORDER, track_rect, border_radius=2)
        
        # Progreso
        progress_width = int((self.value - self.min_val) / (self.max_val - self.min_val) * self.rect.width)
        progress_rect = pygame.Rect(self.rect.x, self.rect.y + 10, progress_width, 4)
        pygame.draw.rect(screen, ACCENT, progress_rect, border_radius=2)
        
        # Handle
        handle_x = self.rect.x + progress_width - 8
        handle_rect = pygame.Rect(handle_x, self.rect.y + 4, 16, 16)
        pygame.draw.circle(screen, WHITE, handle_rect.center, 8)
        pygame.draw.circle(screen, ACCENT, handle_rect.center, 8, 2)


class ModernCard:
    """Tarjeta moderna para agrupar elementos"""
    
    def __init__(self, x, y, w, h, title=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.title = title
        self.title_font = pygame.font.SysFont("Segoe UI", 18, bold=True)
        self.content_y = y + (40 if title else 20)

    def draw(self, screen):
        """Dibuja la tarjeta"""
        # Sombra
        shadow_rect = self.rect.move(0, 4)
        pygame.draw.rect(screen, (0, 0, 0, 10), shadow_rect, border_radius=12)
        
        # Fondo de la tarjeta
        pygame.draw.rect(screen, CARD_BG, self.rect, border_radius=12)
        pygame.draw.rect(screen, BORDER, self.rect, 1, border_radius=12)
        
        # Título
        if self.title:
            title_surface = self.title_font.render(self.title, True, PRIMARY)
            title_x = self.rect.x + 20
            title_y = self.rect.y + 15
            screen.blit(title_surface, (title_x, title_y))
            
            # Línea separadora
            line_y = title_y + 30
            pygame.draw.line(screen, BORDER, 
                           (self.rect.x + 20, line_y), 
                           (self.rect.right - 20, line_y), 1)

    def get_content_rect(self):
        """Obtiene el rectángulo de contenido disponible"""
        return pygame.Rect(
            self.rect.x + 20,
            self.content_y,
            self.rect.width - 40,
            self.rect.height - (self.content_y - self.rect.y) - 20
        )


class ModernDropdown:
    """Dropdown moderno con mejor diseño"""
    
    def __init__(self, x, y, w, options, initial_idx=0):
        self.rect = pygame.Rect(x, y, w, 40)
        self.options = options
        self.selected_index = initial_idx
        self.is_open = False
        self.font = pygame.font.SysFont("Segoe UI", 16)
        self.label_font = pygame.font.SysFont("Segoe UI", 14, bold=True)
        self.hover_index = -1

    def handle_event(self, event):
        """Maneja eventos del dropdown"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.is_open = not self.is_open
            elif self.is_open:
                # Verificar clic en opciones
                for i, option in enumerate(self.options):
                    option_rect = pygame.Rect(self.rect.x, self.rect.bottom + i * 36, self.rect.w, 36)
                    if option_rect.collidepoint(event.pos):
                        self.selected_index = i
                        self.is_open = False
                        break
                else:
                    self.is_open = False
                    
        elif event.type == pygame.MOUSEMOTION and self.is_open:
            self.hover_index = -1
            for i, option in enumerate(self.options):
                option_rect = pygame.Rect(self.rect.x, self.rect.bottom + i * 36, self.rect.w, 36)
                if option_rect.collidepoint(event.pos):
                    self.hover_index = i
                    break

    def draw(self, screen, label=None):
        """Dibuja el dropdown moderno"""
        # Etiqueta
        if label:
            label_surface = self.label_font.render(label, True, PRIMARY)
            screen.blit(label_surface, (self.rect.x, self.rect.y - 22))
        
        # Caja principal
        pygame.draw.rect(screen, CARD_BG, self.rect, border_radius=8)
        pygame.draw.rect(screen, BORDER, self.rect, 2, border_radius=8)
        
        # Texto seleccionado
        text_surface = self.font.render(self.options[self.selected_index], True, DARK)
        screen.blit(text_surface, (self.rect.x + 12, self.rect.y + 10))
        
        # Flecha
        arrow_x = self.rect.right - 20
        arrow_y = self.rect.centery
        arrow_points = [(arrow_x, arrow_y - 4), (arrow_x + 8, arrow_y + 4), (arrow_x - 8, arrow_y + 4)]
        pygame.draw.polygon(screen, SECONDARY, arrow_points)
        
        # Opciones desplegables
        if self.is_open:
            for i, option in enumerate(self.options):
                option_rect = pygame.Rect(self.rect.x, self.rect.bottom + i * 36, self.rect.w, 36)
                
                # Fondo de la opción
                bg_color = HOVER if i == self.hover_index else CARD_BG
                pygame.draw.rect(screen, bg_color, option_rect)
                pygame.draw.rect(screen, BORDER, option_rect, 1)
                
                # Texto de la opción
                option_surface = self.font.render(option, True, DARK)
                screen.blit(option_surface, (option_rect.x + 12, option_rect.y + 8))

    def get_selected_value(self):
        """Obtiene el valor seleccionado"""
        return self.options[self.selected_index]
