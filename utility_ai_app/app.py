import tkinter as tk
from tkinter import ttk, messagebox

def calculate_forecast():
    try:
        # ดึงข้อมูลจากช่องกรอก
        elec_history_str = entry_elec_hist.get()
        water_history_str = entry_water_hist.get()
        people_str = entry_people.get()
        season = combo_season.get()
        behavior = combo_behavior.get()

        # แปลงข้อมูลเป็นตัวเลข
        elec_history = [float(x.strip()) for x in elec_history_str.split(',') if x.strip()]
        water_history = [float(x.strip()) for x in water_history_str.split(',') if x.strip()]
        people = int(people_str)
        
        if not elec_history or not water_history:
            messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกประวัติค่าใช้จ่ายให้ถูกต้อง")
            return
            
        # 1. วิเคราะห์แนวโน้มจากค่าเฉลี่ย
        avg_elec = sum(elec_history) / len(elec_history)
        avg_water = sum(water_history) / len(water_history)
        
        # คำนวณอัตราการเติบโต (เทียบเดือนล่าสุดกับค่าเฉลี่ยก่อนหน้า)
        if len(elec_history) >= 2:
            trend_elec = elec_history[-1] / (sum(elec_history[:-1]) / len(elec_history[:-1]))
        else:
            trend_elec = 1.0
            
        if len(water_history) >= 2:
            trend_water = water_history[-1] / (sum(water_history[:-1]) / len(water_history[:-1]))
        else:
            trend_water = 1.0
            
        # จำกัดไม่ให้แนวโน้มแกว่งเกินไป
        trend_elec = max(0.8, min(1.3, trend_elec))
        trend_water = max(0.8, min(1.3, trend_water))
            
        # 2. ปรับตัวแปรตามฤดูกาล (Season Factor)
        season_factors_elec = {'ฤดูร้อน': 1.25, 'ฤดูฝน': 1.0, 'ฤดูหนาว': 0.9}
        season_factors_water = {'ฤดูร้อน': 1.15, 'ฤดูฝน': 1.0, 'ฤดูหนาว': 0.95}
        sf_e = season_factors_elec.get(season, 1.0)
        sf_w = season_factors_water.get(season, 1.0)
        
        # 3. ปรับตัวแปรตามพฤติกรรม (Behavior Factor)
        bh_factors = {'ใช้งานปกติ': 1.0, 'ใช้งานเยอะ (เช่น Work from home)': 1.25, 'เน้นประหยัดพิเศษ': 0.85}
        bf = bh_factors.get(behavior, 1.0)
        
        # คำนวณผลลัพธ์ที่คาดการณ์
        pred_e = avg_elec * trend_elec * sf_e * bf
        pred_w = avg_water * trend_water * sf_w * bf
        
        # กำหนดช่วงบวกลบ (±10%)
        e_min, e_max = int(pred_e * 0.9), int(pred_e * 1.1)
        w_min, w_max = int(pred_w * 0.9), int(pred_w * 1.1)
        
        # สร้างข้อความผลลัพธ์
        result_text = f"💡 ค่าไฟเดือนหน้าคาดว่าจะอยู่ที่: {int(pred_e):,} บาท\n"
        result_text += f"   (ช่วงประมาณ {e_min:,} - {e_max:,} บาท)\n\n"
        
        result_text += f"💧 ค่าน้ำเดือนหน้าคาดว่าจะอยู่ที่: {int(pred_w):,} บาท\n"
        result_text += f"   (ช่วงประมาณ {w_min:,} - {w_max:,} บาท)\n\n"
        
        result_text += "-"*50 + "\n"
        
        # สร้างข้อความเหตุผล (Reasoning AI)
        reason = "🧠 เหตุผลที่ AI คาดการณ์:\n"
        if trend_elec > 1.05:
            reason += "- จากประวัติ แนวโน้มการใช้ไฟของคุณกำลังสูงขึ้น\n"
        elif trend_elec < 0.95:
            reason += "- จากประวัติ คุณมีแนวโน้มการใช้น้ำ/ไฟที่ประหยัดขึ้น\n"
            
        if season == 'ฤดูร้อน':
            reason += "- ฤดูร้อนส่งผลให้แอร์และตู้เย็นทำงานหนักขึ้น ใช้น้ำมากขึ้นในการคลายร้อน\n"
        if behavior == 'ใช้งานเยอะ (เช่น Work from home)':
            reason += f"- การที่มีคนอยู่บ้าน {people} คนในช่วงกลางวัน ทำให้มีการใช้งานทั้งวัน\n"
            
        result_text += reason + "\n"
        
        # แนะนำการปรับปรุง
        advice = "🛡️ คำแนะนำเพื่อลดค่าใช้จ่าย:\n"
        advice += "- ล้างแอร์อย่างน้อยทุก 6 เดือน และตั้งอุณหภูมิแอร์ที่ 26-27 องศา (เปิดพัดลมช่วย)\n"
        if season == 'ฤดูร้อน':
            advice += "- รดน้ำต้นไม้ในช่วงเช้าหรือเย็นเพื่อลดการระเหยของน้ำ\n"
        if behavior == 'ใช้งานเยอะ (เช่น Work from home)':
            advice += "- ควบคุมการเปิดปิดไฟและแอร์ในห้องที่ไม่ได้ใช้งานเป็นเวลานาน\n"
            
        result_text += advice
        
        # แสดงผลในหน้าจอ
        text_result.delete('1.0', tk.END)
        text_result.insert(tk.END, result_text)
        
    except Exception as e:
        messagebox.showerror("พบข้อผิดพลาด", f"รูปแบบข้อมูลอาจไม่ถูกต้องครับ\nรายละเอียด: {str(e)}")

# การตั้งค่าหน้าจอโปรแกรม (GUI)
root = tk.Tk()
root.title("AI วิเคราะห์และคาดการณ์ค่าไฟ-ค่าน้ำ")
root.geometry("600x650")
root.configure(padx=20, pady=20)
try:
    # พยายามใช้ Theme ที่ดูทันสมัยขึ้น
    style = ttk.Style()
    style.theme_use('clam')
except:
    pass

# ส่วนหัว
header = ttk.Label(root, text="🤖 AI คาดการณ์ค่าไฟ-ค่าน้ำล่วงหน้า", font=("Helvetica", 16, "bold"))
header.pack(pady=(0, 15))

# ส่วนกรอกข้อมูล
frame_input = ttk.LabelFrame(root, text=" 📝 กรอกข้อมูลประวัติการใช้งานของคุณ ", padding=15)
frame_input.pack(fill="x", pady=5)

# Input: ค่าไฟ
ttk.Label(frame_input, text="ค่าไฟ 3 เดือนย้อนหลัง:\n(คั่นด้วยลูกน้ำ เช่น 1500,1600,1800)").grid(row=0, column=0, sticky="w", pady=8)
entry_elec_hist = ttk.Entry(frame_input, width=30)
entry_elec_hist.insert(0, "1500, 1600, 1800")
entry_elec_hist.grid(row=0, column=1, sticky="w", pady=8, padx=10)

# Input: ค่าน้ำ
ttk.Label(frame_input, text="ค่าน้ำ 3 เดือนย้อนหลัง:\n(คั่นด้วยลูกน้ำ เช่น 200,220,250)").grid(row=1, column=0, sticky="w", pady=8)
entry_water_hist = ttk.Entry(frame_input, width=30)
entry_water_hist.insert(0, "200, 220, 250")
entry_water_hist.grid(row=1, column=1, sticky="w", pady=8, padx=10)

# Input: จำนวนคน
ttk.Label(frame_input, text="จำนวนคนในบ้าน:").grid(row=2, column=0, sticky="w", pady=8)
entry_people = ttk.Entry(frame_input, width=15)
entry_people.insert(0, "4")
entry_people.grid(row=2, column=1, sticky="w", pady=8, padx=10)

# Input: ฤดูกาล
ttk.Label(frame_input, text="ฤดูกาล/สภาพอากาศ:").grid(row=3, column=0, sticky="w", pady=8)
combo_season = ttk.Combobox(frame_input, values=['ฤดูร้อน', 'ฤดูฝน', 'ฤดูหนาว'], state="readonly", width=25)
combo_season.current(0)
combo_season.grid(row=3, column=1, sticky="w", pady=8, padx=10)

# Input: พฤติกรรม
ttk.Label(frame_input, text="พฤติกรรมการใช้งาน:").grid(row=4, column=0, sticky="w", pady=8)
combo_behavior = ttk.Combobox(frame_input, values=['ใช้งานปกติ', 'ใช้งานเยอะ (เช่น Work from home)', 'เน้นประหยัดพิเศษ'], state="readonly", width=25)
combo_behavior.current(1)
combo_behavior.grid(row=4, column=1, sticky="w", pady=8, padx=10)

# ปุ่มคำนวณ
btn_calc = ttk.Button(root, text="🔍 ให้ AI วิเคราะห์", command=calculate_forecast, width=20)
btn_calc.pack(pady=20)

# ส่วนแสดงผลลัพธ์
frame_output = ttk.LabelFrame(root, text=" 📊 ผลการวิเคราะห์จาก AI ", padding=15)
frame_output.pack(fill="both", expand=True)

text_result = tk.Text(frame_output, font=("Consolas", 11), bg="#f4f7f6", wrap="word")
text_result.pack(fill="both", expand=True)
text_result.insert(tk.END, "รอการรับข้อมูล...\n(กรอกข้อมูลด้านบนแล้วกดปุ่ม 'ให้ AI วิเคราะห์')")

root.mainloop()
