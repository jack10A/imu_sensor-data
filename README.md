# IMU Sensor Data

[![Python Version](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![GitHub Repo Size](https://img.shields.io/github/repo-size/jack10A/imu_sensor-data)](https://github.com/jack10A/imu_sensor-data)

This repository contains code and datasets collected from an **IMU (Inertial Measurement Unit) sensor**. It is designed for recording, storing, and analyzing motion and orientation data.

## Features
- Collects data from an IMU sensor (accelerometer, gyroscope, magnetometer)
- Stores sensor readings in CSV format for easy analysis
- Can be extended for real-time visualization or machine learning applications

## Installation

1. Clone the repository:

```bash
git clone https://github.com/jack10A/imu_sensor-data.git
cd imu_sensor-data
pip install -r requirements.txt
Usage

Connect your IMU sensor to your computer.

Run the data collection script:

python main.py

Data will be saved in the data/ folder as CSV files.

Example Data Format
Timestamp	Acc_X	Acc_Y	Acc_Z	Gyro_X	Gyro_Y	Gyro_Z	Mag_X	Mag_Y	Mag_Z
2026-02-25 10:00	0.01	0.02	9.81	0.1	0.0	-0.1     30   45     60
Contributing

Contributions are welcome! You can:

Improve scripts or add new features

Add data visualization or analysis tools

Report issues or suggest improvements
