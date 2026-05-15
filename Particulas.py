"""
ALGORITMO PSO - Particle Swarm Optimization

"""

import pygame
import random

# ----------------------------
# CONFIGURACIÓN VISUAL
# ----------------------------
WIDTH, HEIGHT = 800, 600
SCREEN_CENTER = pygame.Vector2(WIDTH / 2, HEIGHT / 2)

# ----------------------------
# PARÁMETROS DEL PSO
# ----------------------------
POPULATION_SIZE = 50   # Número de partículas del enjambre
ITERATIONS = 200       # Número de iteraciones del algoritmo

# Parámetros clásicos del PSO
w = 0.5   # Inercia: mantiene parte de la velocidad actual
c1 = 1.0  # Componente cognitivo: regresar a mejor posición personal
c2 = 2.0  # Componente social: seguir a la mejor partícula global

MAX_SPEED = 6  # Límite de velocidad para estabilidad visual

# Colores
BG_COLOR = (20, 20, 20)
PARTICLE_COLOR = (200, 200, 200)
LEADER_COLOR = (255, 50, 50)
GOAL_MARK_COLOR = (0, 255, 0)

# ----------------------------
# FUNCIÓN OBJETIVO
# ----------------------------
def calcular_aptitud(pos):
    """
    FUNCIÓN OBJETIVO A MINIMIZAR

    f(x,y) = distancia euclidiana al centro de la pantalla.
    El mínimo ideal es 0.
    """
    return pos.distance_to(SCREEN_CENTER)

# ----------------------------
# CLASE PARTÍCULA
# ----------------------------
class Particle:
    def __init__(self):
        # Inicialización aleatoria de posición y velocidad
        self.pos = pygame.Vector2(random.uniform(0, WIDTH), random.uniform(0, HEIGHT))
        self.vel = pygame.Vector2(random.uniform(-MAX_SPEED, MAX_SPEED),
                                  random.uniform(-MAX_SPEED, MAX_SPEED))

        # Mejor posición personal (pBest)
        self.aptitud_actual = calcular_aptitud(self.pos)
        self.best_pos = pygame.Vector2(self.pos)
        self.best_aptitud = self.aptitud_actual

    def update(self, gbest_pos):
        # Números aleatorios del PSO
        r1, r2 = random.random(), random.random()

        # ECUACIÓN PRINCIPAL DEL PSO
        # v = w*v + c1*r1*(pbest - x) + c2*r2*(gbest - x)
        cognitive = c1 * r1 * (self.best_pos - self.pos)
        social = c2 * r2 * (gbest_pos - self.pos)

        self.vel = (w * self.vel) + cognitive + social

        # Limitar velocidad
        if self.vel.length() > MAX_SPEED:
            self.vel.scale_to_length(MAX_SPEED)

        # Actualizar posición
        self.pos += self.vel

        # Mantener partículas dentro de la pantalla
        self.pos.x = max(0, min(WIDTH, self.pos.x))
        self.pos.y = max(0, min(HEIGHT, self.pos.y))

        # Evaluar nueva posición
        self.aptitud_actual = calcular_aptitud(self.pos)

        # Actualizar mejor posición personal
        if self.aptitud_actual < self.best_aptitud:
            self.best_aptitud = self.aptitud_actual
            self.best_pos = pygame.Vector2(self.pos)

    def draw(self, screen, is_leader=False):
        color = LEADER_COLOR if is_leader else PARTICLE_COLOR
        radius = 5 if is_leader else 3
        pygame.draw.circle(screen, color, (int(self.pos.x), int(self.pos.y)), radius)

# ----------------------------
# PROGRAMA PRINCIPAL
# ----------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("PSO - Optimización por Enjambre de Partículas")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 22)

    # 1️⃣ Crear enjambre
    swarm = [Particle() for _ in range(POPULATION_SIZE)]

    # 2️⃣ Inicializar mejor global (gBest)
    gbest_pos = pygame.Vector2(swarm[0].pos)
    gbest_aptitud = swarm[0].aptitud_actual
    leader_index = 0

    iteration = 0
    running = True

    while running:
        clock.tick(30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # CICLO PRINCIPAL DEL PSO
        if iteration < ITERATIONS:

            current_leader_aptitud = float('inf')
            temp_leader_index = leader_index

            for i, particula in enumerate(swarm):
                particula.update(gbest_pos)

                if particula.aptitud_actual < current_leader_aptitud:
                    current_leader_aptitud = particula.aptitud_actual
                    temp_leader_index = i

            # Actualizar mejor global del enjambre
            if current_leader_aptitud < gbest_aptitud:
                gbest_aptitud = current_leader_aptitud
                gbest_pos = pygame.Vector2(swarm[temp_leader_index].pos)
                leader_index = temp_leader_index

            iteration += 1
            print(f"Iteración {iteration}: Mejor aptitud global = {gbest_aptitud:.4f}")

        # ---------------- DIBUJO ----------------
        screen.fill(BG_COLOR)

        # Centro objetivo
        pygame.draw.circle(screen, GOAL_MARK_COLOR,
                           (int(SCREEN_CENTER.x), int(SCREEN_CENTER.y)), 10, 2)

        # Dibujar partículas
        for i, particula in enumerate(swarm):
            particula.draw(screen, is_leader=(i == leader_index))

        # Texto en pantalla
        text_gen = font.render(f"Iteración: {iteration}/{ITERATIONS}", True, (255,255,255))
        text_dist = font.render(f"Mejor distancia: {gbest_aptitud:.2f}", True, (255,255,255))
        screen.blit(text_gen, (10, 10))
        screen.blit(text_dist, (10, 35))

        pygame.display.flip()

    # RESULTADOS FINALES
    print("\nRESULTADO FINAL DEL ALGORITMO")
    print("--------------------------------")
    print(f"Mejor posición encontrada: ({gbest_pos.x:.2f}, {gbest_pos.y:.2f})")
    print(f"Distancia mínima al centro: {gbest_aptitud:.4f}")
    print(f"Iteraciones ejecutadas: {iteration}")

    pygame.quit()

if __name__ == "__main__":
    main()