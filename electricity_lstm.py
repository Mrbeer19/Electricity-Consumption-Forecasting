import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dropout, Dense
import os

# ตั้งค่า Seed เพื่อให้ได้ผลลัพธ์เหมือนเดิมทุกครั้ง
np.random.seed(42)

# 1. โหลดข้อมูลจากไฟล์ CSV (Dataset)
dataset_path = 'electricity_dataset.csv'
if not os.path.exists(dataset_path):
    print(f"Error: ไม่พบไฟล์ {dataset_path}")
    exit(1)

df = pd.read_csv(dataset_path)

print("ตัวอย่างข้อมูลเบื้องต้น:")
print(df.head())
# เลือกตัวแปรที่นำมาฝีกโมเดล (Features)
features = ['Usage', 'Temperature', 'Residents', 'Bill']
data = df[features].values

# 2. การจัดการข้อมูล (Data Preprocessing - Scaling)
# แปลงข้อมูลให้อยู่ในช่วง [0, 1]
scaler = MinMaxScaler(feature_range=(0, 1))
scaled_data = scaler.fit_transform(data)

# 3. การทำ Windowing
# ใช้ข้อมูลย้อนหลัง 12 เดือน (t-12 to t-1) เพื่อทายเดือนถัดไป (t)
X = []
y = []
n_steps = 6

for i in range(n_steps, len(scaled_data)):
    X.append(scaled_data[i-n_steps:i])
    y.append(scaled_data[i, 3]) # ทายคอลัมน์ Index 3 คือ 'Bill'

X, y = np.array(X), np.array(y)

# แบ่งข้อมูลเป็น Train Set (80%) และ Test Set (20%)
train_size = int(len(X) * 0.8)
X_train, X_test = X[:train_size], X[train_size:]
y_train, y_test = y[:train_size], y[train_size:]

print(f"\nรูปร่างชุดข้อมูล Train (X_train): {X_train.shape}")
print(f"รูปร่างเป้าหมาย Train (y_train): {y_train.shape}")

# 4. สร้างโครงสร้างโมเดล LSTM
model = Sequential([
    # ชั้นที่ 1: LSTM (ลดจำนวนหน่วยลงเพื่อให้เหมาะกับข้อมูลน้อย)
    LSTM(24, activation='tanh', input_shape=(n_steps, X.shape[2]), return_sequences=True),
    Dropout(0.1),
    
    # ชั้นที่ 2: LSTM
    LSTM(24, activation='tanh'),
    Dropout(0.1),
    
    # ชั้นส่งออก
    Dense(1)
])

# ระบุ Optimizer และ Loss function (ใช้ Mean Squared Error)
model.compile(optimizer='adam', loss='mse')
model.summary()

# 5. เทรนโมเดล
print("\nกำลังเทรนโมเดล...")
history = model.fit(X_train, y_train, epochs=50, batch_size=4, validation_split=0.1, verbose=1)

# 6. ทดสอบและวัดผลด้วย RMSE
predicted_scaled = model.predict(X_test)

# ต้องทำ Inverse Transform เพื่อเปลี่ยนค่าที่ทำนายได้ซึ่งสเกลแปลกๆ ให้กลับมาเป็นค่าเงินจริง
# เราต้องสร้างโคร่งอาร์เรย์หลอกๆ ที่มีมิติเท่าข้อมูลเริ่มต้นเพื่อถอดสเกล
dummy_array_pred = np.zeros((len(predicted_scaled), data.shape[1]))
dummy_array_pred[:, 3] = predicted_scaled.flatten()
predicted_bills = scaler.inverse_transform(dummy_array_pred)[:, 3]

dummy_array_actual = np.zeros((len(y_test), data.shape[1]))
dummy_array_actual[:, 3] = y_test
actual_bills = scaler.inverse_transform(dummy_array_actual)[:, 3]

# คำนวณความแม่นยำ (Accuracy) โดยใช้ MAPE (Mean Absolute Percentage Error)
mape = np.mean(np.abs((actual_bills - predicted_bills) / actual_bills)) * 100
accuracy_pct = 100 - mape

# คำนวณ Root Mean Squared Error
rmse = np.sqrt(mean_squared_error(actual_bills, predicted_bills))

print(f"\n📊 ผลการวัดผลโมเดล:")
print(f"✅ ความแม่นยำโมเดล (Accuracy): {accuracy_pct:.2f}%")
print(f"✅ ค่าความคลาดเคลื่อน (RMSE): {rmse:.2f} บาท")

# 7. วาดกราฟเปรียบเทียบข้อมูลจริงและค่าที่พยากรณ์
plt.figure(figsize=(10, 6))
plt.plot(actual_bills, color='blue', marker='o', label='Actual Bill (ค่าไฟจริง)')
plt.plot(predicted_bills, color='red', marker='x', linestyle='dashed', label='Predicted Bill (ค่าพยากรณ์)')
plt.title('เปรียบเทียบค่าไฟฟ้าจริง และค่าที่โมเดล LSTM พยากรณ์ได้')
plt.xlabel('เดือนที่จำลอง (ในส่วนของ Test Set)')
plt.ylabel('ค่าไฟฟ้า')
plt.legend()
plt.grid(True)

# บันทึกกราฟลงไฟล์
plot_path = 'lstm_prediction_plot.png'
plt.savefig(plot_path)
print(f"บันทึกกราฟผลลัพธ์ไว้ที่ {os.path.abspath(plot_path)}")
# plt.show() # คอมเมนต์ไว้เพื่อให้สคริปต์รันจบ ไม่ค้างหน้าต่าง

import joblib

# บันทึก "สมอง" ของโมเดล
model.save('my_lstm_model.keras')
# บันทึก "ไม้บรรทัดวัดสเกล" (สำคัญมาก! ถ้าไม่เซฟตัวนี้ จะแปลงค่ากลับเป็นเงินบาทไม่ได้)
joblib.dump(scaler, 'my_scaler.pkl')

print("💾 บันทึกโมเดล (my_lstm_model.keras) และ Scaler (my_scaler.pkl) สำเร็จ!")
