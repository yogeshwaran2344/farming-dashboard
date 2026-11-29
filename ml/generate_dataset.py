"""
FarmSense MLOps - Synthetic Agricultural Telemetry Dataset Generator
Generates >= 1,500 realistic agronomic data points with physical evapotranspiration dynamics.
Used for training and validating predictive irrigation models.
"""

import os
import numpy as np
import pandas as pd

def generate_agricultural_dataset(num_samples: int = 1500, random_seed: int = 42) -> pd.DataFrame:
    np.random.seed(random_seed)
    
    # 1. Environmental Features
    temperature = np.random.uniform(16.0, 42.0, num_samples) # Ambient Temp (°C)
    humidity = np.random.uniform(25.0, 95.0, num_samples)     # Relative Humidity (%)
    solar_radiation = np.random.uniform(50.0, 950.0, num_samples) # W/m^2
    soil_temp = temperature - np.random.uniform(1.0, 4.0, num_samples) # Soil temperature lag
    
    # 2. Agronomic & Soil Features
    soil_moisture = np.random.uniform(15.0, 85.0, num_samples) # Current moisture (%)
    hours_since_water = np.random.exponential(scale=18.0, size=num_samples).clip(0.5, 72.0)
    
    # Crop stages: 0=Seedling, 1=Vegetative, 2=Flowering, 3=Fruiting, 4=Maturity
    crop_stage_idx = np.random.choice([0, 1, 2, 3, 4], size=num_samples, p=[0.15, 0.30, 0.25, 0.20, 0.10])
    
    # Crop water demand coefficient (Kc factor) based on stage
    kc_map = {0: 0.45, 1: 0.85, 2: 1.15, 3: 1.05, 4: 0.65}
    crop_kc = np.array([kc_map[s] for s in crop_stage_idx])
    
    # Soil types: 0=Sandy Loam (drains fast), 1=Red Loamy (standard), 2=Black Clay (retains water)
    soil_type_idx = np.random.choice([0, 1, 2], size=num_samples, p=[0.3, 0.4, 0.3])
    soil_retention_factor = np.array([{0: 1.35, 1: 1.0, 2: 0.75}[s] for s in soil_type_idx])
    
    # 3. Physics-informed Evapotranspiration Depletion Model
    # Higher temp, higher radiation, lower humidity, higher Kc, and sandier soil accelerate moisture depletion
    vpd = (1.0 - (humidity / 100.0)) * (0.61078 * np.exp((17.27 * temperature) / (temperature + 237.3))) # Vapor Pressure Deficit
    evapo_rate = (0.04 * vpd + 0.001 * solar_radiation) * crop_kc * soil_retention_factor
    noise = np.random.normal(0, 0.12, num_samples)
    depletion_rate_per_hour = np.clip(evapo_rate + noise, 0.05, 3.5)
    
    # Target 1: Predicted Soil Moisture in Next 1 Hour (%)
    predicted_moisture_next_hr = np.clip(soil_moisture - depletion_rate_per_hour, 5.0, 100.0)
    
    # Target 2: Binary Irrigation Decision Flag (1 if drops below 38% moisture or deficit > 10%)
    irrigation_needed = (predicted_moisture_next_hr < 40.0).astype(int)
    
    df = pd.DataFrame({
        "soil_moisture": np.round(soil_moisture, 2),
        "temperature": np.round(temperature, 2),
        "humidity": np.round(humidity, 2),
        "solar_radiation": np.round(solar_radiation, 2),
        "soil_temperature": np.round(soil_temp, 2),
        "hours_since_last_irrigation": np.round(hours_since_water, 2),
        "crop_stage_idx": crop_stage_idx,
        "crop_water_demand_kc": np.round(crop_kc, 2),
        "soil_type_idx": soil_type_idx,
        "predicted_moisture_next_hour": np.round(predicted_moisture_next_hr, 2),
        "irrigation_needed": irrigation_needed,
    })
    
    return df

if __name__ == "__main__":
    os.makedirs("ml/data", exist_ok=True)
    df = generate_agricultural_dataset(num_samples=1600, random_seed=42)
    output_path = "ml/data/agri_sensor_dataset.csv"
    df.to_csv(output_path, index=False)
    print(f"Successfully generated {len(df)} samples saved to {output_path}")
    print(df.head())
