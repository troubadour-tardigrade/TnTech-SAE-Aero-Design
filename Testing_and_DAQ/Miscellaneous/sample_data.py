import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

# -----------------------------------------
# Simulated Battery Specs
class battery:
    cell_count = 4
    VOLT_PER_CELL = 3.7
    voltage = cell_count*VOLT_PER_CELL
    bingoVoltage = cell_count * 3.0
# -----------------------------------------

# -----------------------------------------
# ADC Specs
class ADC:
    stdev = 0.003        # Units: V
    
    
# -----------------------------------------

def generate_signal(C, noise_stdev:float, duration = 300):
    '''
    Generate a random signal with noise
    
    Output: pandas dataframes for time and signal
    '''
    

    # Generated battery voltage profile
    A = 0.0075


    t = np.linspace(0,duration, (duration*2))

    f = -((A*t)**2) + C

    for i, val in enumerate(f):
        if val <= 0:
            f[i] = 0
            
    # Adding noise to signal
    noise = np.random.normal(0, noise_stdev, len(f))

    # Add noise to signal while also increasing the noise strength as time progresses
    for j, val in enumerate(f):
        f[j] = f[j] + (noise[j]*j)
            
    df = pd.DataFrame({'Time ms': t, 'Voltage': f})
    
    
    return df


    
