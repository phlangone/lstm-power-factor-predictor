# LSTM Power Factor Prediction

Neural network-based model for power factor prediction using LSTM (Long Short-Term Memory) architecture.

## Overview

This project implements a deep learning solution to predict power factor values in electrical systems using data collected from Finder OPTA edge devices.

## System Architecture

The system consists of four main components:

1. **Data Collection**
    - Finder OPTA devices for data acquisition
    - MQTT Broker for message handling
    - MQTT Subscriber for data reception

2. **Data Processing**
    - Data validation and cleaning
    - Logging system for data persistence
    - Preprocessing pipeline for ML input

3. **ML Pipeline**
    - LSTM model implementation
    - Model evaluation system
    - Prediction generation

4. **Monitoring**
    - Graphics for visualization

## Features

- Real-time data collection from Finder OPTA devices
- MQTT-based communication system
- Data logging and CSV generation
- LSTM-based time series prediction
- Power factor analysis and forecasting
- Model training and evaluation

## Requirements

- Python 3.7+
- TensorFlow 2.x
- NumPy
- Pandas
- Matplotlib
- Paho-MQTT
- Finder OPTA device


## Installation

```bash
git clone https://github.com/yourusername/lstm_power_factor
cd lstm_power_factor
pip install -r requirements.txt
```

## License

MIT License

## Contact

For questions and support, please open an issue in the repository.