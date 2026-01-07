# Soil Moisture IoT Project

A small IoT system for **real-time soil moisture monitoring** using an **M5StickC Plus2** microcontroller and a **Grove Capacitive Soil Moisture Sensor**. Sensor data is transmitted via MQTT to a **Flask web application**, which stores readings in a SQLite database and provides interactive visualizations of daily and weekly soil moisture trends.

This project demonstrates embedded systems, IoT communication, and data visualization techniques for agricultural applications.

---

## Repository Structure
- `app/` – Flask web application for logging, storing, and visualizing soil moisture sensor data  
- `sensor/` – M5StickC Plus2 code for reading the Grove capacitive soil moisture sensor and sending data via MQTT

---

## Features
- Real-time soil moisture measurement with Grove capacitive sensor  
- MQTT-based communication between sensor and web app  
- SQLite database for historical data storage  
- Interactive plots using Plotly for daily and weekly trends  
- Web interface to select specific sensors and view graph data  

---

## Hardware Used
- **M5StickC Plus2** microcontroller  
- **Grove Capacitive Soil Moisture Sensor**  

---

## Software Stack
- **Arduino / C++** for sensor device  
- **Python / Flask** for web server and data logging  
- **SQLite** for database storage  
- **Plotly** for interactive graphs  
- **paho-mqtt** for MQTT communication

---

## Notes
MQTT broker credentials have been removed from the repository. Users must provide their own credentials to run the system.