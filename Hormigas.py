import pygame
import random
import math

# ----------------------------
# CONFIGURACIÓN
# ----------------------------
WIDTH, HEIGHT = 800, 600
NUM_ANTS = 60

# Nido y Comida
NEST_POS = pygame.Vector2(100, 300)
FOOD_POS = pygame.Vector2(700, 300)
NEST_RADIUS = 30
FOOD_RADIUS = 30

# Comportamiento
ANT_SPEED = 3
SENSOR_RADIUS_SQ = 50 ** 2  # Radio de visión de las hormigas (al cuadrado por rendimiento)
PHEROMONE_RATE = 5          # Deja una feromona cada X frames
EVAPORATION_RATE = 0.003    # Qué tan rápido desaparece la feromona por frame

# Colores
BG_COLOR = (20, 20, 20)
NEST_COLOR = (100, 100, 255)   # Azul
FOOD_COLOR = (100, 255, 100)   # Verde
ANT_COLOR = (200, 200, 200)    # Blanco grisáceo (Buscando)
ANT_FOOD_COLOR = (255, 200, 0) # Amarillo (Regresando con comida)

# ----------------------------
# CLASE FEROMONA
# ----------------------------
class Pheromone:
    def __init__(self, pos):
        self.pos = pygame.Vector2(pos)
        self.strength = 1.0  # Inicia al 100% de fuerza

    def update(self):
        self.strength -= EVAPORATION_RATE
        return self.strength > 0  # Retorna False si ya debe desaparecer

    def draw(self, screen):
        # Interpolar color entre el fondo y un color cian dependiendo de la fuerza
        r = int(BG_COLOR[0] + (0 - BG_COLOR[0]) * self.strength)
        g = int(BG_COLOR[1] + (255 - BG_COLOR[1]) * self.strength)
        b = int(BG_COLOR[2] + (255 - BG_COLOR[2]) * self.strength)
        
        # Limitar colores para evitar errores
        color = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
        pygame.draw.circle(screen, color, (int(self.pos.x), int(self.pos.y)), 2)

# ----------------------------
# CLASE HORMIGA
# ----------------------------
class Ant:
    def __init__(self):
        self.pos = pygame.Vector2(NEST_POS)
        # Dirección inicial aleatoria
        angle = random.uniform(0, math.pi * 2)
        self.vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * ANT_SPEED
        self.has_food = False
        self.timer = 0

    def update(self, pheromones):
        self.timer += 1
        desired_vel = None

        if self.has_food:
            # 1. TIENE COMIDA: Regresar al nido directamente
            direction = NEST_POS - self.pos
            if direction.length() > 0:
                desired_vel = direction.normalize() * ANT_SPEED

            # Dejar rastro de feromona
            if self.timer % PHEROMONE_RATE == 0:
                pheromones.append(Pheromone(self.pos))

            # Si llega al nido, deja la comida y se da la vuelta
            if self.pos.distance_squared_to(NEST_POS) < NEST_RADIUS ** 2:
                self.has_food = False
                self.vel *= -1 

        else:
            # 2. NO TIENE COMIDA: Buscar comida o seguir feromonas
            
            # Si encuentra la comida, la toma y se da la vuelta
            if self.pos.distance_squared_to(FOOD_POS) < FOOD_RADIUS ** 2:
                self.has_food = True
                self.vel *= -1
            else:
                # Buscar la feromona más fuerte y cercana dentro de su rango
                best_pheromone = None
                max_strength = 0
                
                for p in pheromones:
                    dist_sq = self.pos.distance_squared_to(p.pos)
                    if dist_sq < SENSOR_RADIUS_SQ:
                        # Evitar que siga feromonas que están detrás de ella (producto punto)
                        to_p = (p.pos - self.pos)
                        if to_p.length() > 0:
                            to_p = to_p.normalize()
                            # Si está aproximadamente frente a la hormiga
                            if self.vel.normalize().dot(to_p) > 0.3:
                                if p.strength > max_strength:
                                    max_strength = p.strength
                                    best_pheromone = p
                
                if best_pheromone:
                    # Seguir la feromona encontrada
                    direction = best_pheromone.pos - self.pos
                    if direction.length() > 0:
                        desired_vel = direction.normalize() * ANT_SPEED
                else:
                    # Comportamiento de "vagabundeo" aleatorio (Wander)
                    wander_angle = random.uniform(-0.5, 0.5)
                    self.vel = self.vel.rotate_rad(wander_angle)
                    desired_vel = self.vel

        # Aplicar fuerza de giro (Steering) para que el movimiento sea suave
        if desired_vel:
            steer = desired_vel - self.vel
            # Limitar la velocidad de giro
            if steer.length() > 0.5:
                steer.scale_to_length(0.5)
            
            self.vel += steer
            if self.vel.length() > 0:
                self.vel.scale_to_length(ANT_SPEED)

        # Actualizar posición
        self.pos += self.vel

        # Rebotar en los bordes de la pantalla para que no se escapen
        if self.pos.x < 0 or self.pos.x > WIDTH:
            self.vel.x *= -1
            self.pos.x = max(0, min(WIDTH, self.pos.x))
        if self.pos.y < 0 or self.pos.y > HEIGHT:
            self.vel.y *= -1
            self.pos.y = max(0, min(HEIGHT, self.pos.y))

    def draw(self, screen):
        color = ANT_FOOD_COLOR if self.has_food else ANT_COLOR
        pygame.draw.circle(screen, color, (int(self.pos.x), int(self.pos.y)), 3)

# ----------------------------
# BUCLE PRINCIPAL
# ----------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Simulación de Hormigas y Feromonas")
    clock = pygame.time.Clock()

    ants = [Ant() for _ in range(NUM_ANTS)]
    pheromones = []

    running = True
    while running:
        clock.tick(60) # A 60 FPS fluidos

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Actualizar feromonas (y eliminar las que ya se evaporaron)
        alive_pheromones = []
        for p in pheromones:
            if p.update():
                alive_pheromones.append(p)
        pheromones = alive_pheromones

        # Actualizar hormigas
        for ant in ants:
            ant.update(pheromones)

        # DIBUJAR TODO
        screen.fill(BG_COLOR)

        # Dibujar Nido y Comida
        pygame.draw.circle(screen, NEST_COLOR, (int(NEST_POS.x), int(NEST_POS.y)), NEST_RADIUS)
        pygame.draw.circle(screen, FOOD_COLOR, (int(FOOD_POS.x), int(FOOD_POS.y)), FOOD_RADIUS)

        # Dibujar Feromonas
        for p in pheromones:
            p.draw(screen)

        # Dibujar Hormigas
        for ant in ants:
            ant.draw(screen)

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()