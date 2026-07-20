import numpy as np
from sklearn.preprocessing import MinMaxScaler


def build_sequences(prices: np.ndarray, seq_length: int):
    x,y = [],[]
    for i in range(len(prices) -seq_length):
        x.append(prices[i : i + seq_length])
        y.append(prices[i : i + seq_length])
    return np.array(x), np.array(y)

def prepare_training_data(prices:np.ndarray, seq_length:int, val_split:float=0.15):

    scaler =MinMaxScaler(feature_range=(0,1))
    scaled = scaler.fit_transform(prices.reshape(-1,1)).flatten()

    X, y = build_sequences(scaled, seq_length)
    X = X.reshape((X.shape[0], X.shape[1], 1))
    split_idx = int(len(X) * (1 - val_split))
    X_train, X_val = X[:split_idx], X[split_idx:]
    y_train, y_val = y[:split_idx], y[split_idx:]

    return X_train, y_train, X_val, y_val, scaler