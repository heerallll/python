import json
import os
from datetime import datetime, timedelta
from typing import List, Dict

class SubscriptionTracker:
    def __init__(self, filename='subscriptions.json'):
        self.filename = filename
        self.subscriptions = self.load_data()
    
    def load_data(self) -> List[Dict]:
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                return json.load(f)
        return []
    
    def save_data(self):
        with open(self.filename, 'w') as f:
            json.dump(self.subscriptions, f, indent=2)
    
    def add_subscription(self, name: str, cost: float, billing_cycle: str, next_billing: str):
        sub = {
            'id': len(self.subscriptions) + 1,
            'name': name,
            'cost': cost,
            'billing_cycle': billing_cycle,
            'next_billing': next_billing,
            'active': True
        }
        self.subscriptions.append(sub)
        self.save_data()
        print(f"✓ Added subscription: {name}")
    
    def view_subscriptions(self):
        if not self.subscriptions:
            print("\nNo subscriptions found.")
            return
        
        active_subs = [s for s in self.subscriptions if s['active']]
        if not active_subs:
            print("\nNo active subscriptions.")
            return
        
        print("\n" + "="*70)
        print(f"{'ID':<5} {'Name':<20} {'Cost':<10} {'Cycle':<12} {'Next Billing'}")
        print("="*70)
        
        total_monthly = 0
        for sub in active_subs:
            cost_str = f"${sub['cost']:.2f}"
            print(f"{sub['id']:<5} {sub['name']:<20} {cost_str:<10} {sub['billing_cycle']:<12} {sub['next_billing']}")
            
            if sub['billing_cycle'].lower() == 'monthly':
                total_monthly += sub['cost']
            elif sub['billing_cycle'].lower() == 'yearly':
                total_monthly += sub['cost'] / 12
        
        print("="*70)
        print(f"Total monthly cost (estimated): ${total_monthly:.2f}")
        print(f"Total yearly cost (estimated): ${total_monthly * 12:.2f}\n")
    
    def cancel_subscription(self, sub_id: int):
        for sub in self.subscriptions:
            if sub['id'] == sub_id:
                sub['active'] = False
                self.save_data()
                print(f"✓ Cancelled subscription: {sub['name']}")
                return
        print(f"✗ Subscription with ID {sub_id} not found.")
    
    def upcoming_renewals(self, days: int = 7):
        today = datetime.now()
        upcoming = []
        
        for sub in self.subscriptions:
            if not sub['active']:
                continue
            try:
                next_date = datetime.strptime(sub['next_billing'], '%Y-%m-%d')
                days_until = (next_date - today).days
                if 0 <= days_until <= days:
                    upcoming.append((sub, days_until))
            except ValueError:
                continue
        
        if not upcoming:
            print(f"\nNo renewals in the next {days} days.")
            return
        
        upcoming.sort(key=lambda x: x[1])
        print(f"\n{'='*60}")
        print(f"Upcoming renewals (next {days} days):")
        print(f"{'='*60}")
        for sub, days_left in upcoming:
            print(f"{sub['name']:<20} ${sub['cost']:<8.2f} in {days_left} day(s) ({sub['next_billing']})")
        print()

def main():
    tracker = SubscriptionTracker()
    
    while True:
        print("\n--- Subscription Tracker ---")
        print("1. Add subscription")
        print("2. View all subscriptions")
        print("3. Cancel subscription")
        print("4. View upcoming renewals")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            name = input("Subscription name: ").strip()
            try:
                cost = float(input("Cost: $").strip())
            except ValueError:
                print("Invalid cost. Please enter a number.")
                continue
            
            billing_cycle = input("Billing cycle (monthly/yearly): ").strip()
            next_billing = input("Next billing date (YYYY-MM-DD): ").strip()
            
            tracker.add_subscription(name, cost, billing_cycle, next_billing)
        
        elif choice == '2':
            tracker.view_subscriptions()
        
        elif choice == '3':
            tracker.view_subscriptions()
            try:
                sub_id = int(input("Enter subscription ID to cancel: ").strip())
                tracker.cancel_subscription(sub_id)
            except ValueError:
                print("Invalid ID.")
        
        elif choice == '4':
            try:
                days = int(input("Show renewals within how many days? (default 7): ").strip() or "7")
                tracker.upcoming_renewals(days)
            except ValueError:
                tracker.upcoming_renewals(7)
        
        elif choice == '5':
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
