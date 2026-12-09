# Juego del gato contra IA

Implementación del clásico juego del gato (tic-tac-toe) en Python con Pygame. El jugador humano usa los círculos amarillos y la IA las equis rojas. La IA emplea el algoritmo **minimax**, por lo que **nunca pierde**: bloquea tus jugadas ganadoras y gana siempre que puede.

## Requisitos

- Python 3.10 o superior
- Pygame

## Instalación

```bash
python3 -m pip install -r requirements.txt
```

También puedes instalar Pygame directamente:

```bash
python3 -m pip install pygame
```

## Ejecución

Desde la carpeta del proyecto:

```bash
python3 gato.py
```

## Controles

- **Clic izquierdo**: coloca tu círculo en una casilla vacía.
- **R**: reinicia la partida (también funciona una vez terminada).
- Cerrar la ventana para salir.

Al terminar la partida se muestra en pantalla quién ganó o si hubo empate, junto con la instrucción para volver a jugar. La IA juega con una breve pausa después de tu movimiento para que puedas seguir el turno.

## Tetris 2D

Implementación del Tetris clásico en Python con Pygame en `tetris.py`: siete piezas con bolsa aleatoria, rotación con corrección de paredes, pieza fantasma, guardado de pieza, niveles y puntuación.

```bash
python3 tetris.py
```

### Controles del Tetris

- **Izquierda / Derecha**: mover la pieza.
- **Abajo**: bajar un paso (puntúa).
- **Arriba o X**: girar en sentido horario; **Z**: girar en sentido antihorario.
- **Espacio**: dejar caer la pieza hasta el fondo.
- **C**: guardar/intercambiar pieza; **P**: pausa; **R**: reiniciar.
- **Esc** o cerrar la ventana: salir.

## Snake 8-Bit

Implementación del Snake clásico en Python con Pygame en `snake.py`, con estética retro de bloques tipo 8 bits: cuadrícula visible, serpiente pixelada, comida brillante, puntuación y aumento progresivo de velocidad.

```bash
python3 snake.py
```

### Controles del Snake

- **Flechas o WASD**: mover la serpiente.
- **P**: pausar/reanudar.
- **R**: reiniciar la partida.
- **Esc** o cerrar la ventana: salir.

## Pong 8-Bit

Implementación del Pong clásico en Python con Pygame en `pong.py`, con estética retro de bloques 8 bits: paletas pixeladas, pelota cuadrada, línea central discontinua, marcador y CPU básica.

```bash
python3 pong.py
```

### Controles del Pong

- **W/S o Flechas arriba/abajo**: mover la paleta del jugador.
- **P**: pausar/reanudar.
- **R**: reiniciar la partida.
- **Esc** o cerrar la ventana: salir.

## Breakout 8-Bit

Implementación del Breakout clásico en Python con Pygame en `breakout.py`, con estética retro de bloques 8 bits: ladrillos de colores, paleta y pelota pixeladas, vidas, puntuación y estados de victoria/derrota.

```bash
python3 breakout.py
```

### Controles del Breakout

- **Flechas izquierda/derecha o A/D**: mover la paleta.
- **Espacio**: lanzar la pelota.
- **P**: pausar/reanudar.
- **R**: reiniciar la partida.
- **Esc** o cerrar la ventana: salir.

## Space Invaders 8-Bit

Implementación de Space Invaders en Python con Pygame en `space_invaders.py`, con estética retro 8 bits: formación de invasores, disparos, escudos destructibles, vidas, puntuación y aumento de velocidad al quedar menos enemigos.

```bash
python3 space_invaders.py
```

### Controles de Space Invaders

- **Flechas izquierda/derecha o A/D**: mover la nave.
- **Espacio**: disparar.
- **P**: pausar/reanudar.
- **R**: reiniciar la partida.
- **Esc** o cerrar la ventana: salir.

## Asteroids 8-Bit

Implementación de Asteroids en Python con Pygame en `asteroids.py`, con estética retro 8 bits: nave triangular, asteroides irregulares que se dividen, inercia, disparos, envoltura de pantalla, oleadas y vidas.

```bash
python3 asteroids.py
```

### Controles de Asteroids

- **Flechas izquierda/derecha o A/D**: rotar la nave.
- **Flecha arriba o W**: impulsar.
- **Espacio**: disparar.
- **P**: pausar/reanudar.
- **R**: reiniciar la partida.
- **Esc** o cerrar la ventana: salir.

## Flappy Bird 8-Bit

Implementación de Flappy Bird en Python con Pygame en `flappy.py`, con estética retro 8 bits: pájaro y tuberías pixeladas, gravedad, salto, desplazamiento del suelo, puntuación y mejor marca.

```bash
python3 flappy.py
```

### Controles de Flappy Bird

- **Espacio, flecha arriba, W o clic izquierdo**: aletear/saltar.
- **P**: pausar/reanudar.
- **R**: reiniciar la partida.
- **Esc** o cerrar la ventana: salir.

## Estructura del proyecto

| Archivo | Contenido |
| --- | --- |
| `gato.py` | Lógica del juego, IA e interfaz gráfica |
| `tetris.py` | Tetris 2D con Pygame |
| `snake.py` | Snake 2D con estética retro 8-bit |
| `pong.py` | Pong 2D con estética retro 8-bit |
| `breakout.py` | Breakout 2D con estética retro 8-bit |
| `space_invaders.py` | Space Invaders 2D con estética retro 8-bit |
| `asteroids.py` | Asteroids 2D con estética retro 8-bit |
| `flappy.py` | Flappy Bird 2D con estética retro 8-bit |
| `gato_UML_clases` | Diagrama de clases del diseño original (SVG) |
| `diagrama_secuencia.svg` | Diagrama de secuencia del flujo de juego (SVG) |
| `requirements.txt` | Dependencias del proyecto |
| `.gitignore` | Archivos excluidos de Git |
| `LICENSE` | Licencia MIT |

## Datos

- Autor: Dr. Aldo Gonzalez Vazquez
- Versión: 2.0
- Fecha: 20/02/2024
- Licencia: MIT
