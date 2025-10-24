# Student Name: Austin Hedge
# Titan Email: austincolleege2020@csu.fullerton.edu
# Project: CPSC 335 – Interactive Campus Navigation System
# Date: 10/24/2025
import tkinter as tk
from tkinter import ttk, messagebox
import random
import math
from collections import deque

class CampusNavigationSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Interactive Campus Navigation System using BFS & DFS")
        self.root.geometry("1200x800")
        
        self.nodes = {}
        self.edges = {}
        self.node_counter = 0
        
        self.selected_nodes = []
        self.mode = "add_node"
        self.start_node = None
        self.end_node = None
        self.accessible_only = False
        self.highlighted_edges = {}
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        mode_frame = ttk.LabelFrame(control_frame, text="Mode Selection")
        mode_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(mode_frame, text="Add Building", 
                  command=lambda: self.set_mode("add_node")).pack(fill=tk.X, pady=2)
        ttk.Button(mode_frame, text="Connect Buildings", 
                  command=lambda: self.set_mode("add_edge")).pack(fill=tk.X, pady=2)
        ttk.Button(mode_frame, text="Find Path", 
                  command=lambda: self.set_mode("select_path")).pack(fill=tk.X, pady=2)
        
        building_frame = ttk.LabelFrame(control_frame, text="Building Management")
        building_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(building_frame, text="Building Name:").pack(anchor=tk.W)
        self.building_name_var = tk.StringVar()
        ttk.Entry(building_frame, textvariable=self.building_name_var).pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(building_frame, text="Add Building", 
                  command=self.add_building).pack(fill=tk.X)
        
        path_frame = ttk.LabelFrame(control_frame, text="Path Finding")
        path_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(path_frame, text="Start Building:").pack(anchor=tk.W)
        self.start_var = tk.StringVar()
        start_combo = ttk.Combobox(path_frame, textvariable=self.start_var, state="readonly")
        start_combo.pack(fill=tk.X, pady=(0, 5))
        self.start_combo = start_combo
        
        ttk.Label(path_frame, text="End Building:").pack(anchor=tk.W)
        self.end_var = tk.StringVar()
        end_combo = ttk.Combobox(path_frame, textvariable=self.end_var, state="readonly")
        end_combo.pack(fill=tk.X, pady=(0, 5))
        self.end_combo = end_combo
        
        ttk.Button(path_frame, text="Find BFS Path", 
                  command=self.find_bfs_path).pack(fill=tk.X, pady=2)
        ttk.Button(path_frame, text="Find DFS Path", 
                  command=self.find_dfs_path).pack(fill=tk.X, pady=2)
        
        dynamic_frame = ttk.LabelFrame(control_frame, text="Dynamic Controls")
        dynamic_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(dynamic_frame, text="Randomize Weights", 
                  command=self.randomize_weights).pack(fill=tk.X, pady=2)
        ttk.Button(dynamic_frame, text="Toggle Edge Closures", 
                  command=self.toggle_edge_closures).pack(fill=tk.X, pady=2)
        ttk.Button(dynamic_frame, text="Clear Path Highlights", 
                  command=self.clear_path_highlights).pack(fill=tk.X, pady=2)
        
        access_frame = ttk.LabelFrame(control_frame, text="Accessibility")
        access_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.accessible_var = tk.BooleanVar()
        ttk.Checkbutton(access_frame, text="Accessible Only Mode", 
                       variable=self.accessible_var,
                       command=self.toggle_accessible_mode).pack(anchor=tk.W)
        
        ttk.Button(control_frame, text="Clear All", 
                  command=self.clear_all).pack(fill=tk.X, pady=10)
        
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, bg="white", width=800, height=600)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        results_frame = ttk.LabelFrame(main_frame, text="Results")
        results_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.results_text = tk.Text(results_frame, height=8, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_text.yview)
        self.results_text.configure(yscrollcommand=scrollbar.set)
        
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def set_mode(self, mode):
        self.mode = mode
        self.selected_nodes = []
        self.start_node = None
        self.end_node = None
        self.update_canvas()
        
    def add_building(self):
        name = self.building_name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a building name")
            return
            
        if name in self.nodes:
            messagebox.showerror("Error", "Building with this name already exists")
            return
            
        self.nodes[name] = (0, 0, self.node_counter)
        self.node_counter += 1
        
        self.update_comboboxes()
        
        self.building_name_var.set("")
        self.log_result(f"Building '{name}' added. Click on canvas to place it.")
        
    def on_canvas_click(self, event):
        if self.mode == "add_node":
            for name, (x, y, node_id) in self.nodes.items():
                if x == 0 and y == 0:
                    self.nodes[name] = (event.x, event.y, node_id)
                    self.update_canvas()
                    self.log_result(f"Building '{name}' placed at ({event.x}, {event.y})")
                    break
                    
        elif self.mode == "add_edge":
            closest_node = self.find_closest_node(event.x, event.y)
            if closest_node:
                self.selected_nodes.append(closest_node)
                if len(self.selected_nodes) == 2:
                    self.create_edge()
                    self.selected_nodes = []
                    
        elif self.mode == "select_path":
            closest_node = self.find_closest_node(event.x, event.y)
            if closest_node:
                if not self.start_node:
                    self.start_node = closest_node
                    self.start_var.set(closest_node)
                    self.log_result(f"Start building selected: {closest_node}")
                elif not self.end_node and closest_node != self.start_node:
                    self.end_node = closest_node
                    self.end_var.set(closest_node)
                    self.log_result(f"End building selected: {closest_node}")
                    
    def find_closest_node(self, x, y):
        min_distance = float('inf')
        closest_node = None
        
        for name, (nx, ny, node_id) in self.nodes.items():
            distance = math.sqrt((x - nx)**2 + (y - ny)**2)
            if distance < min_distance and distance < 30:
                min_distance = distance
                closest_node = name
                
        return closest_node
        
    def create_edge(self):
        if len(self.selected_nodes) != 2:
            return
            
        node1, node2 = self.selected_nodes
        edge_key = tuple(sorted([node1, node2]))
        
        if edge_key in self.edges:
            messagebox.showinfo("Info", "Edge already exists between these buildings")
            return
            
        self.create_edge_dialog(node1, node2)
        
    def create_edge_dialog(self, node1, node2):
        dialog = tk.Toplevel(self.root)
        dialog.title("Create Edge")
        dialog.geometry("300x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        ttk.Label(dialog, text=f"Connecting {node1} to {node2}").pack(pady=10)
        
        ttk.Label(dialog, text="Distance:").pack(anchor=tk.W, padx=10)
        distance_var = tk.StringVar(value="1")
        ttk.Entry(dialog, textvariable=distance_var).pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Label(dialog, text="Time:").pack(anchor=tk.W, padx=10)
        time_var = tk.StringVar(value="1")
        ttk.Entry(dialog, textvariable=time_var).pack(fill=tk.X, padx=10, pady=(0, 10))
        
        accessible_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(dialog, text="Accessible", variable=accessible_var).pack(anchor=tk.W, padx=10)
        
        def create_edge():
            try:
                distance = int(distance_var.get())
                time = int(time_var.get())
                accessible = accessible_var.get()
                
                if distance <= 0 or time <= 0:
                    messagebox.showerror("Error", "Distance and time must be positive")
                    return
                    
                edge_key = tuple(sorted([node1, node2]))
                self.edges[edge_key] = {
                    'distance': distance,
                    'time': time,
                    'accessible': accessible,
                    'closed': False
                }
                
                self.update_canvas()
                self.log_result(f"Edge created: {node1} <-> {node2} (Distance: {distance}, Time: {time}, Accessible: {accessible})")
                dialog.destroy()
                
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers for distance and time")
                
        ttk.Button(dialog, text="Create Edge", command=create_edge).pack(pady=10)
        ttk.Button(dialog, text="Cancel", command=dialog.destroy).pack()
        
    def update_comboboxes(self):
        buildings = list(self.nodes.keys())
        self.start_combo['values'] = buildings
        self.end_combo['values'] = buildings
        
    def find_bfs_path(self):
        start = self.start_var.get().strip()
        end = self.end_var.get().strip()
        
        if not start or not end:
            messagebox.showerror("Error", "Please select both start and end buildings")
            return
            
        if start == end:
            messagebox.showerror("Error", "Start and end buildings must be different")
            return
            
        if hasattr(self, 'highlighted_edges'):
            self.highlighted_edges.clear()
        self.update_canvas()
            
        path, traversal_order = self.bfs(start, end)
        self.display_path_result("BFS", path, traversal_order)
        
    def find_dfs_path(self):
        start = self.start_var.get().strip()
        end = self.end_var.get().strip()
        
        if not start or not end:
            messagebox.showerror("Error", "Please select both start and end buildings")
            return
            
        if start == end:
            messagebox.showerror("Error", "Start and end buildings must be different")
            return
            
        if hasattr(self, 'highlighted_edges'):
            self.highlighted_edges.clear()
        self.update_canvas()
            
        path, traversal_order = self.dfs(start, end)
        self.display_path_result("DFS", path, traversal_order)
        
    def bfs(self, start, goal):
        if start not in self.nodes or goal not in self.nodes:
            return [], []
            
        queue = deque([(start, [start])])
        visited = {start}
        traversal_order = []
        
        while queue:
            current, path = queue.popleft()
            
            traversal_order.append(current)
            
            if current == goal:
                return path, traversal_order
                
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
                    
        return [], traversal_order
        
    def dfs(self, start, goal):
        if start not in self.nodes or goal not in self.nodes:
            return [], []
            
        stack = [(start, [start])]
        visited = {start}
        traversal_order = []
        
        while stack:
            current, path = stack.pop()
            
            traversal_order.append(current)
            
            if current == goal:
                return path, traversal_order
                
            neighbors = self.get_neighbors(current)
            neighbors.reverse()
            
            for neighbor in neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append((neighbor, path + [neighbor]))
                    
        return [], traversal_order
        
    def get_neighbors(self, node):
        neighbors = []
        for (node1, node2), edge_data in self.edges.items():
            if node1 == node and not edge_data['closed']:
                if not self.accessible_only or edge_data['accessible']:
                    neighbors.append(node2)
            elif node2 == node and not edge_data['closed']:
                if not self.accessible_only or edge_data['accessible']:
                    neighbors.append(node1)
        neighbors.sort()
        return neighbors
        
    def display_path_result(self, algorithm, path, traversal_order):
        start = self.start_var.get().strip()
        end = self.end_var.get().strip()
        
        if not path:
            self.log_result(f"{algorithm} Result: No path found between {start} and {end}")
            self.update_canvas()
            return
            
        for i in range(len(path) - 1):
            node1, node2 = path[i], path[i + 1]
            edge_key = tuple(sorted([node1, node2]))
            if edge_key in self.edges:
                self.highlight_edge(edge_key, "green")
                
        self.update_canvas()
        
        self.log_result(f"{algorithm} Result:")
        self.log_result(f"  Path: {' -> '.join(path)}")
        self.log_result(f"  Traversal Order: {' -> '.join(traversal_order)}")
        self.log_result(f"  Path Length: {len(path) - 1} edges")
        
    def highlight_edge(self, edge_key, color):
        if not hasattr(self, 'highlighted_edges'):
            self.highlighted_edges = {}
        self.highlighted_edges[edge_key] = color
        
    def randomize_weights(self):
        for edge_key, edge_data in self.edges.items():
            edge_data['distance'] = random.randint(1, 10)
            edge_data['time'] = random.randint(1, 10)
            
        self.update_canvas()
        self.log_result("All edge weights randomized")
        
    def toggle_edge_closures(self):
        for edge_key, edge_data in self.edges.items():
            if random.random() < 0.3:
                edge_data['closed'] = not edge_data['closed']
                
        self.update_canvas()
        self.log_result("Edge closures toggled randomly")
        
    def toggle_accessible_mode(self):
        self.accessible_only = self.accessible_var.get()
        self.log_result(f"Accessible only mode: {'ON' if self.accessible_only else 'OFF'}")
        
    def clear_path_highlights(self):
        if hasattr(self, 'highlighted_edges'):
            self.highlighted_edges.clear()
        self.update_canvas()
        self.log_result("Path highlights cleared")
        
    def clear_all(self):
        self.nodes.clear()
        self.edges.clear()
        self.selected_nodes = []
        self.start_node = None
        self.end_node = None
        self.start_var.set("")
        self.end_var.set("")
        if hasattr(self, 'highlighted_edges'):
            self.highlighted_edges.clear()
        self.update_comboboxes()
        self.update_canvas()
        self.results_text.delete(1.0, tk.END)
        self.log_result("All data cleared")
        
    def update_canvas(self):
        self.canvas.delete("all")
        
        if not hasattr(self, 'highlighted_edges'):
            self.highlighted_edges = {}
        
        for (node1, node2), edge_data in self.edges.items():
            if node1 in self.nodes and node2 in self.nodes:
                x1, y1, _ = self.nodes[node1]
                x2, y2, _ = self.nodes[node2]
                
                edge_key = tuple(sorted([node1, node2]))
                if edge_key in self.highlighted_edges:
                    color = self.highlighted_edges[edge_key]
                elif edge_data['closed']:
                    color = "red"
                elif not edge_data['accessible']:
                    color = "orange"
                else:
                    color = "gray"
                    
                self.canvas.create_line(x1, y1, x2, y2, fill=color, width=3)
                
                mid_x, mid_y = (x1 + x2) // 2, (y1 + y2) // 2
                label = f"D:{edge_data['distance']} T:{edge_data['time']}"
                self.canvas.create_text(mid_x, mid_y, text=label, fill="black", font=("Arial", 8))
        
        for name, (x, y, node_id) in self.nodes.items():
            if x > 0 and y > 0:
                self.canvas.create_oval(x-15, y-15, x+15, y+15, fill="lightblue", outline="black", width=2)
                
                self.canvas.create_text(x, y, text=name, fill="black", font=("Arial", 10, "bold"))
                
                if name in self.selected_nodes:
                    self.canvas.create_oval(x-18, y-18, x+18, y+18, outline="blue", width=3)
                    
                if name == self.start_node:
                    self.canvas.create_oval(x-18, y-18, x+18, y+18, outline="green", width=3)
                    
                if name == self.end_node:
                    self.canvas.create_oval(x-18, y-18, x+18, y+18, outline="red", width=3)
                    
    def log_result(self, message):
        self.results_text.insert(tk.END, message + "\n")
        self.results_text.see(tk.END)

def main():
    root = tk.Tk()
    app = CampusNavigationSystem(root)
    root.mainloop()

if __name__ == "__main__":
    main()
