# Purpose: Plot throttle vs time graph taking into consideration PWM throttle. 
# Author: Nick Romsdal
# Date: November 2026 - December 2026

import pandas as pd
import os
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from math import floor, log10

# Plotting Variables
trendlineDegree = 2
trendlineEqRounding = 5

# Load in data as csv file
folder = os.getcwd() + "\\Maximum Thrust\\plot_data_csv\\"
file = "Cobra_2820_840kv_12x4CF.csv"
df = pd.read_csv((folder+file))
    
# Pull time, thrust, and PWM values from loaded csv file
time = df[['Time ms']]  
thrust = df[['Weight lbs']]
pwm = df[['PWM VAL']]

time.iloc[:, 0] -= time.iloc[0, 0]      # Calculating elapsed time by subtracting starting time (time.iloc[0,0]) from each value in time (time.iloc[:, 0])

# -------------------------------------------------
# User defined functions
def count_file_revisions(fileFolderCWD: str, fileDesired: str):
    '''
    Function to walk through the provided folder directory path parameter (file_folder_cwd) 
    and count the number of instances of the provided file parameter (file).  If there are no 
    copies, the function should simply return the provided file parameter. Otherwise if there are 
    copies, the function should return the file parameter with a numerical suffix which is one more
    than the number of copies in the folder.
    '''
    
    copies = 0
    returnFileName = fileDesired
    
    for file in os.listdir(fileFolderCWD):
        if file[:len(fileDesired)-4] == fileDesired[:-4]:   # -4 is intended to remove the file type (.png, .txt, .pdf, etc) 
            # if file matches parameter fileDesired, increment copy count
            copies+= 1
            
    if copies > 0:
        # if copy count greater than 0, add suffix, otherwise do nothing
        returnFileName = fileDesired[:-4] + f"_{copies}" + fileDesired[-4:]
        
    else:
        pass
    
    savePath = fileFolderCWD + "\\" + returnFileName
    return [savePath, copies]
    

# Function to round value to first significant digit
def round_to_first_non_zero(n):
    if n == 0:
        return 0
    # Calculate the number of decimal places needed
    # math.floor(math.log10(abs(n))) gives the exponent of the first non-zero digit
    # e.g., 0.0023 -> log10 is approx -2.63 -> floor is -3
    # We want to round to 1 significant figure, so we round to -(-3) = 3 decimal places
    decimals = -floor(log10(abs(n)))
    return [round(n, decimals), decimals]
            
    
# Determine range of each throttle value (Range of dataset where throttle is 10%, 20%, 30%, ...)
def throttleSubsetRanges(pwm):
    throttlePWM = []
    i = 1
    while i<(len(pwm) - 1):
        if pwm.iloc[i,0] != pwm.iloc[i+1,0]:        # If the next PWM value does not equal the current pwm value
            temp = []
            
            if len(throttlePWM) == 0:               # If this is the first throttle value, add the index range values straight away
                temp.append(pwm.iloc[i, 0])
                temp.append(1)
                temp.append(i+2)
            else:
                temp.append(pwm.iloc[i, 0])
                temp.append(throttlePWM[len(throttlePWM)-1][2]-1)       # If this is not the first throttle value, we have to do a little more math to find the data range. 
                temp.append(i+2)

            
            throttlePWM.append(temp)    
        i = i+1
        
    return throttlePWM


def thrust_stat_analysis(thrust, throttlePWM):
    # For each unique PWM value found in the above while loop, 
    avg_thrust = []
    moe_thrust = []
    throttle_arr = []

    for throttle in range(0,10):
        
        data = thrust.iloc[throttlePWM[throttle][1]:throttlePWM[throttle][2]-1]
        
        n = len(data)   
        mean = np.mean(data)
        std_dev = np.std(data, ddof=1)  # Sample standard deviation
        se = std_dev / np.sqrt(n)        # Standard error

        # Critical value for 95% confidence
        z_critical = stats.norm.ppf(0.975)

        margin_of_error = round_to_first_non_zero(np.squeeze(z_critical * se))
        
        avg_thrust.append(mean.round(margin_of_error[1]))
        moe_thrust.append(margin_of_error[0])
        throttle_arr.append(throttle*10)
        
        # print(f"THROTTLE: {throttle*10}\t|\tAVG THRUST: {mean.round(4)}")
        
    return [avg_thrust, moe_thrust, throttle_arr]


def create_trendline(throttle_arr, avg_thrust, trendlineDegree):
    fit = np.polyfit(throttle_arr, avg_thrust, trendlineDegree)

    trendline = np.poly1d(fit)

    r2 = stats.linregress(throttle_arr, avg_thrust)[2]
    
    return [trendline, r2, fit]


def create_figure(throttle_arr, avg_thrust, trendlineEqRounding, moe_thrust, fit, show=True):
    # Plotting data on graph and table
    fig, (ax, tableax) = plt.subplots(2, 1)

    tableax.axis('off')
    tableax.table(
        cellText = np.column_stack([throttle_arr, np.round(avg_thrust, trendlineEqRounding), np.round(moe_thrust, trendlineEqRounding)]).tolist(),
        colLabels=["Throttle Percentage", "Average Thrust (lbf)", "Margin of Error"],
        loc='center',
        cellLoc='center'
    )


    ax.errorbar(throttle_arr, avg_thrust, yerr=np.squeeze(moe_thrust), fmt='o', color='purple', ecolor='lightgray', 
                elinewidth=2, capsize=5, markersize=3)
    ax.plot(throttle_arr, trendline(throttle_arr), 'y--')
    ax.set_title("Throttle percentage (%) vs Thrust (lbf)")
    ax.set_xlabel("Throttle Percentage")
    ax.set_ylabel("Thrust Generated (lbf)")
    ax.text(2, avg_thrust[len(avg_thrust)-2], (f"Thrust(%) = {fit[0].round(trendlineEqRounding)} %^2 + {fit[1].round(trendlineEqRounding)} % + {fit[2].round(trendlineEqRounding)}"))
    ax.text(2, avg_thrust[len(avg_thrust)-2] - 1.25, f"R2: {r2.round(trendlineEqRounding)}")
    ax.grid(True)

    if show:
        plt.tight_layout()
        plt.show()
        
    else:
        pass

    # -------------------------------------------------
    # Saving file

    # Creating filename
    imageFileName = file[:-4]
    imageFolder = os.getcwd() + "\\" + "maximum_thrust_plots\\"
    imageFile = imageFileName + "_MAX_THRUST_PLOT.png"


    # Checking if filename already exists
    imageFileRev = count_file_revisions(imageFolder, imageFile)


    # Saving file with unique filename
    fig.savefig(imageFileRev[0], dpi=300)
    
    return imageFileRev[0]


# End of User defined functions
# -------------------------------------------------

# Divide thrust data into data subsets by associated throttle level ([Thrust at 10% throttle], [Thrust at 20% throttle], ...)
throttlePWM = throttleSubsetRanges(pwm)

# Determine average thrust at each throttle value and the associated margin of error
[avg_thrust, moe_thrust, throttle_arr] = thrust_stat_analysis(thrust, throttlePWM)

# Create trendline R2 value, and trendline coefficients from average thrust value
[trendline, r2, fit] = create_trendline(throttle_arr, avg_thrust, trendlineDegree)

# Put it all together and create a plot. 
create_figure(throttle_arr, avg_thrust, trendlineEqRounding, moe_thrust, fit, True)