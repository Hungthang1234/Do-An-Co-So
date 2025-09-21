# File: bitcoin_xgboost_forecast_vietnamese.py

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from sklearn.preprocessing import MinMaxScaler
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# 1. Load dữ liệu
data = pd.read_csv('BTC-USD.csv')

# 2. Xử lý dữ liệu
data['Date'] = pd.to_datetime(data['Date'])
data = data[['Date', 'Close']]
data.set_index('Date', inplace=True)

# 3. Chuẩn hóa giá đóng cửa
scaler = MinMaxScaler(feature_range=(0, 1))
data['Close_scaled'] = scaler.fit_transform(data[['Close']])

# 4. Tạo các đặc trưng trễ (lag features)
for lag in range(1, 4):  # 3 ngày trễ
    data[f'lag_{lag}'] = data['Close_scaled'].shift(lag)

data.dropna(inplace=True)

# 5. Chia tập huấn luyện và kiểm tra (80% train, 20% test)
train_size = int(len(data) * 0.8)
train = data.iloc[:train_size]
test = data.iloc[train_size:]

X_train = train.drop(['Close_scaled', 'Close'], axis=1)
y_train = train['Close_scaled']
X_test = test.drop(['Close_scaled', 'Close'], axis=1)
y_test = test['Close_scaled']

# 6. Huấn luyện mô hình
model = XGBRegressor(
    n_estimators=50,
    learning_rate=0.1,
    objective='reg:squarederror'
)
model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)

# 7. Dự đoán trên tập kiểm tra
y_pred = model.predict(X_test)

# 8. Đưa giá trị dự đoán về thang giá ban đầu
predicted_prices = scaler.inverse_transform(y_pred.reshape(-1,1))
real_prices = scaler.inverse_transform(y_test.values.reshape(-1,1))

# 9. Đánh giá mô hình
rmse = np.sqrt(mean_squared_error(real_prices, predicted_prices))
mae = mean_absolute_error(real_prices, predicted_prices)
r2 = r2_score(real_prices, predicted_prices)
mape = np.mean(np.abs((real_prices - predicted_prices) / real_prices)) * 100

print('\n--- Đánh giá mô hình ---')
print(f'RMSE (Sai số bình phương trung bình): {rmse:.4f}')
print(f'MAE  (Sai số tuyệt đối trung bình):     {mae:.4f}')
print(f'MAPE (Tỷ lệ sai số phần trăm trung bình): {mape:.2f}%')
print(f'R² Score (Độ chính xác mô hình):        {r2:.4f}')
print('--------------------------\n')

# 10. Vẽ biểu đồ giá thực tế vs giá dự đoán
plt.figure(figsize=(12,6))
plt.plot(test.index, real_prices, label='Giá thực tế')
plt.plot(test.index, predicted_prices, label='Giá dự đoán')
plt.title('Dự đoán giá Bitcoin bằng XGBoost')
plt.xlabel('Ngày')
plt.ylabel('Giá (USD)')
plt.legend()
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.gcf().autofmt_xdate()
plt.tight_layout()
plt.show()

# 11. Vẽ biểu đồ sai số dự đoán
errors = real_prices.flatten() - predicted_prices.flatten()

plt.figure(figsize=(12,5))
plt.plot(test.index, errors, label='Sai số dự đoán', color='orange')
plt.axhline(0, color='black', linestyle='--')
plt.title('Sai số dự đoán theo thời gian')
plt.xlabel('Ngày')
plt.ylabel('Sai số (Giá thực tế - Giá dự đoán)')
plt.legend()
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.gcf().autofmt_xdate()
plt.tight_layout()
plt.show()

# 12. Hàm dự đoán 30 ngày tương lai
def predict_future(model, last_row, days):
    future_preds = []
    current_input = last_row.copy()
    for _ in range(days):
        pred = model.predict(current_input.values.reshape(1, -1))[0]
        future_preds.append(pred)
        new_row = [pred] + list(current_input.values[:-1])
        current_input = pd.Series(new_row, index=current_input.index)
    return future_preds

last_row = data.drop(['Close_scaled', 'Close'], axis=1).iloc[-1]
future_preds_scaled = predict_future(model, last_row, 30)
future_preds = scaler.inverse_transform(np.array(future_preds_scaled).reshape(-1,1))

future_dates = pd.date_range(data.index[-1] + pd.Timedelta(days=1), periods=30)
future_df = pd.DataFrame({'Date': future_dates, 'Predicted Price': future_preds.flatten()})

# 13. Vẽ biểu đồ dự đoán 30 ngày tương lai
plt.figure(figsize=(12,5))
plt.plot(future_df['Date'], future_df['Predicted Price'], marker='o')
plt.title('Dự đoán giá Bitcoin 30 ngày tới')
plt.xlabel('Ngày')
plt.ylabel('Giá dự đoán (USD)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 14. Xuất kết quả ra file CSV
predicted_test = pd.DataFrame({
    'Date': test.index,
    'Actual Price': real_prices.flatten(),
    'Predicted Price': predicted_prices.flatten()
})

predicted_test.to_csv('bitcoin_predicted_vs_actual.csv', index=False)
future_df.to_csv('bitcoin_future_30days.csv', index=False)
