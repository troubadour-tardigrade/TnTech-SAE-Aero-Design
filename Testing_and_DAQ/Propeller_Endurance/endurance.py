# Purpose: Determine the 
# Author: Nick Romsdal
# Date December 2026
import pandas as pd
import os
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from math import floor, log10

# For simulation
# import Miscellaneous.sample_data



# -----------------------------------------
# Simulated Battery Specs
class battery:
    cell_count = 3
    VOLT_PER_CELL = 3.7
    voltage = cell_count*VOLT_PER_CELL
    bingoVoltage = float(cell_count * 3.0)
# -----------------------------------------

# -----------------------------------------
# ADC Specs
class ADC:
    stdev = 0.003        # Units: V
    moe = 0.1
    
# -----------------------------------------

# For simulation/testing
# df = sample_data.generate_signal(C=battery.voltage, noise_stdev=0.005)


# For application
folder = os.getcwd() + "\\plot_data_csv\\"
file = "SAMPLE-DATA_csv.csv"
df = pd.read_csv((folder+file))
    
# Pull time, and voltage from loaded csv file
t = df[['Time ms']]  
v = df[['Voltage']]

t.iloc[:, 0] -= t.iloc[0, 0]      # Calculating elapsed time by subtracting starting time (time.iloc[0,0]) from each value in time (time.iloc[:, 0])


def calculateBingoTime(data_time, data_signal, stdev=ADC.stdev, moe=ADC.moe):
    
    
    # Number of samples needed to confirm a voltage value. 
    # This will be used to determine necessary number of samples needed to shut down endurance run by reading this number of samples at or below threshold voltage.
    afirmSamples = 10
    
    running = False
    
    # Determining timestamp of rising above threshold voltage
    temp = afirmSamples
    for i in range(0,len(data_signal)):
        # print(data_signal.iloc[i, 0])
        if data_signal.iloc[i,0] < battery.bingoVoltage:
                    temp = afirmSamples
                    
        elif data_signal.iloc[i,0] >= battery.bingoVoltage:
            # print(f"[{k}]\tPossible bingo at: ", t[k])
            temp-= 1
            
        if temp <= 0:
                # print(f"[{k}]\tBingo at: ", t[k], "seconds")
                running = True
                break
            
        elif temp > 0:
            pass
    
    # print("Loop 1 clear", i)
    # Determining timestamp of dropping below threshold voltage
    temp = afirmSamples
    
    for k in range(i+1,len(data_signal)):
        # print(data_signal.iloc[k, 0])
        if data_signal.iloc[k,0] < battery.bingoVoltage:
            temp -=1
            
        elif data_signal.iloc[k,0] >= battery.bingoVoltage:
            # print(f"[{k}]\tPossible bingo at: ", t[k])
            temp = afirmSamples
            
        if temp <= 0:
            # print(f"[{k}]\tBingo at: ", t[k], "seconds")
            return t.iloc[k,0] - t.iloc[i,0]
    
    

# # Sample code
# bingo = calculateBingoTime(t, v)
# # print(f"Number of samples needed to confirm end of endurance run (Bingo): {samples_needed()}")
# print(f"Threshold battery voltage to trigger end of run (Bingo): {battery.bingoVoltage} V")
# print(f"Endurance: {round(bingo, 3)} seconds")

# plt.plot(t, v)
# plt.plot(t, np.ones(np.size(v))*battery.bingoVoltage)
# plt.show()