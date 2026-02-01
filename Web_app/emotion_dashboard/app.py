# app.py
from flask import Flask, render_template, jsonify, request
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)

# Get project root directory (two levels up from this file)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV_PATH = os.path.join(PROJECT_ROOT, "emotion_log.csv")

# Function to process the emotion log data
def process_emotion_data(days_filter=None):
    try:
        # Load the CSV file
        data = pd.read_csv(CSV_PATH)
        
        if data.empty:
            print("Warning: CSV file is empty")
            return pd.DataFrame()
        
        # Ensure the DateTime column is correctly parsed, skipping errors
        if 'DateTime' in data.columns:
            data['DateTime'] = pd.to_datetime(data['DateTime'], errors='coerce')
            
            # Drop rows with invalid DateTime values
            data = data.dropna(subset=['DateTime'])
            
            # Extract additional time-based features
            data['Hour'] = data['DateTime'].dt.hour
            data['Day'] = data['DateTime'].dt.day
            data['Week'] = data['DateTime'].dt.isocalendar().week
            data['Month'] = data['DateTime'].dt.month
            data['Weekday'] = data['DateTime'].dt.day_name()
        else:
            print("Warning: DateTime column not found in data")
        
        # Ensure Emotion column exists
        if 'Emotion' not in data.columns:
            print("Warning: Emotion column not found in data")
            return pd.DataFrame()
        
        # Apply date filtering if specified
        if days_filter is not None and 'DateTime' in data.columns:
            cutoff_date = datetime.now() - timedelta(days=days_filter)
            data = data[data['DateTime'] >= cutoff_date]
            
        return data
        
    except FileNotFoundError:
        print("Error: emotion_log.csv file not found")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error processing data: {e}")
        return pd.DataFrame()

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/emotion_distribution')
def emotion_distribution():
    try:
        # Get days filter from query parameter
        days_filter = request.args.get('days', type=int)
        
        # Process data on each API call
        data = process_emotion_data(days_filter)
        
        if data.empty or 'Emotion' not in data.columns:
            return jsonify([])
        
        emotion_counts = data['Emotion'].value_counts().reset_index()
        emotion_counts.columns = ['Emotion', 'Count']
        return jsonify(emotion_counts.to_dict(orient='records'))
    except Exception as e:
        print(f"Error in emotion_distribution endpoint: {e}")
        return jsonify([])

@app.route('/api/daily_patterns')
def daily_patterns():
    try:
        # Get days filter from query parameter
        days_filter = request.args.get('days', type=int)
        
        # Process data on each API call
        data = process_emotion_data(days_filter)
        
        if data.empty or 'Hour' not in data.columns or 'Emotion' not in data.columns:
            return jsonify([])
        
        hourly_emotions = data.groupby(['Hour', 'Emotion']).size().reset_index(name='Count')
        return jsonify(hourly_emotions.to_dict(orient='records'))
    except Exception as e:
        print(f"Error in daily_patterns endpoint: {e}")
        return jsonify([])

@app.route('/api/weekly_trends')
def weekly_trends():
    try:
        # Get days filter from query parameter
        days_filter = request.args.get('days', type=int)
        
        # Process data on each API call
        data = process_emotion_data(days_filter)
        
        if data.empty or 'Weekday' not in data.columns or 'Emotion' not in data.columns:
            return jsonify([])
        
        weekly_emotions = data.groupby(['Weekday', 'Emotion']).size().reset_index(name='Count')
        return jsonify(weekly_emotions.to_dict(orient='records'))
    except Exception as e:
        print(f"Error in weekly_trends endpoint: {e}")
        return jsonify([])

@app.route('/api/monthly_evolution')
def monthly_evolution():
    try:
        # Get days filter from query parameter
        days_filter = request.args.get('days', type=int)
        
        # Process data on each API call
        data = process_emotion_data(days_filter)
        
        if data.empty or 'Month' not in data.columns or 'Emotion' not in data.columns:
            return jsonify([])
        
        monthly_emotions = data.groupby(['Month', 'Emotion']).size().reset_index(name='Count')
        return jsonify(monthly_emotions.to_dict(orient='records'))
    except Exception as e:
        print(f"Error in monthly_evolution endpoint: {e}")
        return jsonify([])

@app.route('/api/stats_summary')
def stats_summary():
    try:
        # Get days filter from query parameter
        days_filter = request.args.get('days', type=int)
        
        data = process_emotion_data(days_filter)
        print(f"DEBUG: Data shape in stats_summary: {data.shape}")
        print(f"DEBUG: Data empty? {data.empty}")
        print(f"DEBUG: Data columns: {list(data.columns)}")
        
        if data.empty:
            print("DEBUG: Data is empty, returning zeros")
            return jsonify({
                'total_emotions': 0,
                'unique_emotions': 0,
                'date_range': '',
                'most_active_hour': '',
                'most_active_day': ''
            })
        
        print("DEBUG: Processing stats...")
        stats = {
            'total_emotions': len(data),
            'unique_emotions': data['Emotion'].nunique() if 'Emotion' in data.columns else 0,
            'date_range': f"{data['DateTime'].min().strftime('%Y-%m-%d')} to {data['DateTime'].max().strftime('%Y-%m-%d')}" if 'DateTime' in data.columns else '',
            'most_active_hour': data['Hour'].mode().iloc[0] if 'Hour' in data.columns and not data['Hour'].empty else 'N/A',
            'most_active_day': data['Weekday'].mode().iloc[0] if 'Weekday' in data.columns and not data['Weekday'].empty else 'N/A'
        }
        print(f"DEBUG: Stats calculated: {stats}")
        
        return jsonify(stats)
    except Exception as e:
        print(f"Error in stats_summary endpoint: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'total_emotions': 0,
            'unique_emotions': 0,
            'date_range': '',
            'most_active_hour': '',
            'most_active_day': ''
        })

if __name__ == '__main__':
    app.run(debug=True)
