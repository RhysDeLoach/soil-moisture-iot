###############################################################################
# File Name: app.py
#
# Description: This Flask program collects soil moisture data via MQTT, stores 
# it in a SQLite database, and dynamically generates interactive Plotly graphs 
# to visualize hourly and weekly sensor voltage readings on a web interface. 
# It also supports selecting individual sensors to display their respective 
# data.
#
# Note: MQTT broker credentials and sensitive connection details have been 
# removed for security and privacy. Users will need to provide their own broker 
# information to run the system.
#
# Record of Revisions (Date | Author | Change):
# 07/29/2024 | Rhys DeLoach | Initial creation
###############################################################################

# Import libraries
from flask import Flask, render_template, request, redirect
import sqlite3
import pandas as pd
import paho.mqtt.client as mqtt
from datetime import datetime, timedelta
import numpy as np 
import plotly.graph_objs as go
import os

app = Flask(__name__)

# MQTT Configuration
MQTT_BROKER = "REMOVED"
MQTT_PORT = 1883
MQTT_TOPIC = "REMOVED"

# Create an MQTT client instance
mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

# Define callback functions for MQTT
def on_connect(client, userdata, flags, rc, properties):
    print(f"Connected with result code {rc}")
    client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):
    current_time = datetime.now()
    split_message = msg.payload.decode().split(',')
    voltage = split_message[0]
    id = split_message[1]
    print(f"Received message '{split_message}' on topic '{msg.topic}'")
    with sqlite3.connect('data/Soil_Moisture.db') as con:
        with open('data/Soil_Moisture.sql') as file:
            con.executescript(file.read())
        con.execute('INSERT INTO soil_moisture VALUES (?,?,?)', (voltage,current_time,id))
        con.commit()

# Assign callback functions
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

# Connect to the MQTT broker
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()

def init_db():
    with sqlite3.connect('data/Soil_Moisture.db') as con:
        with open('data/Soil_Moisture.sql') as file:
            con.executescript(file.read())

#Home Page Route
@app.route('/', methods = ['POST', 'GET'])
def home():
    init_db()  # Initialize Database
    with sqlite3.connect('data/Soil_Moisture.db') as con:
            now = datetime.now()
            week_ago = now - timedelta(days=7)
            table_df = pd.read_sql("SELECT * FROM soil_moisture WHERE time > ?", con, params=(week_ago,))
    all_ids = table_df['id'].unique().tolist()
    if request.method == 'POST':
        sensor_selection = request.form.get('sensor_selection')

        days = [] # Initialize Variables
        formatted_days = []

        table_df = table_df[table_df['id'].isin([sensor_selection])]
        
        table_df['voltage'] = table_df['voltage'].astype(float) # Floats the voltage output from database
    
        today = table_df['time'].iloc[-1] # Pulls the most recent timestamp from the database
        today = pd.to_datetime(today) # Converts the timestamp back to datetime format
        next_day = today + timedelta(days=1) # Creates a timestamp for the next day
        previous_days = [today - timedelta(days=i) for i in range(1, 7)] # Creates the timestamps for the previous six days
        week_days = [next_day, today] + previous_days # Puts all days in a list

        for day in week_days: # Iterates through days and removes the hourly timestamp
            formatted_day = datetime(day.year, day.month, day.day)
            formatted_days.append(formatted_day)

        formatted_days.reverse() # Flips days to be in chronological order

        # Format Week Graph
        fig = go.Figure() # Create the figure
        fig.add_trace(go.Scatter(x=table_df.time, y=table_df.voltage, mode='lines+markers', name='Data 1')) # Add a trace (line) to the figure
        fig.update_layout(title={'text': 'This Week\'s Moisture Sensor Output', 'x': 0.5, 'xanchor': 'center',}, # Customize layout
                    xaxis_title='Days',
                    yaxis_title='Voltage',
                    margin = dict(t=40,b=40,l=40,r=40),
                    yaxis = dict(range=[2,4], dtick = 0.2),
                    xaxis = dict(range = [formatted_days[0],formatted_days[7]],tickvals = formatted_days))
    
        week_graph_html = fig.to_html(full_html=False) # Creates the HTML div string for week graph

        formatted_next_day = datetime(next_day.year, next_day.month, next_day.day) # Sets next day to midnight
        previous_hours = [formatted_next_day - timedelta(hours=i) for i in range(1, 25)] # Gets the previous 24 hours from midnight
        formatted_hours = [formatted_next_day] + previous_hours # Combines hours into list
    
        formatted_hours.reverse() # Flips hours to be in chronological order

        # Format Day Graph
        fig = go.Figure() # Create the figure
        fig.add_trace(go.Scatter(x=table_df.time, y=table_df.voltage, mode='lines+markers', name='Data 1')) # Add a trace (line) to the figure
        fig.update_layout(title={'text': 'Today\'s Moisture Sensor Output', 'x': 0.5, 'xanchor': 'center',}, # Customize layout
                    xaxis_title='Time',
                    yaxis_title='Voltage',
                    margin = dict(t=40,b=40,l=40,r=40),
                    yaxis = dict(range=[2,4], dtick = 0.2),
                    xaxis = dict(range = [formatted_hours[0],formatted_hours[24]],tickvals = formatted_hours,ticktext = ['12:00am','1:00am','2:00am','3:00am','4:00am','5:00am','6:00am','7:00am','8:00am','9:00am','10:00am','11:00am','12:00pm','1:00pm','2:00pm','3:00pm','4:00pm','5:00pm','6:00pm','7:00pm','8:00pm','9:00pm','10:00pm','11:00pm','12:00am']))

        today_graph_html = fig.to_html(full_html=False) # Creates the HTML div string for today's graph
        return render_template('graph.html',today_graph_html = today_graph_html, week_graph_html = week_graph_html)
    return render_template('home.html', all_ids = all_ids)

if __name__ == '__main__':
    app.run(debug=True, use_reloader = False)