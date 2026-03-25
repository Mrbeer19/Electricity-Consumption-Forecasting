import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model
import joblib
import os

print("กำลังปลุก AI ขึ้นมาทำงาน...")

# 1. โหลดโมเดลและ Scaler ที่เราเซฟไว้
model = load_model('my_lstm_model.keras')
scaler = joblib.load('my_scaler.pkl')

# 2. โหลดข้อมูลประวัติการใช้ไฟ (เพื่อดึงข้อมูล 12 เดือนล่าสุด)
df = pd.read_csv('electricity_dataset.csv')
features = ['Usage', 'Temperature', 'Residents', 'Bill']

# ดึงข้อมูล 6 เดือนสุดท้าย (t-6 ถึง t-1)
last_6_months = df[features].tail(6).values 

# 3. แปลงสเกลข้อมูลชุดใหม่
scaled_data = scaler.transform(last_6_months)

# 4. จัดรูปแบบให้เป็น 3 มิติ (1 ตัวอย่าง, 12 Time steps, 4 Features) ตามที่ LSTM ต้องการ
X_new = np.array([scaled_data])

# 5. สั่งให้ AI ทำนาย!
predicted_scaled = model.predict(X_new)

# 6. แปลงค่าที่ทำนายได้ กลับมาเป็นตัวเลขเงินบาท (ใช้วิธี Dummy Array แบบเดิม)
dummy_array = np.zeros((1, len(features)))
dummy_array[0, 3] = predicted_scaled[0][0] # คอลัมน์ที่ 3 คือ Bill
predicted_bill = scaler.inverse_transform(dummy_array)[0, 3]

print("-" * 40)
print(f"🔮 สรุป: จากประวัติ 6 เดือนล่าสุด")
print(f"⚡ AI ทำนายว่า 'ค่าไฟเดือนถัดไป' ของคุณจะอยู่ที่ประมาณ: {predicted_bill:,.2f} บาท")
print("-" * 40)