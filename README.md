# AlgoFest - GA Traffic Optimization

This project is a traffic simulation and optimization system using a Genetic Algorithm (GA) to optimize traffic light timings at a simple 2-road intersection. The simulation is built with Python and Pygame for visualization.

---

## Features

- Simulates a 2-road intersection with horizontal and vertical lanes.
- Cars spawn and move through the intersection obeying traffic lights.
- Traffic lights cycle through green, yellow, and red phases.
- Genetic Algorithm optimizes the traffic light phase durations to minimize car wait times and improve traffic flow.
- Real-time visualization of traffic, traffic lights, and GA progress.
- Displays current traffic light schedule and fitness improvement graphs.

---

## Technologies Used

- Python 3
- Pygame for 2D graphics and simulation visualization
- NumPy for numerical operations
- Custom Genetic Algorithm implementation for optimization

## Built With

- **Languages:** Python 3
- **Frameworks/Libraries:** Pygame, NumPy
- **Platforms:** Cross-platform (Windows, macOS, Linux)
- **Tools:** VSCode for development
- **Algorithms:** Genetic Algorithm for traffic light timing optimization

---

## How It Works

1. The simulation initializes with one car per approach and traffic lights at the intersection.
2. Cars move according to traffic light states and simple acceleration/deceleration rules.
3. The Genetic Algorithm maintains a population of traffic light timing schedules.
4. Each schedule is evaluated by running the simulation for a fixed duration and measuring car wait times.
5. The GA evolves the population by selecting, crossing over, and mutating schedules to improve traffic flow.
6. The simulation displays the current best and average fitness scores over generations.

---

## Getting Started

### Prerequisites

- Python 3.7 or higher
- Pygame library (`pip install pygame`)
- NumPy library (`pip install numpy`)

### Running the Simulation

1. Clone the repository or download the source code.
2. Install dependencies:
   ```
   pip install pygame numpy
   ```
3. Run the simulation:
   ```
   python main.py
   ```
4. A window will open showing the traffic intersection simulation and GA optimization in progress.

---

## Project Structure

- `main.py`: Main simulation and GA integration.
- `car.py`: Car class and movement logic.
- `traffic_light.py`: Traffic light states and rendering.
- `ga/ga_core.py`: Genetic Algorithm implementation.

---

## Notes

- The simulation runs at 60 FPS.
- Each GA individual is evaluated for approximately 20 seconds.
- The GA uses uniform crossover and mutation to evolve traffic light schedules.
- The project currently simulates only cars; pedestrian simulation was removed for simplicity.

---

## License

This project is open source and free to use for educational and hackathon purposes.

---

## Acknowledgments

- Pygame community for the excellent game development library.
- Genetic Algorithm concepts inspired by standard evolutionary computation techniques.

---
