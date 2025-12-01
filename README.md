# 🚗 Real-Time Route Optimization Using Greedy Search (Dijkstra)

This project demonstrates how **shortest-path algorithms work in real map systems**, using a simplified model of Mumbai. It uses **Dijkstra’s Algorithm (a greedy search method)** to calculate the fastest route between two locations and dynamically updates the route when traffic changes.

The frontend is built with **HTML + JavaScript + Leaflet.js**, and the backend uses **Flask (Python)**.

---

## 🌟 Features

### ✔️ Greedy Shortest-Path Algorithm  
Uses **Dijkstra’s Algorithm**, a greedy approach that always picks the locally optimal path to build the final shortest route.

### ✔️ Live Traffic Simulation  
You can simulate real-world traffic conditions:
- 🚨 **Heavy Traffic**
- 🟩 **Clear Traffic**
- 🌀 **Random Traffic**

Traffic changes update edge weights, affecting the shortest path—just like real navigation apps.

### ✔️ Interactive Map Visualization  
- Route drawn using **Leaflet.js**
- Start (green) & End (red) markers
- Waypoints along the route
- Automatically adjusts map zoom

---

## 🧠 Algorithm Used

This project uses **Dijkstra's Algorithm**, which is a greedy search method.  

**How it works:**
1. Begin from the source node  
2. Always pick the node with the smallest current distance (greedy choice)  
3. Update distances of its neighbors  
4. Push neighbors into a priority queue  
5. Repeat until destination is reached  
6. Backtrack to reconstruct the full path  

Traffic changes modify the edge weights, so the shortest path updates accordingly.

---

## 📂 Project Structure

```

app.py          # Flask backend containing Dijkstra’s implementation
index.html      # Frontend UI + Map + Traffic controls
README.md       # Documentation

````

---

## 🛠️ Setup Instructions

### 1️⃣ Install dependencies
```bash
pip install flask flask-cors
````

### 2️⃣ Start the backend server

```bash
python app.py
```

Backend runs at:

```
http://127.0.0.1:5000
```

### 3️⃣ Open the frontend

Open `index.html` directly in your browser.

---

## 🕹️ How to Use

1. Enter **Start Node** and **End Node**
2. Click **Find Optimal Route**
3. View:

   * Best route
   * Total travel time
   * Path drawn on the map
4. Simulate traffic:

   * Heavy congestion
   * Clear traffic
   * Random traffic

---

## 🗺️ Example Node Locations

Real Mumbai-inspired coordinates:

* **A – Colaba**
* **D – Lower Parel**
* **E – BKC**
* **M – Powai**
* **Z – Thane**

---

## 🎯 Purpose of This Project

This project is mainly educational and helps demonstrate:

* How greedy algorithms compute shortest paths
* How map routing works internally
* How traffic affects decision-making
* How backend + frontend interact in real time

Perfect for students learning **graph algorithms**, **AI search**, and **web integration**.



