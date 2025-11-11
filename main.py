import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from shapely.geometry import Point, Polygon

# Synthetic data generation
# 1. Green spaces (parks)
park_data = {
    'park_id': [1, 2, 3, 4],
    'name': ['Central Park', 'Riverside Park', 'Greenacre Park', 'Sunset Park'],
    'geometry': [
        Polygon([(0, 0), (0, 1), (1, 1), (1, 0)]),
        Polygon([(2, 2), (2, 3), (3, 3), (3, 2)]),
        Polygon([(4, 0), (4, 0.5), (4.5, 0.5), (4.5, 0)]),
        Polygon([(1, 4), (1, 5), (2, 5), (2, 4)])
    ],
    'size_acres': [10, 15, 2, 8]
}
parks = gpd.GeoDataFrame(park_data, crs="EPSG:4326")

# 2. Population demographics (census tracts)
population_data = {
    'tract_id': [101, 102, 103, 104, 105, 106],
    'population': [1000, 1500, 800, 1200, 2000, 900],
    'median_income': [50000, 30000, 70000, 40000, 60000, 80000],
    'geometry': [
        Polygon([(0.5, 0.5), (0.5, 1.5), (1.5, 1.5), (1.5, 0.5)]),
        Polygon([(2.5, 2.5), (2.5, 3.5), (3.5, 3.5), (3.5, 2.5)]),
        Polygon([(4.25, 0.25), (4.25, 0.75), (4.75, 0.75), (4.75, 0.25)]),
        Polygon([(1.5, 4.5), (1.5, 5.5), (2.5, 5.5), (2.5, 4.5)]),
        Polygon([(0, 3), (0, 4), (1, 4), (1, 3)]),
        Polygon([(3, 0), (3, 1), (4, 1), (4, 0)])
    ]
}
population = gpd.GeoDataFrame(population_data, crs="EPSG:4326")

# 3. Calculate centroid of each census tract
population['centroid'] = population['geometry'].centroid

# 4. Calculate distance to nearest park
def nearest_park_distance(tract, parks):
    min_dist = float('inf')
    for park in parks.geometry:
        dist = tract.centroid.distance(park)
        min_dist = min(min_dist, dist)
    return min_dist

population['distance_to_park'] = population.apply(lambda row: nearest_park_distance(row, parks), axis=1)

# 5. Normalize distance and income for equity analysis
population['distance_norm'] = (population['distance_to_park'] - population['distance_to_park'].min()) / (population['distance_to_park'].max() - population['distance_to_park'].min())
population['income_norm'] = (population['median_income'] - population['median_income'].min()) / (population['median_income'].max() - population['median_income'].min())

# 6. Create an equity index (higher value indicates greater inequity)
population['equity_index'] = population['distance_norm'] - population['income_norm']

# 7. Visualization
fig, ax = plt.subplots(figsize=(10, 8))
parks.plot(ax=ax, color='green', alpha=0.5, label='Parks')
population.plot(column='equity_index', ax=ax, legend=True, cmap='viridis', vmin=-1, vmax=1, label='Equity Index') # Set vmin and vmax for consistent color scale
plt.title('Urban Green Space Accessibility and Equity')
plt.legend()
plt.show()

# Print some summary statistics
print(population[['tract_id', 'distance_to_park', 'equity_index', 'median_income']])
print(f"Average Equity Index: {population['equity_index'].mean()}")
print(f"Equity Index Standard Deviation: {population['equity_index'].std()}")