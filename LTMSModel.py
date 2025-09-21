# File: bitcoin_lstm_forecast.py

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.optimizers import Adam

# 1. Load dữ liệu
data = pd.read_csv('BTC-USD.csv')
data['Date'] = pd.to_datetime(data['Date'])
data = data[['Date', 'Close']]
data.set_index('Date', inplace=True)

# 2. Chuẩn hóa giá Close
scaler = MinMaxScaler(feature_range=(0, 1))
scaled_data = scaler.fit_transform(data[['Close']])

# 3. Tạo tập train/test
train_size = int(len(scaled_data) * 0.8)
train_data = scaled_data[:train_size]
test_data = scaled_data[train_size-60:]  # lấy lùi 60 bước để tạo bộ test

# 4. Tạo tập dữ liệu theo timestep
X_train, y_train = [], []
for i in range(60, len(train_data)):
    X_train.append(train_data[i-60:i, 0])
    y_train.append(train_data[i, 0])
X_train, y_train = np.array(X_train), np.array(y_train)

X_test, y_test = [], []
for i in range(60, len(test_data)):
    X_test.append(test_data[i-60:i, 0])
    y_test.append(test_data[i, 0])
X_test, y_test = np.array(X_test), np.array(y_test)

# Reshape để phù hợp input LSTM: [samples, timesteps, features]
X_train = X_train.reshape((X_train.shape[0], X_train.shape[1], 1))
X_test = X_test.reshape((X_test.shape[0], X_test.shape[1], 1))

# 5. Xây dựng mô hình LSTM
model = Sequential()
model.add(LSTM(units=50, return_sequences=False, input_shape=(X_train.shape[1], 1)))
model.add(Dense(1))

model.compile(optimizer=Adam(learning_rate=0.001), loss='mean_squared_error')

# 6. Huấn luyện
model.fit(X_train, y_train, epochs=50, batch_size=32, verbose=1)

# 7. Dự đoán
predictions = model.predict(X_test)
predictions = scaler.inverse_transform(predictions)
real_prices = scaler.inverse_transform(y_test.reshape(-1,1))

# 8. Đánh giá
rmse = np.sqrt(mean_squared_error(real_prices, predictions))
mae = mean_absolute_error(real_prices, predictions)
r2 = r2_score(real_prices, predictions)
mape = np.mean(np.abs((real_prices - predictions) / real_prices)) * 100

print('\n--- Đánh giá mô hình LSTM ---')
print(f'RMSE (Sai số bình phương trung bình): {rmse:.2f}')
print(f'MAE  (Sai số tuyệt đối trung bình):    {mae:.2f}')
print(f'MAPE (Tỷ lệ sai số phần trăm trung bình): {mape:.2f}%')
print(f'R² Score (Độ chính xác mô hình):        {r2:.4f}')
print('--------------------------------------\n')

# 9. Vẽ biểu đồ
plt.figure(figsize=(12,6))
train = data[:train_size]
test = data[train_size:]

plt.plot(train.index, train['Close'], label='Train')
plt.plot(test.index, real_prices, label='Test - Actual')
plt.plot(test.index, predictions, label='Test - Predicted')
plt.title('Dự đoán giá Bitcoin bằng LSTM')
plt.xlabel('Ngày')
plt.ylabel('Giá Bitcoin (USD)')
plt.legend()
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.gcf().autofmt_xdate()
plt.tight_layout()
plt.show()

# 10. Dự đoán 30 ngày tiếp theo
last_60_days = scaled_data[-60:]
future_predictions = []
current_input = last_60_days.copy()

for _ in range(30):
    pred = model.predict(current_input.reshape(1, 60, 1))
    future_predictions.append(pred[0,0])
    current_input = np.append(current_input[1:], pred)

future_predictions = scaler.inverse_transform(np.array(future_predictions).reshape(-1,1))
future_dates = pd.date_range(data.index[-1] + pd.Timedelta(days=1), periods=30)
future_df = pd.DataFrame({'Date': future_dates, 'Predicted Price': future_predictions.flatten()})

# 11. Lưu kết quả
future_df.to_csv('bitcoin_future_30days_lstm.csv', index=False)

print(future_df.head())
