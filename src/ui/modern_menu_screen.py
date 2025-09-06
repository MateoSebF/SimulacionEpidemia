# -*- coding: utf-8 -*-
"""
Pantalla de configuración moderna y atractiva (1000x720 exacto)
"""
import pygame
from config.constants import (
    WIDTH, HEIGHT, BG, GRAY, DARK,
    DEFAULT_POPULATION_SIZE, DEFAULT_INITIAL_INFECTED,
    AGE_PRESETS
)
from src.ui.modern_components import *   # ModernCard, ModernInputBox, ModernSlider, ModernCheckBox, ModernDropdown, ModernButton
from src.models.parameters import SimulationParams

# ---------- Layout fijo 1000x720 ----------
MARGIN = 16
GUTTER = 14
HEADER_H = 110             # título/subtítulo
TITLE_Y = 20
SUBTITLE_Y = 60
FOOTER_H = 76             # botones y texto ayuda
COLS, ROWS = 3, 2

# columnas
COL_W = (WIDTH - 2*MARGIN - 2*GUTTER) // COLS
COL_X = [MARGIN,
         MARGIN + COL_W + GUTTER,
         MARGIN + 2*(COL_W + GUTTER)]
# filas
GRID_TOP = HEADER_H
GRID_BOTTOM = HEIGHT - FOOTER_H
GRID_H = GRID_BOTTOM - GRID_TOP
ROW_GUTTER = 10
ROW_H = (GRID_H - ROW_GUTTER) // ROWS
ROW_Y = [GRID_TOP, GRID_TOP + ROW_H + ROW_GUTTER]

# alturas estándar por control
H_INPUT = 40        # input con borde y padding
H_SLIDER = 52       # slider con label y track
H_CHECK = 24        # checkbox
H_DROPDOWN = 32     # dropdown cerrado
SP = 10             # espacio vertical entre controles

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

class ModernMenuScreen:
    """Pantalla de configuración moderna 1000x720 con grid consistente"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("🦠 SEIRD - Simulador Epidemiológico")
        self.clock = pygame.time.Clock()

        # Fuentes
        self.title_font = pygame.font.SysFont("Segoe UI", 30, bold=True)
        self.subtitle_font = pygame.font.SysFont("Segoe UI", 16)
        self.value_font = pygame.font.SysFont("Segoe UI", 13)

        # Patrón de fondo cacheado con alpha
        self.bg_pattern = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._paint_background_pattern(self.bg_pattern)

        self._setup_ui_elements()
        self.last_time = pygame.time.get_ticks()

    # ---------- Fondo con patrón sutil ----------
    def _paint_background_pattern(self, surf):
        try:
            base = BORDER  # provisto por modern_components (paleta)
        except Exception:
            base = GRAY
        for x in range(0, WIDTH, 50):
            for y in range(0, HEIGHT, 50):
                pygame.draw.circle(surf, (*base, 30), (x, y), 1)

    # ---------- Helper para valores ----------
    def _draw_value_right(self, widget, text):
        """Dibuja el valor alineado a la derecha del control."""
        if not hasattr(widget, "rect"):
            return
        # arriba a la derecha del control
        x = widget.rect.x + widget.rect.w - 6
        y = widget.rect.y - 16
        try:
            color = SECONDARY
        except Exception:
            color = DARK
        surf = self.value_font.render(text, True, color)
        self.screen.blit(surf, (x - surf.get_width(), y))

    # ---------- Construcción UI ----------
    def _setup_ui_elements(self):
        self.cards = []
        self.inputs = {}
        self.checkboxes = {}
        self.sliders = {}
        self.dropdowns = {}

        # --- Card 1: Parámetros básicos (col 0, row 0)
        card1 = ModernCard(COL_X[0], ROW_Y[0], COL_W, ROW_H, "📊 Parámetros Básicos")
        self.cards.append(card1)
        c1 = card1.get_content_rect()
        y = c1.y
        self.inputs["population"] = ModernInputBox(c1.x, y, c1.w, H_INPUT, str(DEFAULT_POPULATION_SIZE), numeric=True, placeholder="300")
        y += H_INPUT + SP
        self.inputs["infected0"] = ModernInputBox(c1.x, y, c1.w, H_INPUT, str(DEFAULT_INITIAL_INFECTED), numeric=True, placeholder="6")
        y += H_INPUT + SP
        self.sliders["beta"] = ModernSlider(c1.x, y, c1.w, 0.05, 0.5, 0.20, 0.01)
        y += H_SLIDER + SP
        self.inputs["seed"] = ModernInputBox(c1.x, y, c1.w, H_INPUT, "42", numeric=True, placeholder="Aleatorio")

        # --- Card 2: Intervenciones (col 1, row 0)
        card2 = ModernCard(COL_X[1], ROW_Y[0], COL_W, ROW_H, "🛡️ Intervenciones")
        self.cards.append(card2)
        c2 = card2.get_content_rect()
        y = c2.y
        self.checkboxes["distancing"] = ModernCheckBox(c2.x, y, "Distanciamiento Social", False)
        y += H_CHECK + SP
        self.sliders["dist_factor"] = ModernSlider(c2.x, y, c2.w, 0.1, 1.0, 0.30, 0.05)
        y += H_SLIDER + SP
        self.checkboxes["quarantine"] = ModernCheckBox(c2.x, y, "Cuarentena Selectiva", False)
        y += H_CHECK + SP
        self.sliders["quar_rate"] = ModernSlider(c2.x, y, c2.w, 0.0, 1.0, 0.50, 0.05)
        y += H_SLIDER + SP
        self.dropdowns["age_dist"] = ModernDropdown(c2.x, y, c2.w, list(AGE_PRESETS.keys()), 0)

        # --- Card 3: Vacunación (col 2, row 0)
        card3 = ModernCard(COL_X[2], ROW_Y[0], COL_W, ROW_H, "💉 Cobertura Vacunal")
        self.cards.append(card3)
        c3 = card3.get_content_rect()
        y = c3.y
        self.sliders["vac_0_17"] = ModernSlider(c3.x, y, c3.w, 0.0, 1.0, 0.30, 0.05); y += H_SLIDER + SP
        self.sliders["vac_18_49"] = ModernSlider(c3.x, y, c3.w, 0.0, 1.0, 0.55, 0.05); y += H_SLIDER + SP
        self.sliders["vac_50_64"] = ModernSlider(c3.x, y, c3.w, 0.0, 1.0, 0.70, 0.05); y += H_SLIDER + SP
        self.sliders["vac_65p"]   = ModernSlider(c3.x, y, c3.w, 0.0, 1.0, 0.85, 0.05)

        # --- Card 4: Comorbilidades (col 0, row 1)
        card4 = ModernCard(COL_X[0], ROW_Y[1], COL_W, ROW_H, "🏥 Comorbilidades")
        self.cards.append(card4)
        c4 = card4.get_content_rect()
        y = c4.y
        self.sliders["comorb_0_17"] = ModernSlider(c4.x, y, c4.w, 0.0, 0.8, 0.05, 0.01); y += H_SLIDER + SP
        self.sliders["comorb_18_49"] = ModernSlider(c4.x, y, c4.w, 0.0, 0.8, 0.15, 0.01); y += H_SLIDER + SP
        self.sliders["comorb_50_64"] = ModernSlider(c4.x, y, c4.w, 0.0, 0.8, 0.30, 0.01); y += H_SLIDER + SP
        self.sliders["comorb_65p"]   = ModernSlider(c4.x, y, c4.w, 0.0, 0.8, 0.45, 0.01)

        # --- Card 5: Cumplimiento (col 1, row 1)
        card5 = ModernCard(COL_X[1], ROW_Y[1], COL_W, ROW_H, "🎯 Cumplimiento")
        self.cards.append(card5)
        c5 = card5.get_content_rect()
        y = c5.y
        self.sliders["comp_mean"] = ModernSlider(c5.x, y, c5.w, 0.0, 1.0, 0.70, 0.05); y += H_SLIDER + SP
        self.sliders["comp_std"]  = ModernSlider(c5.x, y, c5.w, 0.0, 0.5, 0.20, 0.01)

        # --- Card 6: Tiempos (col 2, row 1)
        card6 = ModernCard(COL_X[2], ROW_Y[1], COL_W, ROW_H, "⏱️ Tiempos (frames)")
        self.cards.append(card6)
        c6 = card6.get_content_rect()
        y = c6.y
        self.sliders["incub"] = ModernSlider(c6.x, y, c6.w, 50, 900, 200, 10); y += H_SLIDER + SP
        self.sliders["recov"] = ModernSlider(c6.x, y, c6.w, 100, 1500, 500, 10)

        # Botones (footer)
        self.btn_start = ModernButton(WIDTH - MARGIN - 190, HEIGHT - FOOTER_H//2 - 26, 190, 52, "🚀 Iniciar Simulación", 'primary')
        self.btn_preset = ModernButton(self.btn_start.rect.x - 210, self.btn_start.rect.y, 190, 52, "⚙️ Presets", 'secondary')

    # ---------- Eventos ----------
    def handle_events(self):
        current_time = pygame.time.get_ticks()
        dt = (current_time - getattr(self, "last_time", current_time)) / 1000.0
        self.last_time = current_time

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            for input_box in self.inputs.values():
                input_box.handle_event(event)

            for checkbox in self.checkboxes.values():
                checkbox.handle_event(event)
                if hasattr(checkbox, "update"):
                    checkbox.update(dt)

            for slider in self.sliders.values():
                slider.handle_event(event)

            for dropdown in self.dropdowns.values():
                dropdown.handle_event(event)

            self.btn_start.handle_event(event)
            self.btn_preset.handle_event(event)

            if getattr(self.btn_start, "was_clicked", False):
                return "start"
            if getattr(self.btn_preset, "was_clicked", False):
                self._apply_preset()

        return "continue"

    # ---------- Preset ----------
    def _apply_preset(self):
        # Moderado
        if hasattr(self.inputs["population"], "set_text"):
            self.inputs["population"].set_text("500")
            self.inputs["infected0"].set_text("10")
        else:
            self.inputs["population"].text = "500"; self.inputs["population"]._render()
            self.inputs["infected0"].text = "10";   self.inputs["infected0"]._render()

        self.sliders["beta"].value = 0.25

        # Intervenciones
        if hasattr(self.checkboxes["distancing"], "checked"):
            self.checkboxes["distancing"].checked = True
        if hasattr(self.checkboxes["quarantine"], "checked"):
            self.checkboxes["quarantine"].checked = True
        self.sliders["dist_factor"].value = 0.40
        self.sliders["quar_rate"].value = 0.60

        # Tiempos
        self.sliders["incub"].value = 220
        self.sliders["recov"].value = 540

    # ---------- Construye configuración ----------
    def _get_configuration(self):
        # Básicos
        pop_size = int(self.inputs["population"].get_value(int) or DEFAULT_POPULATION_SIZE)
        initial_infected = int(self.inputs["infected0"].get_value(int) or DEFAULT_INITIAL_INFECTED)
        beta = float(self.sliders["beta"].value)

        seed_text = getattr(self.inputs["seed"], "text", "").strip()
        seed = int(seed_text) if seed_text and seed_text.lower() != "aleatorio" else None

        # Intervenciones
        dist_on = bool(getattr(self.checkboxes["distancing"], "checked", False))
        quar_on = bool(getattr(self.checkboxes["quarantine"], "checked", False))
        dist_factor = float(self.sliders["dist_factor"].value)
        quar_rate = float(self.sliders["quar_rate"].value)

        # Vacunación/comorbilidad
        vaccination = {
            "0-17": float(self.sliders["vac_0_17"].value),
            "18-49": float(self.sliders["vac_18_49"].value),
            "50-64": float(self.sliders["vac_50_64"].value),
            "65+":   float(self.sliders["vac_65p"].value),
        }
        comorb = {
            "0-17": float(self.sliders["comorb_0_17"].value),
            "18-49": float(self.sliders["comorb_18_49"].value),
            "50-64": float(self.sliders["comorb_50_64"].value),
            "65+":   float(self.sliders["comorb_65p"].value),
        }

        # Cumplimiento
        comp_mean = float(self.sliders["comp_mean"].value)
        comp_std  = float(self.sliders["comp_std"].value)

        # Distribución etaria
        age_distribution = AGE_PRESETS[self.dropdowns["age_dist"].get_selected_value()]
        total = sum(p for _, p, _ in age_distribution)
        age_distribution = [(n, p/total, rng) for (n, p, rng) in age_distribution]

        # Tiempos
        incub = int(self.sliders["incub"].value)
        recov = int(self.sliders["recov"].value)

        # Validaciones y clamps
        pop_size = max(1, pop_size)
        initial_infected = max(1, min(pop_size, initial_infected))
        beta = clamp(beta, 0.01, 0.99)
        dist_factor = clamp(dist_factor, 0.1, 1.0)
        quar_rate = clamp(quar_rate, 0.0, 1.0)
        for k in vaccination:
            vaccination[k] = clamp(vaccination[k], 0.0, 1.0)
        for k in comorb:
            comorb[k] = clamp(comorb[k], 0.0, 0.95)
        comp_mean = clamp(comp_mean, 0.0, 1.0)
        comp_std = clamp(comp_std, 0.0, 0.5)
        incub = clamp(incub, 10, 3000)
        recov = clamp(recov, 10, 5000)

        params = SimulationParams(
            beta_base=beta,
            incubation_time=incub,
            recovery_time=recov,
            distancing=dist_on,
            distancing_factor=dist_factor,
            quarantine=quar_on,
            quarantine_rate=quar_rate,
            age_distribution=age_distribution,
            p_vaccinated_by_age=vaccination,
            p_comorbid_by_age=comorb,
            compliance_mean=comp_mean,
            compliance_std=comp_std,
            seed=seed
        )

        return {"params": params, "pop_size": pop_size, "initial_infected": initial_infected}

    # ---------- Dibujo ----------
    def draw(self):
        # Fondo
        self.screen.fill(BG)
        self.screen.blit(self.bg_pattern, (0, 0))

        # Títulos
        try:
            title_surf = self.title_font.render("🦠 Simulador Epidemiológico SEIRD", True, PRIMARY)
            subtitle_surf = self.subtitle_font.render("Configura los parámetros antes de iniciar la simulación", True, SECONDARY)
        except Exception:
            title_surf = self.title_font.render("🦠 Simulador Epidemiológico SEIRD", True, DARK)
            subtitle_surf = self.subtitle_font.render("Configura los parámetros antes de iniciar la simulación", True, GRAY)

        self.screen.blit(title_surf, ((WIDTH - title_surf.get_width()) // 2, TITLE_Y))
        self.screen.blit(subtitle_surf, ((WIDTH - subtitle_surf.get_width()) // 2, SUBTITLE_Y))

        # Tarjetas
        for card in self.cards:
            card.draw(self.screen)

        # ---------- Controles (sin labels del lado del menú) ----------
        # Card1
        self.inputs["population"].draw(self.screen)
        self.inputs["infected0"].draw(self.screen)
        self.sliders["beta"].draw(self.screen)
        self._draw_value_right(self.sliders["beta"], f"β = {self.sliders['beta'].value:.2f}")
        self.inputs["seed"].draw(self.screen)

        # Card2
        self.checkboxes["distancing"].draw(self.screen)
        self.sliders["dist_factor"].draw(self.screen)
        self._draw_value_right(self.sliders["dist_factor"], f"{self.sliders['dist_factor'].value*100:.0f}%")
        self.checkboxes["quarantine"].draw(self.screen)
        self.sliders["quar_rate"].draw(self.screen)
        self._draw_value_right(self.sliders["quar_rate"], f"{self.sliders['quar_rate'].value*100:.0f}%")
        self.dropdowns["age_dist"].draw(self.screen)

        # Card3  (vacunación por edad)
        self.sliders["vac_0_17"].draw(self.screen)
        self._draw_value_right(self.sliders["vac_0_17"], f"{self.sliders['vac_0_17'].value*100:.0f}%")
        self.sliders["vac_18_49"].draw(self.screen)
        self._draw_value_right(self.sliders["vac_18_49"], f"{self.sliders['vac_18_49'].value*100:.0f}%")
        self.sliders["vac_50_64"].draw(self.screen)
        self._draw_value_right(self.sliders["vac_50_64"], f"{self.sliders['vac_50_64'].value*100:.0f}%")
        self.sliders["vac_65p"].draw(self.screen)
        self._draw_value_right(self.sliders["vac_65p"], f"{self.sliders['vac_65p'].value*100:.0f}%")

        # Card4  (comorbilidades)
        self.sliders["comorb_0_17"].draw(self.screen)
        self._draw_value_right(self.sliders["comorb_0_17"], f"{self.sliders['comorb_0_17'].value*100:.0f}%")
        self.sliders["comorb_18_49"].draw(self.screen)
        self._draw_value_right(self.sliders["comorb_18_49"], f"{self.sliders['comorb_18_49'].value*100:.0f}%")
        self.sliders["comorb_50_64"].draw(self.screen)
        self._draw_value_right(self.sliders["comorb_50_64"], f"{self.sliders['comorb_50_64'].value*100:.0f}%")
        self.sliders["comorb_65p"].draw(self.screen)
        self._draw_value_right(self.sliders["comorb_65p"], f"{self.sliders['comorb_65p'].value*100:.0f}%")

        # Card5  (cumplimiento)
        self.sliders["comp_mean"].draw(self.screen)
        self._draw_value_right(self.sliders["comp_mean"], f"{self.sliders['comp_mean'].value*100:.0f}%")
        self.sliders["comp_std"].draw(self.screen)
        self._draw_value_right(self.sliders["comp_std"], f"{self.sliders['comp_std'].value:.2f}")

        # Card6  (tiempos)
        self.sliders["incub"].draw(self.screen)
        self._draw_value_right(self.sliders["incub"], f"{int(self.sliders['incub'].value)}")
        self.sliders["recov"].draw(self.screen)
        self._draw_value_right(self.sliders["recov"], f"{int(self.sliders['recov'].value)}")

        # Botones y footer
        self.btn_start.draw(self.screen)
        self.btn_preset.draw(self.screen)
        info = "💡 Ajusta y pulsa “Iniciar Simulación”. ESC en la simulación para volver al menú."
        info_font = pygame.font.SysFont("Segoe UI", 12)
        try:
            info_surf = info_font.render(info, True, SECONDARY)
        except Exception:
            info_surf = info_font.render(info, True, DARK)
        self.screen.blit(info_surf, (MARGIN, HEIGHT - 28))



    # ---------- Bucle ----------
    def run(self):
        while True:
            state = self.handle_events()
            if state == "quit":
                pygame.quit()
                return None
            if state == "start":
                return self._get_configuration()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)
