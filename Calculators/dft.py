# Purpose: Rederive and implement a discrete fourier transform on a given dataset.
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

# # For simulation/testing
import Testing_and_DAQ.Miscellaneous.sample_data as sample_data
df = sample_data.generate_signal(C=12, noise_stdev = 0.05)

t = df['Time ms']
f = df['Voltage']

# -------------------------------------------------
# User defined functions

def dft(f):
    '''
    Implementing discrete fourier transform.
    
    Output: pandas dataframe of the fourier transform sequence 
    '''
    
    N = len(f)
    W_N = np.exp(-2j*np.pi/N)
    X_k = []
    
    for k in range(N):
        total = 0
        for n in range(N):
            total += f.iloc[n] * (W_N**(k*n))
            
        X_k.append(total)
    
    return pd.DataFrame({'X_k': X_k})
    
def create_figure(X: pd.DataFrame, t: pd.DataFrame, show=True):

    N = int(len(f))
    print(N)
    dt = t.iloc[1]-t.iloc[0]
    freqs = np.fft.fftfreq(N, d=dt)
    half = N//2

    magnitude = 2 * np.abs(X[:half]) /N
    magnitude.iloc[0] /= 2

    print(freqs[:half])
        

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7))

    ax1.plot(t, f)
    ax1.set_xlabel('Time (ms)')
    ax1.set_ylabel('Voltage')
    ax1.set_title('Time domain')
    ax1.grid(True)

    ax2.stem(freqs[:half], magnitude)
    ax2.set_xlabel('Frequency (kHz)')
    ax2.set_ylabel('Amplitude')
    ax2.set_title('Magnitude spectrum')
    ax2.grid(True)

    plt.tight_layout()
    plt.show()
  
# End of user defined functions
# -------------------------------------------------  

# Sample code
X = dft(f)
create_figure(X, t, show=True)
