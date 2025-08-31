import pygame
import random
import numpy as np
from ga.ga_core import GeneticAlgorithm
from car import Car
from traffic_light import TrafficLight


class TrafficSimulation:
    def __init__(self):
        pygame.init()
        self.SCREEN_WIDTH = 800
        self.SCREEN_HEIGHT = 600
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("AlgoFest - GA Traffic Optimization")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)

        # Simple 2-road intersection (one horizontal + one vertical)
        self.lanes = [
            {'rect': pygame.Rect(0, 380, self.SCREEN_WIDTH, 40), 'direction': 'horizontal'},
            {'rect': pygame.Rect(380, 0, 40, self.SCREEN_HEIGHT), 'direction': 'vertical'}
        ]
        self.traffic_lights = {
            'horizontal': TrafficLight(380, 400, initial_state='green'),
            'vertical': TrafficLight(400, 380, initial_state='red')
        }

        # Stop lines (where cars should stop for red)
        self.stop_lines = {
            'east':  pygame.Rect(360, 380, 20, 40),
            'west':  pygame.Rect(420, 380, 20, 40),
            'north': pygame.Rect(380, 420, 40, 20),
            'south': pygame.Rect(380, 360, 40, 20)
        }

        # Spawning points (x, y, direction)
        self.start_points = [
            (50, 390, 'east'),
            (410, 0, 'south'),
            (750, 390, 'west'),
            (390, 600, 'north')
        ]

        # Start with one car per approach
        self.cars = [
            Car(50, 390, 'east'),
            Car(410, 50, 'south'),
            Car(750, 390, 'west'),
            Car(390, 550, 'north'),
        ]

        # GA parameters
        self.POPULATION_SIZE = 24
        self.GENE_LENGTH = 3                       # [green_h, yellow_h, red_h]
        self.MUTATION_RATE = 0.12
        self.MIN_PHASE = 50
        self.MAX_PHASE = 500
        self.MAX_GENERATIONS = 200

        self.ga = GeneticAlgorithm(
            population_size=self.POPULATION_SIZE,
            gene_length=self.GENE_LENGTH,
            mutation_rate=self.MUTATION_RATE,
            min_val=self.MIN_PHASE,
            max_val=self.MAX_PHASE,
            crossover_method="uniform",            # try "single" too
        )
        self.generation = 0
        self.individual_index = 0
        self.fitness_scores = []

        # Timers
        self.phase_timer = 0                       # counts frames within current signal cycle
        self.eval_timer = 0                        # counts frames within this individual's evaluation
        self.EVALUATION_DURATION = 1200            # frames per individual (~20s @ 60fps)

        # Fitness components
        self.current_individual_wait = 0    # sum of car wait times
        self.cars_passed = 0

        # Spawning control
        self.last_spawn_time = pygame.time.get_ticks()
        self.SPAWN_INTERVAL_MS = 800
        self.spawn_index = 0

    # --------- Rendering helpers ---------
    def draw_light_timeline(self, schedule):
        bar_x, bar_y = 10, 130
        bar_width, bar_height = 300, 20
        total = max(1, int(schedule.sum()))
        colors = [(0, 255, 0), (255, 255, 0), (255, 0, 0)]  # green, yellow, red
        phases = ['green', 'yellow', 'red']
        offset = 0
        for i, duration in enumerate(schedule):
            phase_width = int(bar_width * (duration / total))
            pygame.draw.rect(self.screen, colors[i], (bar_x + offset, bar_y, phase_width, bar_height))
            label = self.font.render(f"{phases[i]} ({int(duration)})", True, (255, 255, 255))
            # Adjust label x to add more spacing, and y to be below bar with more margin
            label_x = bar_x + offset + 10 if i == 0 else bar_x + offset + 35 if i == 1 else bar_x + offset + 20
            self.screen.blit(label, (label_x, bar_y + bar_height + 15))
            offset += phase_width
        pygame.draw.rect(self.screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)
        title = self.font.render("Current Traffic Light Schedule", True, (255, 255, 255))
        self.screen.blit(title, (bar_x, bar_y - 40))

    def draw_graph(self, best_hist, avg_hist):
        if len(best_hist) < 2:
            return
        graph_w, graph_h = 260, 120
        gx = self.SCREEN_WIDTH - graph_w - 10
        gy = 10
        window = pygame.Rect(gx, gy, graph_w, graph_h)
        pygame.draw.rect(self.screen, (50, 50, 50), window)
        pygame.draw.rect(self.screen, (255, 255, 255), window, 2)

        xmin, xmax = 0, max(1, len(best_hist) - 1)
        ymin = min(min(best_hist), min(avg_hist))
        ymax = max(max(best_hist), max(avg_hist))
        if ymax - ymin < 1e-6:
            return

        def to_screen(i, v):
            x = gx + (i / (xmax if xmax > 0 else 1)) * graph_w
            y = gy + (1 - (v - ymin) / (ymax - ymin)) * graph_h
            return (x, y)

        # Best (green) and Avg (yellow)
        best_pts = [to_screen(i, v) for i, v in enumerate(best_hist)]
        avg_pts = [to_screen(i, v) for i, v in enumerate(avg_hist)]
        if len(best_pts) > 1:
            pygame.draw.lines(self.screen, (0, 255, 0), False, best_pts, 2)
        if len(avg_pts) > 1:
            pygame.draw.lines(self.screen, (255, 255, 0), False, avg_pts, 2)

        # Legend
        self.screen.blit(self.font.render("Best", True, (0, 255, 0)), (gx + 6, gy + 6))
        self.screen.blit(self.font.render("Avg", True, (255, 255, 0)), (gx + 60, gy + 6))

    # --------- Simulation helpers ---------
    def check_car_collision_ahead(self, car, all_cars, lookahead=20):
        """Simple same-lane forward collision check."""
        for other in all_cars:
            if car is other or car.direction != other.direction:
                continue
            if car.direction == 'north':
                detection = pygame.Rect(car.x, car.y - lookahead, car.width, car.height)
            elif car.direction == 'south':
                detection = pygame.Rect(car.x, car.y + lookahead, car.width, car.height)
            elif car.direction == 'east':
                detection = pygame.Rect(car.x + lookahead, car.y, car.width, car.height)
            else:  # west
                detection = pygame.Rect(car.x - lookahead, car.y, car.width, car.height)
            if detection.colliderect(other.rect):
                return True
        return False

    def update_lights_from_schedule(self, schedule):
        """Assign H/V states based on current phase timer and schedule."""
        g, y, r = int(schedule[0]), int(schedule[1]), int(schedule[2])
        cycle = g + y + r
        t = self.phase_timer % max(1, cycle)

        if t < g:  # horizontal green
            self.traffic_lights['horizontal'].set_state('green')
            self.traffic_lights['vertical'].set_state('red')
        elif t < g + y:  # horizontal yellow
            self.traffic_lights['horizontal'].set_state('yellow')
            self.traffic_lights['vertical'].set_state('red')
        else:  # horizontal red -> vertical green
            self.traffic_lights['horizontal'].set_state('red')
            self.traffic_lights['vertical'].set_state('green')

    def spawn_cars_round_robin(self):
        now = pygame.time.get_ticks()
        if now - self.last_spawn_time < self.SPAWN_INTERVAL_MS:
            return
        spawn_point = self.start_points[self.spawn_index]
        min_spacing = 40
        can_spawn = True
        for c in self.cars:
            # avoid spawning too close on same approach
            if c.direction == spawn_point[2]:
                if spawn_point[2] in ['east', 'west'] and abs(c.x - spawn_point[0]) < min_spacing:
                    can_spawn = False
                elif spawn_point[2] in ['north', 'south'] and abs(c.y - spawn_point[1]) < min_spacing:
                    can_spawn = False
        if can_spawn:
            self.cars.append(Car(*spawn_point))
            self.last_spawn_time = now
            self.spawn_index = (self.spawn_index + 1) % len(self.start_points)



    def run(self):
        running = True
        while running:
            # -------- events --------
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            # -------- GA state --------
            schedule = self.ga.population[self.individual_index]

            # update lights using schedule & timers
            self.update_lights_from_schedule(schedule)

            # timers
            self.phase_timer += 1
            self.eval_timer += 1

            # spawn cars
            self.spawn_cars_round_robin()

            # -------- update cars & accumulate fitness components --------
            for car in self.cars:
                # red/yellow check against stop lines
                at_red = False
                cr = car.rect
                horiz_state = self.traffic_lights['horizontal'].state
                vert_state = self.traffic_lights['vertical'].state

                if car.direction == 'east' and cr.colliderect(self.stop_lines['east']) and horiz_state in ['red', 'yellow']:
                    at_red = True
                elif car.direction == 'west' and cr.colliderect(self.stop_lines['west']) and horiz_state in ['red', 'yellow']:
                    at_red = True
                elif car.direction == 'north' and cr.colliderect(self.stop_lines['north']) and vert_state in ['red', 'yellow']:
                    at_red = True
                elif car.direction == 'south' and cr.colliderect(self.stop_lines['south']) and vert_state in ['red', 'yellow']:
                    at_red = True

                blocked = self.check_car_collision_ahead(car, self.cars)
                car.stopped = at_red or blocked

                # simple acceleration model
                if car.stopped:
                    car.speed = max(0.0, car.speed - car.acceleration)
                    car.time_stopped += 1
                else:
                    car.speed = min(car.max_speed, car.speed + car.acceleration)

                car.move()

                # recycle cars that exit screen & count throughput
                if (car.x > self.SCREEN_WIDTH or car.x < -car.width or
                        car.y > self.SCREEN_HEIGHT or car.y < -car.height):
                    self.cars_passed += 1
                    sx, sy, sd = random.choice(self.start_points)
                    car.reset(sx, sy, sd)

                # accumulate wait for fitness (car wait added)
                self.current_individual_wait += car.time_stopped

            # -------- individual evaluation end? --------
            if self.eval_timer >= self.EVALUATION_DURATION:
                # New fitness: normalize wait by throughput (lower is better)
                total_passed = max(1, self.cars_passed)
                fitness = self.current_individual_wait / total_passed

                self.fitness_scores.append(fitness)

                # reset accumulators for next individual
                self.current_individual_wait = 0
                self.cars_passed = 0
                self.eval_timer = 0

                # move to next individual or evolve
                self.individual_index += 1
                if self.individual_index >= self.POPULATION_SIZE:
                    self.ga.evolve(
                        self.fitness_scores,
                        generation=self.generation,
                        max_generations=self.MAX_GENERATIONS
                    )
                    # guard: histories updated inside ga.evolve
                    print(f"Generation {self.generation} complete. "
                          f"Best: {self.ga.best_history[-1]:.3f}, "
                          f"Avg: {self.ga.avg_history[-1]:.3f}")
                    self.individual_index = 0
                    self.fitness_scores = []
                    self.generation += 1

            # -------- rendering --------
            self.screen.fill((0, 0, 0))

            # roads
            for lane in self.lanes:
                pygame.draw.rect(self.screen, (100, 100, 100), lane['rect'])

            # stop lines
            for rect in self.stop_lines.values():
                pygame.draw.rect(self.screen, (255, 255, 0), rect, 1)

            # lights & cars
            for light in self.traffic_lights.values():
                light.draw(self.screen)
            for car in self.cars:
                car.draw(self.screen)

            # HUD
            self.screen.blit(self.font.render(f"Generation: {self.generation}", True, (255, 255, 255)), (10, 10))
            self.screen.blit(self.font.render(f"Individual: {self.individual_index+1}/{self.POPULATION_SIZE}", True, (255, 255, 255)), (10, 35))
            self.screen.blit(self.font.render(f"Eval timer: {self.eval_timer}/{self.EVALUATION_DURATION}", True, (255, 255, 255)), (10, 60))
            self.screen.blit(self.font.render(f"Cars passed: {self.cars_passed}", True, (0, 255, 255)), (10, 110))

            # improvement %
            if len(self.ga.best_history) >= 2:
                base = self.ga.best_history[0]
                curr = self.ga.best_history[-1]
                if base > 0:
                    imp = (base - curr) / base * 100.0
                    self.screen.blit(self.font.render(f"Improvement: {imp:.1f}% (best)", True, (0, 255, 0)), (10, 135))

            # schedule timeline + graphs
            self.draw_light_timeline(schedule)
            self.draw_graph(self.ga.best_history, self.ga.avg_history)

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()


if __name__ == "__main__":
    TrafficSimulation().run()
