import math
from datetime import datetime, timedelta


class SmartParkingSystem:

  def __init__(self, capacity=2):
    self.capacity = capacity
    # 1. Queue (List): 可用車位
    self.available_spots = [f"A-{i+1:02d}" for i in range(capacity)]
    # 2. Hash Table (Dict): 在場車輛 {車牌: {spot, entry_time, is_vip}}
    self.parked_cars = {}

    # === 【期末新增功能】 ===
    # 3. Queue (List): 客滿時的排隊等待名單
    self.wait_queue = []
    # 4. Stack (List): 歷史離場紀錄 (LIFO，最近離場的在最上面)
    self.history_stack = []
    self.total_revenue = 0

  # [7%] 偵測車牌入場 + [7%] 阻擋重複入場
  def park_vehicle(self, plate, is_vip=False):
    plate = plate.upper().strip()
    if plate in self.parked_cars:
      print(
          f"❌ [阻擋重複入場] 車牌 {plate} 已停在車位"
          f" {self.parked_cars[plate]['spot']}！"
      )
      return

    if not self.available_spots:
      if plate not in self.wait_queue:
        self.wait_queue.append(plate)
        print(
            f"⏳ [停車場已滿] 車牌 {plate} 已加入等待佇列 (目前排第"
            f" {len(self.wait_queue)} 位)"
        )
      else:
        print(f"⚠️ 車牌 {plate} 已經在等待佇列中。")
      return

    spot = self.available_spots.pop(0)
    self.parked_cars[plate] = {
        "spot": spot,
        "entry_time": datetime.now(),
        "is_vip": is_vip,
    }
    vip_tag = " (VIP 8折)" if is_vip else ""
    print(f"✅ [入場成功] 車牌 {plate}{vip_tag} -> 分配車位：{spot}")

  # [7%] 出場結算時間與金額
  def calculate_fee(self, total_minutes, is_vip):
    if total_minutes <= 15:
      return 0
    # 每日上限 200 元，每 30 分鐘 20 元
    days = int(total_minutes // (24 * 60))
    rem_minutes = total_minutes % (24 * 60)
    rem_fee = min(math.ceil(rem_minutes / 30) * 20, 200)
    fee = (days * 200) + rem_fee
    if is_vip:
      fee = int(fee * 0.8)
    return fee

  # [7%] 偵測車牌出場 + [7%] 阻擋不在場車牌出場
  def leave_vehicle(self, plate, demo_minutes=None):
    plate = plate.upper().strip()
    if plate not in self.parked_cars:
      print(f"❌ [阻擋異常出場] 找不到車牌 {plate} 的入場紀錄，禁止放行！")
      return

    car = self.parked_cars.pop(plate)
    spot = car["spot"]

    # 如果 demo 時有手動輸入分鐘數就用它，否則用真實系統時間
    if demo_minutes is not None:
      total_minutes = demo_minutes
    else:
      total_minutes = (datetime.now() - car["entry_time"]).total_seconds() / 60

    fee = self.calculate_fee(total_minutes, car["is_vip"])
    self.total_revenue += fee

    # 紀錄到歷史堆疊 (Stack)
    self.history_stack.append({
        "plate": plate,
        "spot": spot,
        "minutes": total_minutes,
        "fee": fee,
        "time": datetime.now().strftime("%H:%M:%S"),
    })

    print(f"🚗 [出場成功] 車牌 {plate} (原車位：{spot})")
    print(
        f"   ├─ 停放時間：{total_minutes:.1f} 分鐘 ({int(total_minutes//60)}小時"
        f" {int(total_minutes%60)}分)"
    )
    print(f"   └─ 應繳金額：NT$ {fee} {'(已享VIP 8折)' if car['is_vip'] else ''}")

    # 釋放車位：若有人在排隊，自動讓第一台車入場 (FIFO)
    self.available_spots.append(spot)
    self.available_spots.sort()
    if self.wait_queue:
      next_plate = self.wait_queue.pop(0)
      print(f"🔔 [自動叫號] 偵測到空位 {spot}，等待佇列中的 {next_plate} 自動入場！")
      self.park_vehicle(next_plate)

  # [其他功能] 顯示即時狀態與歷史紀錄
  def show_status(self):
    print(
        f"\n📊 【停車場狀態】 剩餘車位: {len(self.available_spots)}/{self.capacity}"
        f" | 累計營收: NT$ {self.total_revenue}"
    )
    print(f"   可用車位: {self.available_spots}")
    print(f"   等待佇列 (Queue): {self.wait_queue}")
    if self.parked_cars:
      print("   在場車輛 (Hash Table):")
      for p, info in self.parked_cars.items():
        print(
            f"     • {p} -> 車位 {info['spot']}"
            f" {'[VIP]' if info['is_vip'] else ''}"
        )

  def show_history(self):
    print("\n📜 【最近離場紀錄 (Stack - 由新到舊)】")
    if not self.history_stack:
      print("   目前無離場紀錄。")
    for record in reversed(self.history_stack):
      print(
          f"   • [{record['time']}] {record['plate']} | 停"
          f" {record['minutes']:.0f} 分 | 繳費 NT$ {record['fee']}"
      )


# ================= 互動式選單 (方便 Demo 錄影) =================
def main():
  # 預設設為 2 個車位，方便 Demo 時展示「客滿排隊」功能
  system = SmartParkingSystem(capacity=2)

  while True:
    print("\n==============================")
    print("  智慧停車場管理系統 (期末版)")
    print("==============================")
    print("1. 車輛入場 (偵測車牌 / 阻擋重複)")
    print("2. 車輛出場 (結算時間金額 / 阻擋不在場)")
    print("3. 查看停車場狀態與排隊佇列")
    print("4. 查看離場歷史紀錄 (Stack)")
    print("0. 離開系統")
    choice = input("請選擇功能 (0-4): ").strip()

    if choice == "1":
      plate = input("請輸入進場車牌 (例如 ABC-1234): ")
      vip = input("是否為 VIP 會員? (y/n): ").lower() == "y"
      system.park_vehicle(plate, is_vip=vip)
    elif choice == "2":
      plate = input("請輸入出場車牌: ")
      sim = input("直接按 Enter 用真實時間，或輸入測試分鐘數 (如 90): ").strip()
      demo_min = float(sim) if sim.isdigit() else None
      system.leave_vehicle(plate, demo_minutes=demo_min)
    elif choice == "3":
      system.show_status()
    elif choice == "4":
      system.show_history()
    elif choice == "0":
      print("系統已關閉。")
      break
    else:
      print("無效的選項，請重新輸入。")


if __name__ == "__main__":
  main()