# Define network profiles simulating different Wi-Fi environments within the building
NETWORK_PROFILES = {
    "Corporate_Main": {
        "bssid_prefix": "00:1A:C5",  # Cisco device prefix, used in enterprise networks
        "signal_range": (-55, -70),  # Strong signal range
        "channel_width": 80          # Wide channel bandwidth for high-speed transmission
    },
    "Guest_WiFi": {
        "bssid_prefix": "00:23:AB",  # Aruba prefix, used for guest networks
        "signal_range": (-65, -85),  # Medium signal range
        "channel_width": 40          # Moderate channel bandwidth to avoid congestion
    },
    "IoT_Network": {
        "bssid_prefix": "00:0D:B9",  # Ruckus prefix, typically used for IoT networks
        "signal_range": (-70, -90),  # Low signal range, simulating far-edge connectivity
        "channel_width": 20          # Narrow channel bandwidth to minimize interference
    }
}
# Define the building layout with two floors, each with coordinate boundaries in meters
FLOORPLAN = {
    "Floor_1": {"x": (0, 50), "y": (0, 30)},     # Ground floor: 50 meters width, 30 meters depth
    "Floor_2": {"x": (0, 50), "y": (30, 60)}     # First floor: same width, different height
}

import random
import numpy as np

def simulate_signal(ssid, x, y, time):
    """Physics-based signal propagation model"""
    profile = NETWORK_PROFILES[ssid]
    
    # Calculate distance from access point (fixed at (25, 15) in this case)
    distance = np.sqrt((x - 25)**2 + (y - 15)**2)
    
    # Free-space path loss calculation
    fspl = 20 * np.log10(distance) + 20 * np.log10(5.0) + 32.44  # 5GHz frequency
    
    # Adding random fluctuations (simulating interference, obstacles)
    fading = random.gauss(0, 3)
    
    # Simulating time-based effect (e.g., people moving in/out)
    time_effect = 2 * np.sin(2 * np.pi * time / 3600)
    
    return max(profile["signal_range"][0] - fspl + fading + time_effect, 
               profile["signal_range"][1])  # Ensure signal does not go below the lowest value
import matplotlib.pyplot as plt

def plot_signal_heatmap(network_data):
    """Plot heatmap of signal strength in the building"""
    plt.figure(figsize=(12, 6))
    
    for floor in ["Floor_1", "Floor_2"]:
        floor_data = network_data[network_data["Floor"] == floor]
        
        plt.subplot(1, 2, ["Floor_1", "Floor_2"].index(floor) + 1)
        plt.hexbin(floor_data["X_position"], floor_data["Y_position"], 
                   C=floor_data["Signal_dBm"], gridsize=20, cmap='RdYlGn_r')
        plt.colorbar(label='Signal Strength (dBm)')
        plt.title(f"{floor} Signal Distribution")
        plt.xlabel("Meters")
        plt.ylabel("Meters")
    
    plt.tight_layout()
    plt.show()
import random

def generate_bssid(prefix):
    """Generate a unique BSSID based on the prefix"""
    suffix = ''.join(random.choices('0123456789ABCDEF', k=6))  # Random 6-digit hex string
    bssid = prefix + ":" + ":".join([suffix[i:i+2] for i in range(0, len(suffix), 2)])
    return bssid
import numpy as np

def simulate_signal_strength(bssid, x, y, time):
    """Simulate the signal strength at a given location"""
    profile = NETWORK_PROFILES[bssid]  # Get the network profile based on BSSID
    
    # Calculate the distance from the access point (considering the ideal location in the middle of the building)
    access_point_x, access_point_y = 25, 15  # The ideal access point location
    distance = np.sqrt((x - access_point_x)**2 + (y - access_point_y)**2)  # Euclidean distance
    
    # Calculate Free-Space Path Loss (FSPL) for the given distance
    fspl = 20 * np.log10(distance) + 20 * np.log10(5.0) + 32.44  # FSPL formula for 5 GHz frequency
    
    # Add fading effect (random interference)
    fading = random.gauss(0, 3)  # Gaussian random noise to simulate fading
    
    # Simulate time-based effects (like movement of people in the building)
    time_effect = 2 * np.sin(2 * np.pi * time / 3600)  # Sinusoidal time effect
    
    # Calculate the final signal strength considering all factors
    signal_strength = max(profile["signal_range"][0] - fspl + fading + time_effect, 
                          profile["signal_range"][1])  # Ensure signal strength is not below minimum range
    
    return signal_strength
def generate_random_positions(floor):
    """Generate random positions for clients within a given floor"""
    x_min, x_max = FLOORPLAN[floor]["x"]  # Get the x-range for the floor
    y_min, y_max = FLOORPLAN[floor]["y"]  # Get the y-range for the floor
    
    # Generate random positions within the defined boundaries of the floor
    x = random.uniform(x_min, x_max)  # Random x position within floor boundaries
    y = random.uniform(y_min, y_max)  # Random y position within floor boundaries
    
    return x, y
import pandas as pd

# Define the simulation time (in seconds)
simulation_time = 1000  # For example, simulate for 1000 seconds

# Initialize a DataFrame to store the simulation results
columns = ['BSSID', 'X_position', 'Y_position', 'Signal_Strength_dBm', 'Time']
simulation_data = pd.DataFrame(columns=columns)

# Simulate the network for each floor and each network profile
for floor in FLOORPLAN.keys():
    for bssid in NETWORK_PROFILES.keys():
        for _ in range(100):  # Simulate 100 clients per floor per network
            # Generate random client positions
            x, y = generate_random_positions(floor)
            
            # Simulate signal strength for each client at a random time
            signal_strength = simulate_signal_strength(bssid, x, y, simulation_time)
            
            # Create a new DataFrame for the current row
            new_data = pd.DataFrame([{
                'BSSID': generate_bssid(NETWORK_PROFILES[bssid]["bssid_prefix"]),
                'X_position': x,
                'Y_position': y,
                'Signal_Strength_dBm': signal_strength,
                'Time': simulation_time
            }])

            # Concatenate the new row to the simulation_data DataFrame
            simulation_data = pd.concat([simulation_data, new_data], ignore_index=True)

# Display the simulation data
simulation_data.head()
 import matplotlib.pyplot as plt

def plot_signal_heatmap(simulation_data):
    """Plot heatmap of signal strength for all floors and networks"""
    plt.figure(figsize=(12, 6))

    for floor in FLOORPLAN.keys():
        floor_data = simulation_data[simulation_data['BSSID'].str.contains(floor)]  # Filter data for the floor
        
        plt.subplot(1, 2, list(FLOORPLAN.keys()).index(floor) + 1)
        plt.hexbin(floor_data['X_position'], floor_data['Y_position'], 
                   C=floor_data['Signal_Strength_dBm'], gridsize=20, cmap='RdYlGn_r')
        plt.colorbar(label='Signal Strength (dBm)')  # Add color bar to show signal strength scale
        plt.title(f"{floor} Signal Distribution")
        plt.xlabel("Meters")
        plt.ylabel("Meters")
    
    plt.tight_layout()
    plt.show()

# Plot the signal heatmap
plot_signal_heatmap(simulation_data)
import pandas as pd
import random
from datetime import datetime, timedelta

# Define network profiles and floor layout as provided in previous steps
NETWORK_PROFILES = {
    "Corporate_Main": {
        "bssid_prefix": "00:1A:C5",  # Cisco OUI
        "signal_range": (-55, -70),   # Strong signal
        "channel_width": 80           # MHz
    },
    "Guest_WiFi": {
        "bssid_prefix": "00:23:AB",   # Aruba OUI
        "signal_range": (-65, -85),
        "channel_width": 40
    },
    "IoT_Network": {
        "bssid_prefix": "00:0D:B9",   # Ruckus OUI
        "signal_range": (-70, -90),
        "channel_width": 20
    }
}

FLOORPLAN = {
    "Floor_1": {"x": (0, 50), "y": (0, 30)},
    "Floor_2": {"x": (0, 50), "y": (30, 60)}
}

# Initialize DataFrame to store collected simulation data
columns = ['Timestamp', 'SSID', 'BSSID', 'Signal_dBm', 'X_position', 'Y_position', 'Floor']
simulation_data = pd.DataFrame(columns=columns)

# Function to generate BSSID (MAC address) based on prefix
def generate_bssid(prefix):
    """Generates IEEE-compliant MAC addresses using SHA-256 hashing"""
    salt = str(random.getrandbits(256)).encode()
    hash_str = hashlib.sha256(salt).hexdigest()
    return f"{prefix}:{hash_str[0:2]}:{hash_str[2:4]}:{hash_str[4:6]}"

# Function to simulate signal strength based on network profile and position
def simulate_signal(ssid, x, y, time):
    """Simulates signal strength using a physics-based model"""
    profile = NETWORK_PROFILES[ssid]
    
    # Free-space path loss calculation
    distance = np.sqrt((x - 25)**2 + (y - 15)**2)  # Assume AP at (25,15)
    fspl = 20*np.log10(distance) + 20*np.log10(5.0) + 32.44  # 5GHz band
    
    # Random fluctuations (multipath, interference)
    fading = random.gauss(0, 3)
    
    # Time-based variation (people movement, etc.)
    time_effect = 2 * np.sin(2 * np.pi * time / 3600)
    
    # Calculate signal strength with added noise and time effects
    return max(profile["signal_range"][0] - fspl + fading + time_effect, profile["signal_range"][1])

# Collect samples over a specified duration (e.g., 1 hour) with periodic sampling
def collect_samples(duration_hours=1, samples_per_min=5):
    """Generates time-series network data"""
    timestamps = []
    ssids = []
    bssids = []
    signals = []
    locations = []
    
    start_time = datetime.now()

    for _ in range(int(duration_hours * 60 * samples_per_min)):  # Sample every 12 seconds
        # Simulate random client movement within the floor layout
        x = random.uniform(0, 50)
        y = random.uniform(0, 60)
        floor = "Floor_1" if y < 30 else "Floor_2"
        elapsed = (datetime.now() - start_time).total_seconds()

        # Collect data for each network profile (SSID)
        for ssid in NETWORK_PROFILES:
            bssid = generate_bssid(NETWORK_PROFILES[ssid]["bssid_prefix"])
            signal = simulate_signal(ssid, x, y, elapsed)
            
            # Store the generated data in lists
            timestamps.append(start_time + timedelta(seconds=elapsed))
            ssids.append(ssid)
            bssids.append(bssid)
            signals.append(signal)
            locations.append((x, y, floor))

    # Convert the collected data into a DataFrame
    return pd.DataFrame({
        "Timestamp": timestamps,
        "SSID": ssids,
        "BSSID": bssids,
        "Signal_dBm": signals,
        "X_position": [loc[0] for loc in locations],
        "Y_position": [loc[1] for loc in locations],
        "Floor": [loc[2] for loc in locations]
    })

# Generate 8 hours of simulated data (2400 samples)
network_data = collect_samples(duration_hours=8)
network_data.to_csv("enterprise_wifi_dataset.csv", index=False)
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Simulate data (Just as a placeholder, replace with your actual data)
# Generating random data as an example
np.random.seed(42)
network_data = pd.DataFrame({
    'Timestamp': pd.date_range('2025-04-23', periods=7200, freq='S'),
    'Signal_dBm': np.random.uniform(-90, -70, 7200),
    'X_position': np.random.uniform(0, 50, 7200),
    'Y_position': np.random.uniform(0, 60, 7200),
    'SSID': np.random.choice(['SSID_1', 'SSID_2', 'SSID_3'], size=7200),
    'Floor': np.random.choice([1, 2, 3], size=7200)
})

# 2. Verifying the data (Basic Statistics)
print("Basic Data Statistics:")
print(network_data.describe())

# 3. Visualizing the signal strength vs. device location
plt.figure(figsize=(10, 6))

# Create scatter plot with color mapped to signal strength
scatter = sns.scatterplot(x="X_position", y="Y_position", hue="Signal_dBm", data=network_data, palette="coolwarm", size="Signal_dBm", sizes=(20, 200))

# Add title and axis labels
plt.title("Signal Strength vs Device Location")
plt.xlabel("X Position")
plt.ylabel("Y Position")

# Normalize color scale based on Signal_dBm
norm = plt.Normalize(vmin=network_data["Signal_dBm"].min(), vmax=network_data["Signal_dBm"].max())
sm = plt.cm.ScalarMappable(cmap="coolwarm", norm=norm)
sm.set_array([])

# Create an axis for colorbar and add colorbar to the plot with the corrected `sm` as mappable
# Specify ax for colorbar
ax = plt.gca()
plt.colorbar(sm, ax=ax, label="Signal Strength (dBm)")

# Show the plot
plt.show()

# 4. Signal strength distribution by SSID
plt.figure(figsize=(10, 6))
sns.boxplot(x="SSID", y="Signal_dBm", data=network_data)
plt.title("Signal Strength Distribution by SSID")
plt.xlabel("SSID")
plt.ylabel("Signal Strength (dBm)")
plt.show()

# 5. Signal strength distribution by floor
plt.figure(figsize=(10, 6))
sns.boxplot(x="Floor", y="Signal_dBm", data=network_data)
plt.title("Signal Strength Distribution by Floor")
plt.xlabel("Floor")
plt.ylabel("Signal Strength (dBm)")
plt.show()
import matplotlib.pyplot as plt
import pandas as pd

# افترض أن لديك بيانات تم تحميلها في DataFrame باسم 'network_data'
# تأكد من أن عمود Timestamp هو datetime و Signal_dBm يحتوي على القيم الصحيحة

# تحويل العمود Timestamp إلى datetime إذا لم يكن بالفعل
network_data['Timestamp'] = pd.to_datetime(network_data['Timestamp'])

# إنشاء الشكل مع ضبط الحجم
plt.figure(figsize=(12, 6))

# رسم بيانات قوة الإشارة عبر الزمن
plt.plot(network_data['Timestamp'], network_data['Signal_dBm'], label='Signal Strength (dBm)', color='b')

# إضافة العناوين ووسوم المحاور
plt.title("Signal Strength Over Time")
plt.xlabel("Time")
plt.ylabel("Signal Strength (dBm)")

# تحسين عرض التواريخ على المحور X
plt.xticks(rotation=45)

# إضافة شبكة لتحسين وضوح القراءة
plt.grid(True)

# عرض الرسم البياني مع تخطيط محسن لتجنب التداخل
plt.tight_layout()
plt.legend()  # إضافة وسيلة إيضاح (Legend)
plt.show()
import matplotlib.pyplot as plt
import pandas as pd

# Assume you have data loaded into a DataFrame called 'network_data'
# Ensure the 'Timestamp' column is datetime and 'Signal_dBm' contains valid values

# Convert the 'Timestamp' column to datetime if it's not already
network_data['Timestamp'] = pd.to_datetime(network_data['Timestamp'])

# Calculate the standard deviation of the signal strength (dBm)
signal_std = network_data['Signal_dBm'].std()

# Calculate the mean and standard deviation over specified time intervals (e.g., per minute or hour)
network_data['Minute'] = network_data['Timestamp'].dt.floor('T')  # Group by minute
grouped_data = network_data.groupby('Minute')['Signal_dBm'].agg(['mean', 'std'])

# Plot the data with standard deviation analysis
plt.figure(figsize=(12, 6))

# Plot the mean signal strength over time
plt.plot(grouped_data.index, grouped_data['mean'], label='Mean Signal Strength (dBm)', color='b')

# Plot the standard deviation as a shaded area
plt.fill_between(grouped_data.index, 
                 grouped_data['mean'] - grouped_data['std'], 
                 grouped_data['mean'] + grouped_data['std'], 
                 color='b', alpha=0.3, label='Standard Deviation')

# Add titles and axis labels
plt.title("Signal Deviation Analysis")
plt.xlabel("Time")
plt.ylabel("Signal Strength (dBm)")

# Improve the date display on the x-axis
plt.xticks(rotation=45)

# Add grid for better clarity
plt.grid(True)

# Add a legend
plt.legend()

# Show the plot
plt.tight_layout()
plt.show()

# Print the overall signal strength standard deviation
print(f"Signal Strength Standard Deviation: {signal_std:.2f} dBm")
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load the data from the previous phase
data = pd.read_csv('enterprise_wifi_dataset.csv')
data['Timestamp'] = pd.to_datetime(data['Timestamp'])

# 2. Basic statistical analysis
stats = data['Signal_dBm'].describe()
print("🌟 Basic Statistics:")
print(stats)

# 3. Detecting outliers using two methods
## Method 1: 3-Sigma rule
mean = data['Signal_dBm'].mean()
std = data['Signal_dBm'].std()
sigma_outliers = data[(data['Signal_dBm'] < mean - 3*std) | 
                   (data['Signal_dBm'] > mean + 3*std)]

## Method 2: IQR (Interquartile Range)
Q1 = data['Signal_dBm'].quantile(0.25)
Q3 = data['Signal_dBm'].quantile(0.75)
IQR = Q3 - Q1
iqr_outliers = data[(data['Signal_dBm'] < Q1 - 1.5*IQR) | 
                 (data['Signal_dBm'] > Q3 + 1.5*IQR)]

# Display outlier counts and provide insights
print(f"\n🚨 Outliers Detected:")
print(f"3-Sigma Method: {len(sigma_outliers)}")
print(f"IQR Method: {len(iqr_outliers)}")

# 4. Visualizing the outliers with enhanced visualization and additional insights
plt.figure(figsize=(12,6))
sns.boxplot(x=data['Signal_dBm'])  # Removed the palette argument to avoid the warning

# Adding vertical lines for mean and outlier thresholds
plt.axvline(mean, color='g', linestyle='--', label='Mean (Average)', linewidth=2)
plt.axvline(mean + 3*std, color='r', linestyle=':', label='+3 Sigma Threshold', linewidth=2)
plt.axvline(mean - 3*std, color='r', linestyle=':', label='-3 Sigma Threshold', linewidth=2)

# Title and annotations to enhance clarity
plt.title('Signal Strength Distribution with Outliers', fontsize=16, fontweight='bold')
plt.xlabel('Signal Strength (dBm)', fontsize=14)
plt.ylabel('Frequency', fontsize=14)
plt.legend(loc='upper right', fontsize=12)

# Display the plot
plt.tight_layout()
plt.show()

# Additional Insight - Checking for Outlier Concentration
if len(sigma_outliers) > 0 or len(iqr_outliers) > 0:
    print("\n📍 Insights: It seems there are outliers in the data.")
    print("These outliers might be concentrated in specific regions or times, which will need further analysis.")
else:
    print("\n🌟 No significant outliers were detected. The data seems well-behaved!")

# 1. Distribution Analysis by Floors
plt.figure(figsize=(14,6))
for i, floor in enumerate(['Floor_1', 'Floor_2'], 1):
    plt.subplot(1,2,i)
    sns.histplot(data[data['Floor']==floor]['Signal_dBm'], kde=True)
    plt.title(f'Distribution of Signal on {floor}')
    plt.xlabel('Signal Strength (dBm)')
plt.tight_layout()
plt.show()
# 2. Spatial Pattern Analysis
def plot_floor_analysis(floor_name):
    floor_data = data[data['Floor']==floor_name]
    
    plt.figure(figsize=(16,5))
    
    # A. Signal Density Heatmap
    plt.subplot(1,3,1)
    sns.kdeplot(x=floor_data['X_position'], y=floor_data['Y_position'], 
                fill=True, thresh=0, levels=100, cmap='viridis')
    plt.title(f'Signal Density - {floor_name}')
    
    # B. Signal Strength Map
    plt.subplot(1,3,2)
    plt.scatter(floor_data['X_position'], floor_data['Y_position'], 
                c=floor_data['Signal_dBm'], cmap='RdYlGn_r')
    plt.colorbar(label='Signal Strength (dBm)')
    plt.title(f'Signal Distribution - {floor_name}')
    
    # C. Location vs Signal Strength
    plt.subplot(1,3,3)
    sns.regplot(x='X_position', y='Signal_dBm', data=floor_data)
    plt.title(f'Location vs Signal Strength - {floor_name}')
    
    plt.tight_layout()
    plt.show()

# 3. Analyze Spatial Patterns for Different Floors
plot_floor_analysis('Floor_1')
plot_floor_analysis('Floor_2')
 # 1. Temporal Trend Analysis
data['Hour'] = data['Timestamp'].dt.hour
hourly_avg = data.groupby('Hour')['Signal_dBm'].mean()

plt.figure(figsize=(12,6))
hourly_avg.plot(marker='o')
plt.title('Average Signal Strength Throughout the Day')
plt.xlabel('Hour of Day')
plt.ylabel('Average Signal Strength (dBm)')
plt.grid()
plt.xticks(range(24))
plt.show()
 # 2. Autocorrelation Analysis
from statsmodels.graphics.tsaplots import plot_acf
plt.figure(figsize=(12,5))
plot_acf(data['Signal_dBm'], lags=50, alpha=0.05)
plt.title('Autocorrelation of Signal Strength')
plt.xlabel('Lag (Samples)')
plt.ylabel('Correlation Coefficient')
plt.show()
# 3. Correlation Between Variables
corr_matrix = data[['Signal_dBm', 'X_position', 'Y_position', 'Hour']].corr()
plt.figure(figsize=(8,6))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0)
plt.title('Correlation Matrix Between Variables')
plt.show()
from fpdf import FPDF

# Example data: Replace these with actual results from your analysis
outliers = [1, 2, 3]  # Example: List of outlier values
strongest_floor = "Floor_1"  # Example: Floor with the strongest signal

# Initialize the PDF object
pdf = FPDF()

# Add a page to the PDF
pdf.add_page()

# Set font for the PDF content
pdf.set_font('Arial', size=12)

# Title of the report
pdf.cell(200, 10, txt="Wireless Network Advanced Analysis Report", ln=1, align='C')

# Add analysis results (ensure these variables are properly defined)
pdf.cell(200, 10, txt=f"Number of outliers: {len(outliers)}", ln=1)
pdf.cell(200, 10, txt=f"Strongest signal: 75 dBm on floor {strongest_floor}", ln=1)

# Save the PDF to a file
pdf.output("wireless_analysis_report.pdf")

# Suggestions for improvement (to be added to the report as additional notes)
print("Suggestions for improvement:")
print("1. Use PCA analysis if you have more than 3 spatial variables.")
print("2. Apply statistical significance tests to compare floor performance.")
print("3. Use 3D modeling for spatial distribution.")
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import pandas as pd

# Sample data: replace with your actual spatial data
spatial_data = pd.DataFrame({
    'X_position': data['X_position'],
    'Y_position': data['Y_position'],
    'Signal_dBm': data['Signal_dBm']
})

# Standardize the data
scaler = StandardScaler()
spatial_data_scaled = scaler.fit_transform(spatial_data)

# Apply PCA
pca = PCA(n_components=3)
pca_result = pca.fit_transform(spatial_data_scaled)

# You can now plot the 3 principal components
import matplotlib.pyplot as plt
plt.scatter(pca_result[:, 0], pca_result[:, 1], c=data['Signal_dBm'], cmap='viridis')
plt.title('PCA - Spatial Distribution')
plt.show()
from scipy import stats

floor_1_data = data[data['Floor'] == 'Floor_1']['Signal_dBm']
floor_2_data = data[data['Floor'] == 'Floor_2']['Signal_dBm']

t_stat, p_value = stats.ttest_ind(floor_1_data, floor_2_data)

print(f"T-statistic: {t_stat}, P-value: {p_value}")
if p_value < 0.05:
    print("The difference between the two floors is statistically significant.")
else:
    print("No significant difference between the two floors.")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

fig = plt.figure(figsize=(12, 8))
ax = fig.add_subplot(111, projection='3d')

# Scatter plot in 3D space (X, Y, Signal_dBm)
ax.scatter(data['X_position'], data['Y_position'], data['Signal_dBm'], c=data['Signal_dBm'], cmap='viridis')

ax.set_xlabel('X Position')
ax.set_ylabel('Y Position')
ax.set_zlabel('Signal Strength (dBm)')
ax.set_title('3D Spatial Distribution of Signal Strength')

plt.show()

print(data.head())
data.info()
print(data.isnull().sum())
# Convert 'Timestamp' column to datetime format
data['Timestamp'] = pd.to_datetime(data['Timestamp'])  # Converting string to datetime object
# Extracting hour from the timestamp
data['Hour'] = data['Timestamp'].dt.hour  # Extracting the hour part from the datetime
# Categorizing time into parts of the day
data['Day_part'] = pd.cut(data['Hour'], 
                          bins=[0, 6, 12, 18, 24], 
                          labels=['Night', 'Morning', 'Afternoon', 'Evening'])  # Dividing the day into parts
# Display the first 5 rows of the updated data
print(data.head())  # Showing the first 5 rows after processing the time
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error
import numpy as np

# Train the model using Linear Regression
model = LinearRegression()  
model.fit(X_train, y_train)  # Fit the model on the training data

# Predict the values using the test data
y_pred = model.predict(X_test)

# Calculate RMSE (Root Mean Squared Error)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))

# Calculate MAE (Mean Absolute Error)
mae = mean_absolute_error(y_test, y_pred)

# Print the results
print(f"RMSE: {rmse}")
print(f"MAE: {mae}")

from sklearn.model_selection import GridSearchCV
from sklearn.tree import DecisionTreeRegressor

# Define the parameters to tune
param_grid = {
    'max_depth': [3, 5, 10, None],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4]
}

# Use GridSearchCV to search for the best parameters
grid_search = GridSearchCV(DecisionTreeRegressor(), param_grid, cv=5, scoring='neg_mean_squared_error')
grid_search.fit(X_train, y_train)

# Display the best parameters found
print("Best Parameters:", grid_search.best_params_)

# Use the best model for prediction
best_model = grid_search.best_estimator_
y_pred = best_model.predict(X_test)

# Calculate evaluation metrics
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae = mean_absolute_error(y_test, y_pred)

# Print the improved results
print(f"RMSE (After Hyperparameter Tuning): {rmse}")
print(f"MAE (After Hyperparameter Tuning): {mae}")
from fpdf import FPDF
import matplotlib.pyplot as plt

# Create a PDF document
pdf = FPDF()

# Add a page to the PDF
pdf.add_page()

# Set title of the document
pdf.set_font('Arial', 'B', 16)
pdf.cell(200, 10, txt="Model Evaluation Report", ln=True, align='C')

# Add space
pdf.ln(10)

# Add introduction section
pdf.set_font('Arial', '', 12)
pdf.multi_cell(0, 10, txt="In this report, we summarize the results of the model evaluation for predicting Signal Strength (dBm). "
                          "We used Linear Regression and Decision Tree models and evaluated their performance using RMSE and MAE metrics.")

# Add RMSE and MAE results
pdf.ln(10)
pdf.set_font('Arial', 'B', 12)
pdf.cell(200, 10, txt="Model Evaluation Results", ln=True)
pdf.set_font('Arial', '', 12)
pdf.cell(200, 10, txt=f"Root Mean Squared Error (RMSE): {rmse:.2f}", ln=True)
pdf.cell(200, 10, txt=f"Mean Absolute Error (MAE): {mae:.2f}", ln=True)

# Add model improvement with hyperparameter tuning
pdf.ln(10)
pdf.set_font('Arial', 'B', 12)
pdf.cell(200, 10, txt="Hyperparameter Tuning Results", ln=True)
pdf.set_font('Arial', '', 12)
pdf.multi_cell(0, 10, txt="After applying hyperparameter tuning using GridSearchCV, the model performance was improved "
                          "with the following optimal parameters:")

# Show best hyperparameters from grid search
pdf.cell(200, 10, txt=f"Best Parameters: {grid_search.best_params_}", ln=True)

# Add space
pdf.ln(10)

# Optionally, include a plot (e.g., model errors)
plt.figure(figsize=(6, 4))
plt.plot(y_test.values, label="Actual")
plt.plot(y_pred, label="Predicted")
plt.xlabel('Test Samples')
plt.ylabel('Signal Strength (dBm)')
plt.title('Actual vs Predicted Signal Strength')
plt.legend()
plt.savefig('plot.png')  # Save plot as an image

# Add plot to PDF
pdf.ln(10)
pdf.image('plot.png', x=10, y=pdf.get_y(), w=180)

# Output the PDF to a file
pdf.output("model_evaluation_report.pdf")

print("Report generated successfully!")
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load the dataset
data = pd.read_csv('enterprise_wifi_dataset.csv')

# Check column names to verify correctness
print("Available columns:", data.columns)

# 2. Convert timestamp and create Day_part
data['Timestamp'] = pd.to_datetime(data['Timestamp'])
data['Hour'] = data['Timestamp'].dt.hour
data['Day_part'] = pd.cut(
    data['Hour'],
    bins=[0, 6, 12, 18, 24],
    labels=['Night', 'Morning', 'Afternoon', 'Evening'],
    right=False
)

# 3. Define features and target
features = ['X_position', 'Y_position', 'Floor', 'SSID', 'Day_part']
X = data[features]
y = data['Signal_dBm']

# 4. Preprocessing pipeline
numeric_features = ['X_position', 'Y_position']
numeric_transformer = Pipeline(steps=[
    ('scaler', StandardScaler())
])

categorical_features = ['Floor', 'SSID', 'Day_part']
categorical_transformer = Pipeline(steps=[
    ('onehot', OneHotEncoder(handle_unknown='ignore'))
])

preprocessor = ColumnTransformer(
    transformers=[
        ('num', numeric_transformer, numeric_features),
        ('cat', categorical_transformer, categorical_features)
    ]
)

# 5. Split the data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 6. Build the full pipeline with model
model = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('regressor', RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1))
])

# 7. Train the model
model.fit(X_train, y_train)

# 8. Evaluate the model
y_pred = model.predict(X_test)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print("Model Performance:")
print(f"RMSE: {rmse:.2f}")
print(f"R² Score: {r2:.2f}")

# 9. Feature importance visualization
feature_importances = model.named_steps['regressor'].feature_importances_
feature_names = model.named_steps['preprocessor'].get_feature_names_out()

plt.figure(figsize=(12, 6))
sns.barplot(x=feature_importances, y=feature_names)
plt.title('Feature Importance')
plt.xlabel('Importance')
plt.ylabel('Features')
plt.tight_layout()
plt.show()
from sklearn.model_selection import GridSearchCV

# 1. Define the parameter grid to search over
param_grid = {
    'regressor__n_estimators': [100, 200, 300],
    'regressor__max_depth': [None, 10, 20],
    'regressor__min_samples_split': [2, 5, 10]
}

# 2. Initialize GridSearchCV
grid_search = GridSearchCV(
    estimator=model,
    param_grid=param_grid,
    cv=5,
    scoring='neg_mean_squared_error',
    n_jobs=-1,
    verbose=2
)

# 3. Fit the grid search to the training data
grid_search.fit(X_train, y_train)

# 4. Get the best model
best_model = grid_search.best_estimator_

# 5. Predict using the optimized model
y_pred_optimized = best_model.predict(X_test)

# 6. Evaluate the optimized model
rmse_opt = np.sqrt(mean_squared_error(y_test, y_pred_optimized))
r2_opt = r2_score(y_test, y_pred_optimized)

print("\nOptimized Model Performance:")
print(f"Best Parameters: {grid_search.best_params_}")
print(f"Optimized RMSE: {rmse_opt:.2f}")
print(f"Optimized R² Score: {r2_opt:.2f}")
from xgboost import XGBRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score

# 1. XGBoost Model
xgb_model = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('regressor', XGBRegressor(n_estimators=100, learning_rate=0.1, max_depth=6, random_state=42))
])
xgb_model.fit(X_train, y_train)
xgb_pred = xgb_model.predict(X_test)

# Evaluation
xgb_rmse = np.sqrt(mean_squared_error(y_test, xgb_pred))
xgb_r2 = r2_score(y_test, xgb_pred)
print(f"XGBoost RMSE: {xgb_rmse:.2f}")
print(f"XGBoost R²: {xgb_r2:.2f}")

# 2. Neural Network (MLP Regressor)
mlp_model = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('regressor', MLPRegressor(hidden_layer_sizes=(50, 25), max_iter=1000, random_state=42))
])
mlp_model.fit(X_train, y_train)
mlp_pred = mlp_model.predict(X_test)

# Evaluation
mlp_rmse = np.sqrt(mean_squared_error(y_test, mlp_pred))
mlp_r2 = r2_score(y_test, mlp_pred)
print(f"Neural Network RMSE: {mlp_rmse:.2f}")
print(f"Neural Network R²: {mlp_r2:.2f}")

# 3. Compare All Models
models = {
    'Random Forest': best_model,
    'XGBoost': xgb_model,
    'Neural Network': mlp_model
}

print("\nModel Comparison (R² Scores):")
for name, model in models.items():
    score = model.score(X_test, y_test)
    print(f"{name}: R² = {score:.2f}")
import joblib
import json
import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error, r2_score

# 1. Save the best model (XGBoost in this case)
joblib.dump(xgb_model, 'best_wifi_model.pkl')

# 2. Save the preprocessor used for transforming data
joblib.dump(preprocessor, 'data_preprocessor.pkl')

# 3. Save model metadata and performance for documentation or API usage
model_info = {
    'model_type': 'XGBRegressor',
    'training_date': pd.Timestamp.now().strftime('%Y-%m-%d'),
    'features': list(features),  # Make sure 'features' is defined earlier
    'performance': {
        'RMSE': float(np.sqrt(mean_squared_error(y_test, xgb_pred))),
        'R2': float(r2_score(y_test, xgb_pred))
    }
}

# Save the model info as a JSON file
with open('model_info.json', 'w') as f:
    json.dump(model_info, f, indent=4)

# 4. Example use-case: Predict signal strength for a new sample
sample_input = pd.DataFrame([{
    'X_position': 30,
    'Y_position': 20,
    'Floor': 'Floor_1',
    'SSID': 'Corporate_Main',
    'Day_part': 'Afternoon'
}])

# Predict the signal strength using the saved model
prediction = xgb_model.predict(sample_input)
print(f"Predicted WiFi Signal: {prediction[0]:.2f} dBm")
import matplotlib.pyplot as plt
import seaborn as sns

# Compute residuals
residuals = y_test - xgb_pred

# Plot distribution of residuals
plt.figure(figsize=(10, 4))
sns.histplot(residuals, kde=True)
plt.title('Distribution of Residuals')
plt.xlabel('Prediction Error (dBm)')
plt.ylabel('Frequency')
plt.grid(True)
plt.show()

# Plot actual vs predicted values
plt.figure(figsize=(6, 6))
sns.scatterplot(x=y_test, y=xgb_pred)
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--')
plt.xlabel('Actual Signal')
plt.ylabel('Predicted Signal')
plt.title('Actual vs. Predicted')
plt.grid(True)
plt.show()
from sklearn.inspection import permutation_importance

# Compute feature importance using permutation
perm_importance = permutation_importance(xgb_model, X_test, y_test, n_repeats=10, random_state=42)

# Create a bar plot for feature importances
sorted_idx = perm_importance.importances_mean.argsort()[::-1]
plt.figure(figsize=(10, 4))
plt.bar(range(len(sorted_idx)), perm_importance.importances_mean[sorted_idx])
plt.xticks(range(len(sorted_idx)), [features[i] for i in sorted_idx], rotation=45)
plt.title('Feature Importance (Permutation)')
plt.ylabel('Importance')
plt.tight_layout()
plt.show()
