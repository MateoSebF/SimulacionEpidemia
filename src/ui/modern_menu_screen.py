"""
Modernized and improved configuration menu for the SEIRD simulator.

This module refactors the original ``ModernMenuScreen`` to improve the
visual clarity of the UI. Key improvements include:

* Consistent horizontal padding between labels and widgets.
* Descriptive labels displayed alongside every numeric control (inputs,
  sliders and dropdowns), instead of relying solely on placeholder
  values.
* Controls are horizontally offset to make room for labels, keeping the
  overall vertical spacing roughly unchanged.

The overall layout (three columns by two rows of cards) remains
unchanged, so existing screen dimensions and card sizes still apply.
"""

import pygame
from config.constants import (
    WIDTH, HEIGHT, BG, GRAY, DARK,
    DEFAULT_POPULATION_SIZE, DEFAULT_INITIAL_INFECTED,
    AGE_PRESETS
)
from src.ui.modern_components import (  # ModernCard, ModernInputBox, ModernSlider, ModernCheckBox, ModernDropdown, ModernButton
    ModernCard,
    ModernInputBox,
    ModernSlider,
    ModernCheckBox,
    ModernDropdown,
    ModernButton,
)
from src.models.parameters import SimulationParams

# Define PRIMARY and SECONDARY colours for titles, labels and values.
# If you wish to customise the colour palette, adjust these tuples.
PRIMARY = (44, 62, 80)      # dark blue-like colour for primary text
SECONDARY = (127, 140, 141) # neutral grey for secondary text


# ---------- Layout constants ----------
# Overall margins and sizing for a 1000x720 window.
MARGIN = 16
GUTTER = 14
HEADER_H = 110             # space reserved for the title/subtitle
TITLE_Y = 20
SUBTITLE_Y = 60
FOOTER_H = 76              # footer height for buttons and help text

# We now display two cards per row instead of three. The number of
# rows is computed dynamically based on the number of cards. Each card
# has a fixed height to allow generous spacing for labels above their
# controls. If the total height of all cards exceeds the available
# space between the header and footer, the user can scroll.
COLS = 2
# Card dimensions
CARD_W = (WIDTH - 2 * MARGIN - (COLS - 1) * GUTTER) // COLS
CARD_H = 400  # Increased height to accommodate labels above controls

# Spacing between rows of cards
ROW_GUTTER = 40

# Heights for the various widgets
H_INPUT = 40        # input box height
H_SLIDER = 52       # slider height including track and knob
H_CHECK = 24        # checkbox height
H_DROPDOWN = 32     # dropdown closed height
LABEL_SP = 8        # space between a label and its control
SP = 16             # vertical spacing after a control
CARD_TITLE_MARGIN = 20  # extra space between card title and first element

# The area available for cards lies between the header and the footer
GRID_TOP = HEADER_H
GRID_BOTTOM = HEIGHT - FOOTER_H
GRID_H = GRID_BOTTOM - GRID_TOP


def clamp(v, lo, hi):
    """Simple clamp helper to constrain values within a range."""
    return max(lo, min(hi, v))


class ModernMenuScreen:
    """Improved configuration screen with better spacing and labels.

    The layout retains the same number of cards and overall grid, but
    each numeric control (input, slider, dropdown) is horizontally
    shifted to make room for a label. Labels are defined in a
    dictionary and rendered next to their corresponding widgets in the
    ``draw`` method. Checkboxes already include their own text, so
    they're simply indented for alignment.
    """

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("SEIRD - Simulador Epidemiológico")
        self.clock = pygame.time.Clock()

        # Fonts
        self.title_font = pygame.font.SysFont("Segoe UI", 30, bold=True)
        self.subtitle_font = pygame.font.SysFont("Segoe UI", 16)
        self.value_font = pygame.font.SysFont("Segoe UI", 13)
        # Font used for labels next to controls
        self.label_font = pygame.font.SysFont("Segoe UI", 14)

        # Background pattern with subtle alpha
        self.bg_pattern = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._paint_background_pattern(self.bg_pattern)

        # Set up UI elements and labels
        self._setup_ui_elements()
        self.last_time = pygame.time.get_ticks()

    # ---------- Background drawing ----------
    def _paint_background_pattern(self, surf):
        """Draw a subtle dotted pattern on the given surface."""
        try:
            base = GRAY  # Provided by modern_components (palette)
        except Exception:
            base = GRAY
        for x in range(0, WIDTH, 50):
            for y in range(0, HEIGHT, 50):
                pygame.draw.circle(surf, (*base, 30), (x, y), 1)

    # ---------- Helper to draw values ----------
    def _draw_value_right(self, widget, text):
        """Draw the value aligned to the right of the control."""
        if not hasattr(widget, "rect"):
            return
        # Position above and to the right of the widget
        x = widget.rect.x + widget.rect.w - 6
        y = widget.rect.y - 16
        try:
            color = SECONDARY
        except Exception:
            color = DARK
        surf = self.value_font.render(text, True, color)
        self.screen.blit(surf, (x - surf.get_width(), y))

    # ---------- UI construction ----------
    def _setup_ui_elements(self):
        """Instantiate cards, controls, labels and compute scrollable layout."""
        import math

        # Reset collections
        self.cards = []
        self.inputs = {}
        self.checkboxes = {}
        self.sliders = {}
        self.dropdowns = {}
        self.label_surfaces = {}
        self.label_bases = {}

        # Internal base positions for cards and controls. These base values
        # do not change with scrolling; we store them so we can update
        # rects each frame relative to the current scroll offset.
        # We'll set ``base_x`` and ``base_y`` attributes directly on
        # card and control objects when we instantiate them.

        # Define card specifications. Each entry corresponds to a card
        # containing a title and a list of control definitions. Each
        # control definition is a dictionary specifying the type and
        # parameters needed to instantiate the corresponding widget. When
        # adding new controls, be sure to include a ``key`` for
        # identification and an optional ``label`` for the human-readable
        # caption shown above the control. Checkboxes provide their own
        # caption internally and therefore omit the separate ``label``.
        card_specs = [
            {
                "title": "Parámetros Básicos",
                "controls": [
                    {"type": "input", "key": "population", "value": str(DEFAULT_POPULATION_SIZE), "numeric": True, "placeholder": "300", "label": "Población"},
                    {"type": "input", "key": "infected0", "value": str(DEFAULT_INITIAL_INFECTED), "numeric": True, "placeholder": "6", "label": "Infectados iniciales"},
                    {"type": "slider", "key": "beta", "min": 0.05, "max": 0.5, "value": 0.20, "step": 0.01, "label": "Tasa de transmisión (β)"},
                    {"type": "input", "key": "seed", "value": "42", "numeric": True, "placeholder": "Aleatorio", "label": "Semilla"},
                ],
            },
            {
                "title": "Intervenciones",
                "controls": [
                    {"type": "checkbox", "key": "distancing", "text": "Distanciamiento social", "value": False},
                    {"type": "slider", "key": "dist_factor", "min": 0.1, "max": 1.0, "value": 0.30, "step": 0.05, "label": "Factor de distanciamiento"},
                    {"type": "checkbox", "key": "quarantine", "text": "Cuarentena selectiva", "value": False},
                    {"type": "slider", "key": "quar_rate", "min": 0.0, "max": 1.0, "value": 0.50, "step": 0.05, "label": "Tasa de cuarentena"},
                    {"type": "dropdown", "key": "age_dist", "options": list(AGE_PRESETS.keys()), "default": 0, "label": "Distribución etaria"},
                ],
            },
            {
                "title": "Cobertura Vacunal",
                "controls": [
                    {"type": "slider", "key": "vac_0_17", "min": 0.0, "max": 1.0, "value": 0.30, "step": 0.05, "label": "Vacunación 0–17"},
                    {"type": "slider", "key": "vac_18_49", "min": 0.0, "max": 1.0, "value": 0.55, "step": 0.05, "label": "Vacunación 18–49"},
                    {"type": "slider", "key": "vac_50_64", "min": 0.0, "max": 1.0, "value": 0.70, "step": 0.05, "label": "Vacunación 50–64"},
                    {"type": "slider", "key": "vac_65p",   "min": 0.0, "max": 1.0, "value": 0.85, "step": 0.05, "label": "Vacunación 65+"},
                ],
            },
            {
                "title": "Comorbilidades",
                "controls": [
                    {"type": "slider", "key": "comorb_0_17", "min": 0.0, "max": 0.8, "value": 0.05, "step": 0.01, "label": "Comorbilidad 0–17"},
                    {"type": "slider", "key": "comorb_18_49", "min": 0.0, "max": 0.8, "value": 0.15, "step": 0.01, "label": "Comorbilidad 18–49"},
                    {"type": "slider", "key": "comorb_50_64", "min": 0.0, "max": 0.8, "value": 0.30, "step": 0.01, "label": "Comorbilidad 50–64"},
                    {"type": "slider", "key": "comorb_65p",   "min": 0.0, "max": 0.8, "value": 0.45, "step": 0.01, "label": "Comorbilidad 65+"},
                ],
            },
            {
                "title": "Cumplimiento",
                "controls": [
                    {"type": "slider", "key": "comp_mean", "min": 0.0, "max": 1.0, "value": 0.70, "step": 0.05, "label": "Cumplimiento medio"},
                    {"type": "slider", "key": "comp_std",  "min": 0.0, "max": 0.5, "value": 0.20, "step": 0.01, "label": "Desv. cumplimiento"},
                ],
            },
            {
                "title": "Tiempos (frames)",
                "controls": [
                    {"type": "slider", "key": "incub", "min": 50, "max": 900, "value": 200, "step": 10, "label": "Tiempo de incubación"},
                    {"type": "slider", "key": "recov", "min": 100, "max": 1500, "value": 500, "step": 10, "label": "Tiempo de recuperación"},
                ],
            },
        ]

        # Determine positions for each card. We compute the row and column
        # indices from the card index. Each card's base position (before
        # scrolling) is stored on the card object as ``base_x`` and
        # ``base_y``. The height and width of cards are constant.
        for idx, spec in enumerate(card_specs):
            col = idx % COLS
            row = idx // COLS
            x = MARGIN + col * (CARD_W + GUTTER)
            y = GRID_TOP + row * (CARD_H + ROW_GUTTER)
            card = ModernCard(x, y, CARD_W, CARD_H, spec["title"])
            # Store base positions to support scrolling
            card.base_x = x
            card.base_y = y
            self.cards.append(card)

            # Retrieve the content rect from the card to determine
            # where to place controls. The content rect accounts for
            # internal padding and the header area of the card. We'll
            # use its x coordinate as the left margin for controls and
            # start placing controls at its y coordinate.
            content_rect = card.get_content_rect()
            cur_y = content_rect.y + CARD_TITLE_MARGIN
            content_x = content_rect.x
            content_w = content_rect.w

            for ctrl in spec["controls"]:
                ctype = ctrl["type"]
                key = ctrl["key"]
                if ctype == "input":
                    # Render label above the input
                    label_text = ctrl.get("label", "")
                    if label_text:
                        label_surf = self.label_font.render(label_text, True, PRIMARY if 'PRIMARY' in globals() else DARK)
                        self.label_surfaces[key] = label_surf
                        # Record base position for the label
                        self.label_bases[key] = (content_x, cur_y)
                        label_h = label_surf.get_height()
                    else:
                        label_h = 0
                    # Position of the input box
                    ctrl_y = cur_y + (label_h + LABEL_SP if label_h > 0 else 0)
                    inp = ModernInputBox(
                        content_x,
                        ctrl_y,
                        content_w,
                        H_INPUT,
                        ctrl.get("value", ""),
                        numeric=ctrl.get("numeric", False),
                        placeholder=ctrl.get("placeholder", ""),
                    )
                    # Store base positions
                    inp.base_x = content_x
                    inp.base_y = ctrl_y
                    self.inputs[key] = inp
                    # Advance cur_y for the next control
                    cur_y = ctrl_y + H_INPUT + SP
                elif ctype == "slider":
                    label_text = ctrl.get("label", "")
                    if label_text:
                        label_surf = self.label_font.render(label_text, True, PRIMARY if 'PRIMARY' in globals() else DARK)
                        self.label_surfaces[key] = label_surf
                        self.label_bases[key] = (content_x, cur_y)
                        label_h = label_surf.get_height()
                    else:
                        label_h = 0
                    ctrl_y = cur_y + (label_h + LABEL_SP if label_h > 0 else 0)
                    sl = ModernSlider(
                        content_x,
                        ctrl_y,
                        content_w,
                        ctrl.get("min", 0.0),
                        ctrl.get("max", 1.0),
                        ctrl.get("value", 0.5),
                        ctrl.get("step", 0.01),
                    )
                    sl.base_x = content_x
                    sl.base_y = ctrl_y
                    self.sliders[key] = sl
                    cur_y = ctrl_y + H_SLIDER + SP
                elif ctype == "checkbox":
                    # Checkbox uses its own label text; no separate label is drawn
                    cb = ModernCheckBox(
                        content_x,
                        cur_y,
                        ctrl["text"],
                        ctrl.get("value", False),
                    )
                    cb.base_x = content_x
                    cb.base_y = cur_y
                    self.checkboxes[key] = cb
                    cur_y = cur_y + H_CHECK + SP
                elif ctype == "dropdown":
                    # Label above dropdown
                    label_text = ctrl.get("label", "")
                    if label_text:
                        label_surf = self.label_font.render(label_text, True, PRIMARY if 'PRIMARY' in globals() else DARK)
                        self.label_surfaces[key] = label_surf
                        self.label_bases[key] = (content_x, cur_y)
                        label_h = label_surf.get_height()
                    else:
                        label_h = 0
                    ctrl_y = cur_y + (label_h + LABEL_SP if label_h > 0 else 0)
                    dd = ModernDropdown(
                        content_x,
                        ctrl_y,
                        content_w,
                        ctrl.get("options", []),
                        ctrl.get("default", 0),
                    )
                    dd.base_x = content_x
                    dd.base_y = ctrl_y
                    self.dropdowns[key] = dd
                    cur_y = ctrl_y + H_DROPDOWN + SP

        # Compute total content height (height of all card rows). This
        # determines how far the user can scroll. At least one row
        # exists, so row_count >= 1.
        row_count = math.ceil(len(card_specs) / COLS)
        if row_count > 0:
            self.total_content_height = row_count * CARD_H + (row_count - 1) * ROW_GUTTER
        else:
            self.total_content_height = 0
        # Initialize scroll offset
        self.scroll_y = 0

        # Buttons (footer) remain fixed and are not part of the scrollable area
        self.btn_start = ModernButton(
            WIDTH - MARGIN - 190,
            HEIGHT - FOOTER_H // 2 - 26,
            190,
            52,
            "Iniciar simulación",
            "primary",
        )
        self.btn_preset = ModernButton(
            self.btn_start.rect.x - 210,
            self.btn_start.rect.y,
            190,
            52,
            "Por defecto",
            "secondary",
        )

    # ---------- Scroll and event handling ----------
    def handle_events(self):
        """Process incoming events, handle scrolling and delegate to widgets."""
        current_time = pygame.time.get_ticks()
        dt = (current_time - getattr(self, "last_time", current_time)) / 1000.0
        self.last_time = current_time

        # Update positions at the start of event processing so that
        # collision detection uses the correct coordinates relative to
        # the current scroll offset.
        self._update_widget_positions()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            # Handle scroll wheel: adjust scroll_y and clamp to bounds
            if event.type == pygame.MOUSEWHEEL:
                # Positive event.y means scroll up (mouse wheel up),
                # negative means scroll down. We use the same sign so that
                # scrolling down moves the content down (positive offset).
                scroll_speed = 30
                # Update scroll offset
                self.scroll_y += event.y * scroll_speed
                # Clamp scroll offset within valid range
                # top bound (no scroll) is 0
                max_scroll_up = 0
                # bottom bound ensures bottom of content is visible
                max_scroll_down = GRID_H - self.total_content_height
                if self.total_content_height <= GRID_H:
                    # Content fits; no scrolling needed
                    self.scroll_y = 0
                else:
                    self.scroll_y = max(max_scroll_down, min(max_scroll_up, self.scroll_y))
                # After changing scroll_y, update positions again
                self._update_widget_positions()
                # Skip passing scroll events to child widgets
                continue

            # Delegate events to controls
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

            # Buttons are fixed and not affected by scroll
            self.btn_start.handle_event(event)
            self.btn_preset.handle_event(event)

            if getattr(self.btn_start, "was_clicked", False):
                return "start"
            if getattr(self.btn_preset, "was_clicked", False):
                self._apply_preset()

        return "continue"

    def _update_widget_positions(self):
        """Update the rect positions of cards and controls according to scroll offset."""
        # Update cards
        for card in getattr(self, 'cards', []):
            if hasattr(card, 'base_x') and hasattr(card, 'base_y'):
                card.rect.x = card.base_x
                card.rect.y = card.base_y + self.scroll_y
        # Update input boxes
        for input_box in getattr(self, 'inputs', {}).values():
            if hasattr(input_box, 'base_x') and hasattr(input_box, 'base_y'):
                input_box.rect.x = input_box.base_x
                input_box.rect.y = input_box.base_y + self.scroll_y
        # Update sliders
        for slider in getattr(self, 'sliders', {}).values():
            if hasattr(slider, 'base_x') and hasattr(slider, 'base_y'):
                slider.rect.x = slider.base_x
                slider.rect.y = slider.base_y + self.scroll_y
        # Update checkboxes
        for checkbox in getattr(self, 'checkboxes', {}).values():
            if hasattr(checkbox, 'base_x') and hasattr(checkbox, 'base_y'):
                checkbox.rect.x = checkbox.base_x
                checkbox.rect.y = checkbox.base_y + self.scroll_y
        # Update dropdowns
        for dropdown in getattr(self, 'dropdowns', {}).values():
            if hasattr(dropdown, 'base_x') and hasattr(dropdown, 'base_y'):
                dropdown.rect.x = dropdown.base_x
                dropdown.rect.y = dropdown.base_y + self.scroll_y

    # ---------- Apply preset ----------
    def _apply_preset(self):
        """Apply a moderate preset configuration to the controls."""
        # Basic parameters
        if hasattr(self.inputs["population"], "set_text"):
            self.inputs["population"].set_text("500")
            self.inputs["infected0"].set_text("10")
        else:
            self.inputs["population"].text = "500"
            self.inputs["population"]._render()
            self.inputs["infected0"].text = "10"
            self.inputs["infected0"]._render()

        self.sliders["beta"].value = 0.25

        # Interventions
        if hasattr(self.checkboxes["distancing"], "checked"):
            self.checkboxes["distancing"].checked = True
        if hasattr(self.checkboxes["quarantine"], "checked"):
            self.checkboxes["quarantine"].checked = True
        self.sliders["dist_factor"].value = 0.40
        self.sliders["quar_rate"].value = 0.60

        # Timings
        self.sliders["incub"].value = 220
        self.sliders["recov"].value = 540

    # ---------- Build configuration ----------
    def _get_configuration(self):
        """Read values from controls and assemble a SimulationParams object."""
        # Basic
        pop_size = int(self.inputs["population"].get_value(int) or DEFAULT_POPULATION_SIZE)
        initial_infected = int(self.inputs["infected0"].get_value(int) or DEFAULT_INITIAL_INFECTED)
        beta = float(self.sliders["beta"].value)

        seed_text = getattr(self.inputs["seed"], "text", "").strip()
        seed = int(seed_text) if seed_text and seed_text.lower() != "aleatorio" else None

        # Interventions
        dist_on = bool(getattr(self.checkboxes["distancing"], "checked", False))
        quar_on = bool(getattr(self.checkboxes["quarantine"], "checked", False))
        dist_factor = float(self.sliders["dist_factor"].value)
        quar_rate = float(self.sliders["quar_rate"].value)

        # Vaccination/comorbidity
        vaccination = {
            "0-17": float(self.sliders["vac_0_17"].value),
            "18-49": float(self.sliders["vac_18_49"].value),
            "50-64": float(self.sliders["vac_50_64"].value),
            "65+": float(self.sliders["vac_65p"].value),
        }
        comorb = {
            "0-17": float(self.sliders["comorb_0_17"].value),
            "18-49": float(self.sliders["comorb_18_49"].value),
            "50-64": float(self.sliders["comorb_50_64"].value),
            "65+": float(self.sliders["comorb_65p"].value),
        }

        # Compliance
        comp_mean = float(self.sliders["comp_mean"].value)
        comp_std = float(self.sliders["comp_std"].value)

        # Age distribution
        age_distribution = AGE_PRESETS[self.dropdowns["age_dist"].get_selected_value()]
        total = sum(p for _, p, _ in age_distribution)
        age_distribution = [(n, p / total, rng) for (n, p, rng) in age_distribution]

        # Timings
        incub = int(self.sliders["incub"].value)
        recov = int(self.sliders["recov"].value)

        # Validations and clamping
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
            seed=seed,
        )
        return {"params": params, "pop_size": pop_size, "initial_infected": initial_infected}

    # ---------- Drawing ----------
    def draw(self):
        """Render the entire screen, including labels and controls."""
        # Update positions at draw time in case scroll changed between
        # the last event and the render call
        self._update_widget_positions()

        # Background
        self.screen.fill(BG)
        self.screen.blit(self.bg_pattern, (0, 0))

        # Draw cards (scrollable content)
        for card in self.cards:
            card.draw(self.screen)

        # Draw labels above controls. Labels are stored in
        # ``self.label_surfaces`` with base positions in
        # ``self.label_bases``. We apply the current scroll offset to
        # compute the actual y-coordinate.
        for key, surf in self.label_surfaces.items():
            base_pos = self.label_bases.get(key)
            if base_pos is None:
                continue
            x, y = base_pos
            y_scrolled = y + self.scroll_y
            # Only draw if the label is within the visible area (optional)
            if GRID_TOP - 50 <= y_scrolled <= GRID_BOTTOM + 50:
                self.screen.blit(surf, (x, y_scrolled))

        # Draw inputs
        for input_box in self.inputs.values():
            input_box.draw(self.screen)
        # Draw checkboxes
        for checkbox in self.checkboxes.values():
            checkbox.draw(self.screen)
        # Draw sliders
        for slider in self.sliders.values():
            slider.draw(self.screen)
        # Draw dropdowns
        for dropdown in self.dropdowns.values():
            dropdown.draw(self.screen)

        # Draw values aligned to the right of sliders and some inputs
        # Beta slider
        if "beta" in self.sliders:
            self._draw_value_right(self.sliders["beta"], f"β = {self.sliders['beta'].value:.2f}")
        # Distancing factor and quarantine rate
        if "dist_factor" in self.sliders:
            self._draw_value_right(self.sliders["dist_factor"], f"{self.sliders['dist_factor'].value*100:.0f}%")
        if "quar_rate" in self.sliders:
            self._draw_value_right(self.sliders["quar_rate"], f"{self.sliders['quar_rate'].value*100:.0f}%")
        # Vaccination sliders
        for key in ["vac_0_17", "vac_18_49", "vac_50_64", "vac_65p"]:
            if key in self.sliders:
                self._draw_value_right(self.sliders[key], f"{self.sliders[key].value*100:.0f}%")
        # Comorbidity sliders
        for key in ["comorb_0_17", "comorb_18_49", "comorb_50_64", "comorb_65p"]:
            if key in self.sliders:
                self._draw_value_right(self.sliders[key], f"{self.sliders[key].value*100:.0f}%")
        # Compliance sliders
        if "comp_mean" in self.sliders:
            self._draw_value_right(self.sliders["comp_mean"], f"{self.sliders['comp_mean'].value*100:.0f}%")
        if "comp_std" in self.sliders:
            self._draw_value_right(self.sliders["comp_std"], f"{self.sliders['comp_std'].value:.2f}")
        # Timing sliders
        if "incub" in self.sliders:
            self._draw_value_right(self.sliders["incub"], f"{int(self.sliders['incub'].value)}")
        if "recov" in self.sliders:
            self._draw_value_right(self.sliders["recov"], f"{int(self.sliders['recov'].value)}")

        # Draw dropdown value maybe? Currently dropdown value drawn internally

        # Fixed header background (to ensure title area is not affected by scroll)
        header_rect = pygame.Rect(0, 0, WIDTH, HEADER_H)
        pygame.draw.rect(self.screen, BG, header_rect)

        # Fixed titles (drawn after scrollable content to ensure they stay on top)
        try:
            title_surf = self.title_font.render(
                "Simulador Epidemiológico SEIRD", True, PRIMARY
            )
            subtitle_surf = self.subtitle_font.render(
                "Configura los parámetros antes de iniciar la simulación",
                True,
                SECONDARY,
            )
        except Exception:
            title_surf = self.title_font.render(
                "Simulador Epidemiológico SEIRD", True, DARK
            )
            subtitle_surf = self.subtitle_font.render(
                "Configura los parámetros antes de iniciar la simulación",
                True,
                GRAY,
            )

        self.screen.blit(title_surf, ((WIDTH - title_surf.get_width()) // 2, TITLE_Y))
        self.screen.blit(subtitle_surf, ((WIDTH - subtitle_surf.get_width()) // 2, SUBTITLE_Y))

        # Buttons and footer
        self.btn_start.draw(self.screen)
        self.btn_preset.draw(self.screen)
        info = "💡 Ajusta y pulsa “Iniciar simulación”. ESC en la simulación para volver al menú."
        info_font = pygame.font.SysFont("Segoe UI", 12)
        try:
            info_surf = info_font.render(info, True, SECONDARY)
        except Exception:
            info_surf = info_font.render(info, True, DARK)
        self.screen.blit(info_surf, (MARGIN, HEIGHT - 28))

    # ---------- Main loop ----------
    def run(self):
        """Run the main event/render loop until the user exits or starts the simulation."""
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