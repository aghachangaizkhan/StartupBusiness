import json
import os
import hashlib
import time
from datetime import datetime

class RickshawHisaab:
    def __init__(self):
        self.app_name = "Rickshaw Hisaab (Fleet Manager)"
        self.data_file = "rickshaw_data_v5.json"
        self.audit_file = "audit_history.txt"
        
        self.data = self.load_data()
        self.partners_list = self.data.get("partners_list", ["Jazib Ali", "M. Abdullah Ch", "Agha Changaiz Khan"])
        self.vehicles = self.data.get("vehicles", {})
        self.profiles = self.data.get("profiles", self.initialize_profiles())
        self.users = self.data.get("users", self.initialize_users())
        
        self.current_user = None

    def clear_screen(self):
        """Clears the terminal screen for a clean, user-friendly UI."""
        os.system('cls' if os.name == 'nt' else 'clear')

    def initialize_profiles(self):
        profiles = {
            "Driver": {"name": "Not Set", "contact": "Not Set", "cnic_no": "Not Set"}
        }
        for partner in self.partners_list:
            profiles[partner] = {"name": partner, "contact": "Not Set", "role": "Partner/Owner"}
        return profiles

    def initialize_users(self):
        """Sets up default accounts with PIN 0000"""
        users = {
            "Driver": {"pin": "0000", "is_new": True, "role": "driver"}
        }
        for partner in self.partners_list:
            users[partner] = {"pin": "0000", "is_new": True, "role": "partner"}
        return users

    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as file:
                return json.load(file)
        return {"vehicles": {}, "profiles": {}, "partners_list": [], "users": {}}

    def save_data(self):
        self.data["vehicles"] = self.vehicles
        self.data["profiles"] = self.profiles
        self.data["partners_list"] = self.partners_list
        self.data["users"] = self.users
        with open(self.data_file, 'w') as file:
            json.dump(self.data, file, indent=4)

    def write_audit_log(self, log_message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        user_tag = f"[{self.current_user}]" if self.current_user else "[SYSTEM]"
        raw_string = f"[{timestamp}] {user_tag} {log_message}"
        signature = hashlib.md5(raw_string.encode()).hexdigest()[:8]
        
        with open(self.audit_file, 'a') as file:
            file.write(f"{raw_string} | Hash: {signature}\n")

    def login_screen(self):
        self.clear_screen()
        print("*"*45)
        print(f"🛺 WELCOME TO {self.app_name.upper()} 🛺")
        print("*"*45)
        print("\n--- Select User ---")
        
        user_list = list(self.users.keys())
        for i, user in enumerate(user_list, 1):
            print(f"{i}. {user}")
        print(f"{len(user_list) + 1}. Exit App")

        while True:
            try:
                choice = int(input("\nEnter your number: "))
                if choice == len(user_list) + 1:
                    return False
                if 1 <= choice <= len(user_list):
                    selected_user = user_list[choice - 1]
                    break
                print("Invalid selection.")
            except ValueError:
                print("Please enter a number.")

        # PIN Verification
        pin_attempts = 3
        while pin_attempts > 0:
            entered_pin = input(f"Enter 4-digit PIN for {selected_user}: ").strip()
            if entered_pin == self.users[selected_user]["pin"]:
                self.current_user = selected_user
                
                # Force PIN change on first login
                if self.users[selected_user].get("is_new", False):
                    self.change_pin()
                
                print(f"\n✅ Login successful! Welcome, {self.current_user}.")
                time.sleep(1.5)
                return True
            else:
                pin_attempts -= 1
                print(f"❌ Incorrect PIN. {pin_attempts} attempts remaining.")
        
        print("\nToo many failed attempts. Returning to menu.")
        time.sleep(2)
        return self.login_screen()

    def change_pin(self):
        print("\n⚠️ Security Alert: You are using the default PIN.")
        while True:
            new_pin = input("Enter a new 4-digit PIN: ").strip()
            if len(new_pin) == 4 and new_pin.isdigit():
                confirm_pin = input("Confirm new PIN: ").strip()
                if new_pin == confirm_pin:
                    self.users[self.current_user]["pin"] = new_pin
                    self.users[self.current_user]["is_new"] = False
                    self.save_data()
                    self.write_audit_log(f"User changed their PIN.")
                    print("✅ PIN successfully updated!")
                    time.sleep(1.5)
                    break
                else:
                    print("❌ PINs do not match. Try again.")
            else:
                print("❌ PIN must be exactly 4 numbers.")

    # --- (Vehicle & Logic methods remain the same, adding clear_screen() where helpful) ---
    def select_vehicle(self):
        if not self.vehicles:
            return self.add_vehicle()
        print("\n--- Select Vehicle ---")
        vids = list(self.vehicles.keys())
        for i, vid in enumerate(vids, 1): print(f"{i}. {vid}")
        print(f"{len(vids) + 1}. Add a New Vehicle")
        while True:
            try:
                c = int(input("Select: "))
                if 1 <= c <= len(vids): return vids[c - 1]
                elif c == len(vids) + 1: return self.add_vehicle()
            except ValueError: pass

    def add_vehicle(self):
        vid = input("Enter New Vehicle Reg (e.g., RIK-1234): ").strip().upper()
        if vid not in self.vehicles:
            self.vehicles[vid] = {"records": []}
            self.save_data()
            self.write_audit_log(f"NEW VEHICLE ADDED: {vid}")
        return vid

    def get_valid_date(self):
        while True:
            d = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
            if not d: return datetime.now().strftime("%Y-%m-%d")
            try:
                datetime.strptime(d, "%Y-%m-%d")
                return d
            except ValueError:
                print("❌ Use format YYYY-MM-DD.")

    def add_daily_record(self):
        self.clear_screen()
        print(f"--- 📝 Add Daily Record (User: {self.current_user}) ---")
        vid = self.select_vehicle()
        date = self.get_valid_date()

        try:
            rev = float(input("Gross revenue (Rs): "))
            fuel = float(input("Fuel cost (Rs): "))
            liters = float(input("Fuel consumed (Liters): "))
            dist = float(input("Distance driven (km): "))
            maint = float(input("Maintenance/Wear & Tear cost (Rs) [0 if none]: "))
        except ValueError:
            print("❌ Invalid input! Numbers only.")
            time.sleep(2)
            return

        net = rev - fuel
        driver_cut = net * 0.50
        pool = driver_cut - maint
        share = pool / len(self.partners_list)
        mileage = (dist / liters) if liters > 0 else 0

        record = {
            "date": date, "gross_revenue": rev, "fuel_cost": fuel,
            "fuel_liters": liters, "distance_km": dist, "mileage_km_per_liter": round(mileage, 2),
            "wear_and_tear_cost": maint, "driver_payout": driver_cut,
            "partners_pool_net": pool, "individual_shares": {p: round(share, 2) for p in self.partners_list}
        }

        self.vehicles[vid]["records"].append(record)
        self.vehicles[vid]["records"].sort(key=lambda x: x['date'])
        self.save_data()
        self.write_audit_log(f"ADDED RECORD | Veh: {vid} | Date: {date} | Gross: Rs{rev}")
        
        print("\n✅ Daily record saved securely!")
        input("\nPress Enter to return to menu...")

    def my_dashboard(self):
        """A personalized view for the currently logged-in partner."""
        self.clear_screen()
        print("="*40)
        print(f"👤 PERSONAL DASHBOARD: {self.current_user.upper()} 👤")
        print("="*40)
        
        total_earned = 0
        for vid, data in self.vehicles.items():
            records = data.get("records", [])
            vid_earned = 0
            for r in records:
                if self.current_user == "Driver":
                    vid_earned += r.get("driver_payout", 0)
                else:
                    vid_earned += r.get("individual_shares", {}).get(self.current_user, 0)
            
            if vid_earned > 0:
                print(f"Earnings from {vid}: Rs {vid_earned:,.2f}")
                total_earned += vid_earned

        print("-" * 40)
        print(f"💰 TOTAL LIFETIME EARNINGS: Rs {total_earned:,.2f}")
        print("="*40)
        input("\nPress Enter to return to menu...")

    def view_summary(self):
        self.clear_screen()
        print("--- 📈 Fleet Business Summary ---")
        if not self.vehicles:
            print("No data available.")
            time.sleep(2)
            return
            
        vid = self.select_vehicle()
        records = self.vehicles[vid].get("records", [])
        
        if not records:
            print(f"No records found for {vid}.")
            time.sleep(2)
            return

        print("\n" + "="*40)
        print(f"📈 FULL FLEET REPORT: {vid} 📈")
        print("="*40)
        print(f"Total Gross Revenue: Rs {sum(r['gross_revenue'] for r in records):,.2f}")
        print(f"Total Fuel Expenses: Rs {sum(r['fuel_cost'] for r in records):,.2f}")
        print(f"Total Wear & Tear:   Rs {sum(r['wear_and_tear_cost'] for r in records):,.2f}")
        print(f"Total Driver Payout: Rs {sum(r['driver_payout'] for r in records):,.2f}")
        print("-" * 40)
        print("💰 PARTNER SPLITS 💰")
        
        partner_totals = {}
        for r in records:
            for p_name, p_share in r['individual_shares'].items():
                partner_totals[p_name] = partner_totals.get(p_name, 0) + p_share
                
        for partner, total in partner_totals.items():
            print(f"  * {partner}: Rs {total:,.2f}")
        print("="*40)
        input("\nPress Enter to return to menu...")

    def view_audit_log(self):
        self.clear_screen()
        print("="*70)
        print("🔒 IMMUTABLE AUDIT HISTORY 🔒")
        print("="*70)
        if os.path.exists(self.audit_file):
            with open(self.audit_file, 'r') as file:
                print(file.read())
        else:
            print("No audit history exists yet.")
        print("="*70)
        input("\nPress Enter to return to menu...")

    def run(self):
        while True:
            if not self.current_user:
                if not self.login_screen():
                    print("Exiting. Goodbye!")
                    break

            self.clear_screen()
            print("*"*45)
            print(f"🛺 {self.app_name.upper()} 🛺")
            print(f"   Logged in as: {self.current_user}")
            print("*"*45)
            print("1. ➕ Add a New Daily Record")
            print("2. 👤 View My Personal Dashboard")
            print("3. 📈 View Full Fleet Summary")
            print("4. 🔒 View Audit Log")
            print("5. 🔑 Change My PIN")
            print("6. 🚪 Log Out")
            
            choice = input("\nSelect an option (1-6): ")
            
            if choice == '1': self.add_daily_record()
            elif choice == '2': self.my_dashboard()
            elif choice == '3': self.view_summary()
            elif choice == '4': self.view_audit_log()
            elif choice == '5': self.change_pin()
            elif choice == '6':
                self.current_user = None
                print("Logging out...")
                time.sleep(1)
            else:
                print("Invalid choice. Please enter 1-6.")
                time.sleep(1)

if __name__ == "__main__":
    app = RickshawHisaab()
    app.run()
