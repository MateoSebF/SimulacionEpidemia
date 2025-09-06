# -*- coding: utf-8 -*-
"""
Simulación Epidemiológica SEIRD con Interfaz Moderna
Aplicación principal que maneja el flujo entre menú y simulación

Autor: Juan Daniel Murcia Sanchez, Mateo Sebastian Forero Fuentes
Fecha: 2025
Descripción: Simulación de propagación epidemiológica con modelo SEIRD
            (Susceptible, Exposed, Infected, Recovered, Dead)
            Con interfaz de usuario moderna
"""
import sys
import pygame
from src.ui.modern_menu_screen import ModernMenuScreen
from src.ui.simulation_screen import SimulationScreen


class SEIRDApplication:
    """
    Aplicación principal que maneja el flujo entre diferentes pantallas
    """
    
    def __init__(self):
        pygame.init()
        self.running = True

    def run(self):
        """
        Bucle principal de la aplicación
        Maneja la transición entre menú moderno y simulación
        """
        while self.running:
            # Mostrar menú de configuración moderno
            menu = ModernMenuScreen()
            config = menu.run()
            
            if config is None:
                # Usuario cerró la aplicación
                self.running = False
                break
            
            # Ejecutar simulación con la configuración
            simulation_screen = SimulationScreen(config)
            result = simulation_screen.run()
            
            if result is None:
                # Usuario cerró la aplicación desde la simulación
                self.running = False
            elif result == "menu":
                # Usuario quiere volver al menú
                continue
        
        # Limpiar recursos
        pygame.quit()


def main():
    """
    Punto de entrada principal de la aplicación
    """
    try:
        print("Iniciando Simulador Epidemiológico SEIRD")
        print("Interfaz cargada")
        app = SEIRDApplication()
        app.run()
    except KeyboardInterrupt:
        print("\n Simulación interrumpida por el usuario")
    except Exception as e:
        print(f" Error durante la ejecución: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        pygame.quit()
        print("Aplicación finalizada")


if __name__ == "__main__":
    main()
