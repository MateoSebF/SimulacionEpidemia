# Simulación Epidemiológica SEIRD

Una simulación interactiva de propagación epidemiológica basada en el modelo SEIRD (Susceptible, Exposed, Infected, Recovered, Dead) desarrollada en Python con Pygame.

## Características

- **Modelo SEIRD completo**: Incluye todos los estados epidemiológicos
- **Estratificación por edad**: Diferentes perfiles de riesgo por grupos etarios
- **Heterogeneidad intra-grupo**: Variabilidad individual dentro de cada grupo etario
- **Sistema de contención automática**: Mantiene toda la población dentro del área de simulación
- **Sistema de recuperación avanzado**: Tiempos variables, efectos a largo plazo, inmunidad temporal
- **Intervenciones de salud pública**: Distanciamiento social y cuarentena
- **Vacunación**: Efectos de la vacunación en susceptibilidad, infectividad y mortalidad
- **Comorbilidades**: Factores de riesgo adicionales
- **Cumplimiento variable**: Adherencia individual a las medidas
- **Radios de contacto individuales**: Cada persona tiene su propio radio de contacto
- **Eficacia vacunal individual**: Variabilidad en la respuesta a la vacunación
- **Visualización en tiempo real**: Interfaz gráfica interactiva con indicadores especiales
- **Análisis de datos avanzado**: Herramientas comprehensivas de análisis y visualización
- **Análisis de heterogeneidad**: Herramientas para estudiar la variabilidad poblacional

## Estructura del Proyecto

```
ProyectoInfecciones/
├── main.py                 # Archivo original (monolítico)
├── main_new.py            # Nuevo punto de entrada
├── config/
│   ├── __init__.py
│   └── constants.py       # Constantes y configuración
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── parameters.py  # Clase de parámetros
│   │   └── person.py      # Modelo de persona con heterogeneidad
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── components.py  # Componentes de UI
│   │   ├── menu_screen.py # Pantalla de menú
│   │   └── simulation_screen.py # Pantalla de simulación
│   ├── simulation/
│   │   ├── __init__.py
│   │   ├── engine.py      # Motor de simulación
│   │   ├── wall_system.py # Sistema de paredes y barreras
│   │   └── recovery_system.py # Sistema de recuperación avanzado
│   └── data/
│       ├── __init__.py
│       ├── collector.py   # Recolección y análisis de datos
│       ├── heterogeneity_analyzer.py # Análisis de heterogeneidad
│       └── advanced_analyzer.py # Análisis avanzado integral
├── test_heterogeneity.py  # Script de prueba de heterogeneidad
├── test_advanced_systems.py # Script de prueba de sistemas avanzados
└── README.md              # Este archivo
```

## Instalación y Uso

### Requisitos
- Python 3.8+
- pygame
- pandas
- matplotlib

### Instalación de dependencias
```bash
pip install pygame pandas matplotlib
```

### Ejecución
```bash
# Ejecutar la simulación principal
python main_new.py

# Probar la heterogeneidad (opcional)
python test_heterogeneity.py

# Probar sistemas avanzados (paredes y recuperación)
python test_advanced_systems.py
```

## Controles

### Menú de Configuración
- Configure todos los parámetros de la simulación
- Ajuste intervenciones de salud pública
- Defina tasas de vacunación y comorbilidad por grupo etario
- Seleccione distribución demográfica

### Durante la Simulación
- **SPACE**: Pausar/Reanudar
- **R**: Reiniciar simulación
- **W**: Cambiar layout de paredes (5 opciones disponibles)
- **H**: Mostrar análisis de heterogeneidad poblacional
- **V**: Mostrar estadísticas de recuperación avanzada
- **A**: Mostrar análisis comprensivo (múltiples figuras separadas)
- **G**: Mostrar todas las gráficas organizadas (sin amontonamiento)
- **D**: Crear dashboard unificado compacto
- **ESC**: Volver al menú principal

## Parámetros Configurables

### Epidemiológicos
- **β (beta)**: Tasa base de transmisión
- **Tiempo de incubación**: Período desde exposición hasta infectividad
- **Tiempo de recuperación**: Duración de la infección

### Intervenciones
- **Distanciamiento social**: Reducción en contactos
- **Cuarentena**: Aislamiento de casos sintomáticos

### Demográficos
- **Distribución por edad**: Proporciones de cada grupo etario
- **Tasas de vacunación**: Por grupo de edad
- **Prevalencia de comorbilidades**: Por grupo de edad

## Sistema de Contención Automática

Implementa **contención automática** que mantiene a toda la población dentro del área de simulación:

### Características del Sistema
- **Siempre activo**: Las paredes de contención están automáticamente presentes
- **Perímetro completo**: Bordes sólidos que evitan que la población salga del mapa
- **Contención garantizada**: Toda la población permanece visible y analizable
- **Sin configuración**: No requiere activación manual, funciona automáticamente

### Características Técnicas
- **Margen de contención**: 10 pixels desde cada borde del área
- **Paredes sólidas**: Rebote completo al contacto
- **Área máxima útil**: Aprovecha casi toda la superficie disponible
- **Transmisión bloqueada**: Las paredes bloquean completamente la transmisión a través de ellas

### Ventajas de la Contención Automática
- **Datos consistentes**: Población estable para análisis confiable
- **Visualización completa**: Toda la población siempre visible
- **Simplicidad**: No requiere controles adicionales
- **Realismo**: Simula límites naturales de una comunidad contenida

La simulación incluye un **sistema avanzado de paredes** que permite crear entornos urbanos realistas:

### Tipos de Paredes
- **Sólidas (púrpura)**: Bloquean completamente el movimiento y la transmisión
- **Permeables (rosa punteada)**: Reducen velocidad de movimiento y transmisión, pero permiten cierto paso

### Layouts Disponibles
1. **Sin paredes**: Espacio completamente abierto
2. **Ciudad básica**: Calles principales y algunos edificios
3. **Barrios separados**: Comunidades con conexiones limitadas
4. **Hospital central**: Área protegida central con entradas controladas
5. **Edificios complejos**: Múltiples estructuras de diferentes tamaños

### Efectos en la Simulación
- **Movimiento**: Las personas rebotan en paredes sólidas, se ralentizan en permeables
- **Transmisión**: Las paredes sólidas bloquean contagios, las permeables los reducen
- **Realismo**: Simula efectos de infraestructura urbana en propagación epidemiológica

## Sistema de Recuperación Avanzado

Implementa un **modelo de recuperación sofisticado** con múltiples factores:

### Características del Sistema
- **Tiempos variables**: Distribución normal en lugar de tiempo fijo
- **Efectos por edad**: Jóvenes se recuperan más rápido, adultos mayores más lento
- **Efectos a largo plazo**: Algunas personas quedan con movilidad reducida
- **Inmunidad temporal**: Posibilidad de reinfección después de un período
- **Tracking detallado**: Estadísticas por grupos de edad y severidad

### Tiempos de Recuperación por Edad
| Grupo Etario | Tiempo Base | Multiplicador | Efectos L.P. | Reinfección |
|--------------|-------------|---------------|--------------|-------------|
| 0-17 años    | 300 ticks   | 0.8x          | 5%           | 15%         |
| 18-49 años   | 500 ticks   | 1.0x          | 12%          | 10%         |
| 50-64 años   | 700 ticks   | 1.3x          | 20%          | 8%          |
| 65+ años     | 900 ticks   | 1.6x          | 35%          | 5%          |

### Indicadores Visuales
- **Anillo rojo**: Persona en cuarentena
- **Anillo gris**: Efectos a largo plazo (movilidad reducida)
- **Punto blanco**: Inmunidad temporal activa

## Heterogeneidad Intra-Grupo

La simulación incluye **heterogeneidad individual** dentro de cada grupo etario. Cada persona tiene valores únicos para:
### Características Individuales
- **Susceptibilidad**: Muestreada de distribución normal específica del grupo
- **IFR (Infection Fatality Rate)**: Tasa de mortalidad individual
- **Probabilidad de ser asintomático**: Varía entre individuos del mismo grupo
- **Radio de contacto**: Distancia individual de transmisión
- **Cumplimiento**: Adherencia personal a medidas de salud pública
- **Eficacia vacunal**: Respuesta individual a la vacunación (si está vacunado)

### Distribuciones por Grupo Etario

| Característica | 0-17 años | 18-49 años | 50-64 años | 65+ años |
|----------------|-----------|------------|------------|----------|
| Susceptibilidad (μ±σ) | 0.8±0.15 | 1.0±0.20 | 1.1±0.25 | 1.3±0.30 |
| IFR (μ±σ) | 0.0002±0.0001 | 0.001±0.0005 | 0.006±0.003 | 0.04±0.02 |
| P(Asintomático) (μ±σ) | 0.60±0.10 | 0.40±0.12 | 0.30±0.10 | 0.20±0.08 |
| Radio contacto (μ±σ) | 10.0±2.0 | 10.0±2.5 | 9.0±2.0 | 8.0±1.5 |
| Cumplimiento (μ±σ) | 0.7±0.25 | 0.7±0.20 | 0.75±0.18 | 0.80±0.15 |

## Análisis de Datos Avanzado

### Nuevas Herramientas de Análisis

#### Análisis Comprensivo (Tecla A)
- **Figuras epidemiológicas**: Curvas SEIRD e infectados por grupo etario
- **Análisis de recuperación**: Distribución de tiempos y efectos a largo plazo
- **Métricas por edad**: Tiempos promedio de recuperación por grupo
- **Velocidad de propagación**: Dinámica de transmisión en el tiempo
- **Resumen estadístico**: Métricas clave consolidadas

#### Gráficas Organizadas (Tecla G)
- **Sistema anti-amontonamiento**: Muestra gráficas espaciadas en el tiempo
- **Guardado automático**: Todas las figuras se guardan en alta resolución
- **Orden por prioridad**: Visualización organizada y lógica

#### Métricas Avanzadas
- **Recovery por grupos de edad**: Tiempos y efectos diferenciados
- **Efectos a largo plazo**: Porcentaje con movilidad reducida
- **Efectividad de paredes**: Impacto en transmisión
- **Inmunidad temporal**: Tracking de reinfecciones
- **Análisis espacial**: Distribución con estructura urbana

#### Exportación de Datos
- **CSV detallado**: Datos temporales completos
- **Reportes de texto**: Resúmenes comprehensivos
- **Gráficos avanzados**: Análisis visual integrado
- **Métricas comparativas**: Entre diferentes configuraciones

## Controles de Simulación

### Controles Básicos
- **ESPACIO**: Pausar/reanudar simulación
- **R**: Reiniciar simulación
- **D**: Activar/desactivar distanciamiento social
- **Q**: Activar/desactivar cuarentena estricta
- **L**: Activar/desactivar lockdown temporal
- **T**: Exportar datos temporales a CSV
- **ESC**: Volver al menú principal

### Controles de Análisis
- **V**: Abrir panel de análisis avanzado y estadísticas de recuperación
- **H**: Mostrar análisis de heterogeneidad por grupo etario

### Visualización
- Personas se muestran con colores según estado epidemiológico
- Bordes grises muestran las paredes de contención (siempre activas)
- Panel de información muestra estadísticas en tiempo real
- Indicadores visuales para personas vacunadas y con efectos a largo plazo

## Resultados

Al finalizar cada simulación se generan:
- **Archivo CSV** con datos temporales detallados
- **Gráficos** de las curvas epidemiológicas
- **Métricas clave**: Pico de infección, ataque, mortalidad total, etc.

## Mejoras Implementadas

### Separación de Responsabilidades
- **Configuración**: Constantes centralizadas
- **Modelos**: Lógica de negocio separada
- **UI**: Interfaz desacoplada de la lógica
- **Simulación**: Motor independiente
- **Datos**: Análisis y persistencia separados

### Mantenibilidad
- Código modular y reutilizable
- Documentación comprensiva
- Nomenclatura clara y consistente
- Fácil extensión y modificación

### Características Técnicas
- Patrones de diseño aplicados
- Separación modelo-vista
- Gestión centralizada de configuración
- Manejo de errores mejorado

## Posibles Extensiones

- Múltiples variantes del virus
- Redes de contacto más complejas
- Movilidad entre regiones
- Efectos estacionales
- Diferentes tipos de vacunas
- Análisis de sensibilidad automatizado

## Licencia

Este proyecto es de uso académico para el curso de AIDA.
