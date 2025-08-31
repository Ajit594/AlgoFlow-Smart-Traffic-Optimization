import random
import numpy as np

class GeneticAlgorithm:
    """
    GA over a vector of phase durations [green_h, yellow_h, red_h].
    Lower fitness is better.
    """
    def __init__(self, population_size: int, gene_length: int, mutation_rate: float,
                 min_val: int = 50, max_val: int = 500, crossover_method: str = "single"):
        self.population_size = population_size
        self.gene_length = gene_length
        self.mutation_rate = mutation_rate
        self.min_val = min_val
        self.max_val = max_val
        self.crossover_method = crossover_method  # "single" or "uniform"

        self.population = self.create_initial_population()
        self.best_history = []     # track best fitness per generation
        self.avg_history = []      # track avg fitness per generation
        self.best_individual = None
        self.best_fitness = float("inf")

    # -------- Population --------
    def create_individual(self) -> np.ndarray:
        # enforce non-zero yellow by biasing middle gene a little
        indiv = np.random.randint(self.min_val, self.max_val, size=self.gene_length)
        indiv[1] = max(indiv[1], self.min_val)  # ensure yellow >= min
        return indiv

    def create_initial_population(self):
        return [self.create_individual() for _ in range(self.population_size)]

    # -------- Selection / Crossover / Mutation --------
    def get_fittest_individual(self, fitness_scores):
        idx = int(np.argmin(fitness_scores))
        return self.population[idx].copy()

    def select_parents(self, fitness_scores):
        # lower score -> higher probability
        inv = 1.0 / (np.array(fitness_scores, dtype=np.float64) + 1e-9)
        p = inv / inv.sum()
        i, j = np.random.choice(len(self.population), size=2, p=p, replace=False)
        return self.population[i], self.population[j]

    def crossover(self, p1: np.ndarray, p2: np.ndarray) -> np.ndarray:
        if self.crossover_method == "uniform":
            mask = np.random.randint(0, 2, size=self.gene_length).astype(bool)
            child = np.where(mask, p1, p2)
        else:  # single-point
            point = random.randint(1, self.gene_length - 1)
            child = np.concatenate([p1[:point], p2[point:]])
        return child

    def mutate(self, indiv: np.ndarray, generation: int = 0, max_generations: int | None = None) -> np.ndarray:
        # adaptive mutation: decay over generations to converge
        rate = self.mutation_rate
        if max_generations:
            rate = max(0.02, self.mutation_rate * (1.0 - (generation / max_generations)))
        for i in range(self.gene_length):
            if random.random() < rate:
                indiv[i] = random.randint(self.min_val, self.max_val)
        return indiv

    # -------- Evolution --------
    def evolve(self, fitness_scores, generation: int = 0, max_generations: int | None = None):
        # track best/avg
        best_fit = float(min(fitness_scores))
        avg_fit = float(sum(fitness_scores) / len(fitness_scores))
        self.best_history.append(best_fit)
        self.avg_history.append(avg_fit)

        best_ind = self.get_fittest_individual(fitness_scores)
        if best_fit < self.best_fitness:
            self.best_fitness = best_fit
            self.best_individual = best_ind.copy()

        new_population = [best_ind]  # elitism

        # fill next population
        while len(new_population) < self.population_size - 1:
            p1, p2 = self.select_parents(fitness_scores)
            child = self.crossover(p1, p2)
            child = self.mutate(child, generation=generation, max_generations=max_generations)
            new_population.append(child)

        # random immigrant to maintain diversity
        new_population.append(self.create_individual())

        self.population = new_population