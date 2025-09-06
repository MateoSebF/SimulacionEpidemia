# -*- coding: utf-8 -*-
"""
Pantalla principal de visualización de la simulación
"""
import pygame
from config.constants import *
from src.simulation.engine import SimulationEngine
from src.models.parameters import SimulationParams
from src.data.heterogeneity_analyzer import HeterogeneityAnalyzer
from src.data.advanced_analyzer import AdvancedDataAnalyzer
from src.data.graphics_manager import graphics_manager


class SimulationScreen:
    """
    Pantalla que muestra la simulación en tiempo real
    """
    
    def __init__(self, config):
        self.params: SimulationParams = config["params"]
        self.population_size = config["pop_size"]
        self.initial_infected = config["initial_infected"]
        
        # Configurar pygame
        pygame.display.set_caption("SEIRD – Simulación")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Segoe UI", 16)
        
        # Configurar áreas de pantalla
        self.arena_rect = pygame.Rect(0, 0, ARENA_WIDTH, ARENA_HEIGHT)
        self.ui_panel_rect = pygame.Rect(ARENA_WIDTH + 5, 0, UI_PANEL_WIDTH, HEIGHT)
        
        # Inicializar simulación
        self.simulation = SimulationEngine(self.params, self.population_size, self.initial_infected)
        self.paused = False

    def handle_events(self):
        """Maneja los eventos de la simulación"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self._restart_simulation()
                elif event.key == pygame.K_ESCAPE:
                    return "menu"
                    
        return "continue"

    def _restart_simulation(self):
        """Reinicia la simulación con los mismos parámetros"""
        self.simulation = SimulationEngine(self.params, self.population_size, self.initial_infected)
        self.paused = False

    def _generate_all_analysis(self):
        """Genera todos los análisis y gráficas de la simulación"""
        try:
            print("\n GENERANDO ANÁLISIS COMPLETO...")
            
            # Crear directorio para gráficas
            import os
            save_dir = "graficas_simulacion"
            os.makedirs(save_dir, exist_ok=True)
            
            # Crear solo el dashboard unificado (sin figuras separadas)
            analyzer = AdvancedDataAnalyzer(self.simulation)
            dashboard_fig = analyzer._create_unified_comprehensive_figure(
                save_path=f"{save_dir}/dashboard_resumen.png"
            )
            
            if dashboard_fig:
                print(" Dashboard unificado creado y mostrado")
            else:
                print(" No se pudo crear dashboard, usando método básico")
                self.simulation.plot_results("Resultados de la Simulación SEIRD")
            
        except Exception as e:
            print(f" Error al generar análisis: {e}")
            # Fallback al método básico
            self.simulation.plot_results("Resultados de la Simulación SEIRD")

    def update(self):
        """Actualiza el estado de la simulación"""
        if not self.paused:
            self.simulation.step()

    def draw(self):
        """Dibuja la pantalla de simulación"""
        # Limpiar pantalla
        self.screen.fill(BG)
        
        # Dibujar área de simulación
        pygame.draw.rect(self.screen, WHITE, self.arena_rect)
        
        # Dibujar paredes
        self.simulation.wall_system.draw(self.screen)
        
        # Dibujar individuos
        for person in self.simulation.population:
            person.draw(self.screen)
            
        # Dibujar panel de información
        self._draw_info_panel()

    def _draw_info_panel(self):
        """Dibuja el panel de información lateral"""
        # Fondo del panel
        pygame.draw.rect(self.screen, PANEL_BG, self.ui_panel_rect)
        
        # Información de controles
        controls_info = [
            "CONTROLES:",
            "SPACE: Pausa/Play",
            "R: Reiniciar",
            "ESC: Menú principal",
            "",
            "PARÁMETROS:",
            f"β = {self.params.beta_base:.2f}",
            f"Incub = {self.params.incubation_time}f",
            f"Recov = {self.params.recovery_time}f",
            f"Dist = {'ON' if self.params.distancing else 'OFF'}",
            f"  Factor = {self.params.distancing_factor:.2f}" if self.params.distancing else "",
            f"Cuar = {'ON' if self.params.quarantine else 'OFF'}",
            f"  Tasa = {self.params.quarantine_rate:.2f}" if self.params.quarantine else "",
            "",
            f"Población contenida: Sí (paredes activas)",
        ]
        
        y_offset = 16
        for line in controls_info:
            if line:  # No dibujar líneas vacías
                text_surface = self.font.render(line, True, DARK)
                self.screen.blit(text_surface, (self.ui_panel_rect.x + 10, y_offset))
            y_offset += 20
        
        # Estado actual de la simulación
        if self.simulation.data_collector.rows:
            current_counts = self.simulation.get_current_counts()
            
            # Información del estado actual
            status_info = [
                "",
                "ESTADO ACTUAL:",
                f"Susceptibles: {current_counts[SUSCEPTIBLE]}",
                f"Expuestos: {current_counts[EXPOSED]}",
                f"Infectados: {current_counts[INFECTED]}",
                f"Recuperados: {current_counts[RECOVERED]}",
                f"Fallecidos: {current_counts[DEAD]}",
                f"Tiempo: {self.simulation.tick} ticks",
            ]
            
            y_offset += 40
            for line in status_info:
                if line:
                    color = DARK
                    # Colorear según el estado
                    if "Susceptibles" in line:
                        color = BLUE
                    elif "Expuestos" in line:
                        color = ORANGE
                    elif "Infectados" in line:
                        color = RED
                    elif "Recuperados" in line:
                        color = GREEN
                    elif "Fallecidos" in line:
                        color = BLACK
                        
                    text_surface = self.font.render(line, True, color)
                    self.screen.blit(text_surface, (self.ui_panel_rect.x + 10, y_offset))
                y_offset += 20
        
        # Indicador de pausa
        if self.paused:
            pause_text = self.font.render("⏸ PAUSADO", True, RED)
            self.screen.blit(pause_text, (self.ui_panel_rect.x + 10, self.ui_panel_rect.bottom - 40))

    def run(self):
        """Ejecuta el bucle principal de la simulación"""
        running = True
        
        while running:
            # Manejar eventos
            result = self.handle_events()
            
            if result == "quit":
                break
            elif result == "menu":
                return "menu"
            
            # Actualizar simulación
            self.update()
            
            # Dibujar
            self.draw()
            pygame.display.flip()
            
            # Controlar FPS
            self.clock.tick(FPS)
        
        # Al salir, guardar datos y mostrar métricas
        self._finalize_simulation()
        return None

    def _finalize_simulation(self):
        """Finaliza la simulación guardando datos y mostrando resultados"""
        try:
            # Guardar datos
            csv_path = self.simulation.save_data("simulation_data.csv")
            print(f"Datos guardados en: {csv_path}")
            
            # Mostrar resumen completo en consola
            self.simulation.print_full_summary()
            
            # Generar análisis completo (todas las gráficas)
            self._generate_all_analysis()
            
        except Exception as e:
            print(f"Error al finalizar la simulación: {e}")
            # Fallback básico
            try:
                self.simulation.plot_results("Resultados de la Simulación SEIRD")
            except Exception as e2:
                print(f"Error también en el método de fallback: {e2}")
