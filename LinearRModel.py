# Dự đoán giá Bitcoin bằng Linear Regression - Phiên bản sinh viên

# Bước 1: Import thư viện
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# Bước 2: Đọc dữ liệu
data = pd.read_csv('BTC-USD.csv')
data['Date'] = pd.to_datetime(data['Date'])
data.set_index('Date', inplace=True)

# Bước 3: Chuẩn hóa dữ liệu
scaler = MinMaxScaler(feature_range=(0, 1))
scaled_data = scaler.fit_transform(data[['Close']])

# Bước 4: Tạo tập train/test
train_size = int(len(scaled_data) * 0.8)
train_data = scaled_data[:train_size]
test_data = scaled_data[train_size-60:]  # lùi 60 ngày

# Bước 5: Tạo bộ dữ liệu X, y
def create_dataset(data, time_step=60):
    X, y = [], []
    for i in range(time_step, len(data)):
        X.append(data[i-time_step:i, 0])
        y.append(data[i, 0])
    return np.array(X), np.array(y)

X_train, y_train = create_dataset(train_data, 60)
X_test, y_test = create_dataset(test_data, 60)

# Bước 6: Xây dựng mô hình Linear Regression
model = LinearRegression()
model.fit(X_train, y_train)

# Bước 7: Dự đoán
y_pred = model.predict(X_test)

# Bước 8: Đưa dữ liệu về giá trị thật
predicted_prices = scaler.inverse_transform(y_pred.reshape(-1,1))
real_prices = scaler.inverse_transform(y_test.reshape(-1,1))

# Bước 9: Đánh giá mô hình
rmse = np.sqrt(mean_squared_error(real_prices, predicted_prices))
mae = mean_absolute_error(real_prices, predicted_prices)
mape = np.mean(np.abs((real_prices - predicted_prices) / real_prices)) * 100
r2 = r2_score(real_prices, predicted_prices)

print('\n--- Đánh giá mô hình Linear Regression ---')
print(f'RMSE (Sai số bình phương trung bình): {rmse:.2f}')
print(f'MAE  (Sai số tuyệt đối trung bình):    {mae:.2f}')
print(f'MAPE (Tỷ lệ sai số phần trăm trung bình): {mape:.2f}%')
print(f'R² Score (Độ chính xác mô hình):        {r2:.4f}')
print('-------------------------------------------\n')

# Bước 10: Vẽ biểu đồ
plt.figure(figsize=(12,6))
plt.plot(data.index[:train_size], scaler.inverse_transform(train_data), label='Train')
plt.plot(data.index[train_size:], real_prices, label='Test - Thực tế')
plt.plot(data.index[train_size:], predicted_prices, label='Test - Dự đoán')
plt.title('Dự đoán giá Bitcoin bằng Linear Regression')
plt.xlabel('Ngày')
plt.ylabel('Giá Bitcoin (USD)')
plt.legend()
plt.show()
