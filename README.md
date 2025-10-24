# Interactive Campus Navigation System

A Python application that demonstrates BFS and DFS algorithms for campus navigation using tkinter GUI.

## Features

- **Interactive Campus Builder**: Add buildings and connect them with weighted edges
- **Pathfinding Algorithms**: Implement both Breadth-First Search (BFS) and Depth-First Search (DFS)
- **Accessibility Support**: Filter paths based on accessibility requirements
- **Dynamic Controls**: Randomize weights and toggle edge closures
- **Visual Path Highlighting**: See algorithm traversal in real-time

## How to Run

```bash
python apply.py
```

## Requirements

- Python 3.x
- tkinter (included with Python)

## Project Details

- **Course**: CPSC 335 - Algorithm Engineering
- **University**: California State University, Fullerton
- **Student**: Austin Hedge
- **Date**: October 2025

## Algorithm Implementation

The project demonstrates the differences between BFS and DFS in real-world navigation scenarios:
- **BFS**: Finds shortest path by exploring level by level
- **DFS**: Explores deeper paths first, potentially taking longer routes

## Usage

1. Add buildings by entering names and clicking on the canvas
2. Connect buildings by selecting two nodes
3. Set edge properties (distance, time, accessibility)
4. Find paths using BFS or DFS algorithms
5. Toggle accessibility mode to filter accessible routes only
