import pandas as pd
import os
import random
from datetime import datetime, timedelta
import numpy as np

DATA_DIR = "dataset"

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# --- 1. SKU MASTER DATA (Comprehensive Realistic Catalog) ---
SKUS = [
    # === FRUITS (Temperature Sensitive) ===
    {"id": "SKU-1001", "name": "Strawberries", "cat": "Fruit", "life": 7, "min_t": 0, "max_t": 4, "price": 5.0},
    {"id": "SKU-1002", "name": "Bananas", "cat": "Fruit", "life": 10, "min_t": 13, "max_t": 15, "price": 2.0},  # Chill injury below 13°C
    {"id": "SKU-1003", "name": "Blueberries", "cat": "Fruit", "life": 10, "min_t": 0, "max_t": 4, "price": 6.0},
    {"id": "SKU-1004", "name": "Apples", "cat": "Fruit", "life": 30, "min_t": 0, "max_t": 4, "price": 3.0},
    {"id": "SKU-1005", "name": "Grapes", "cat": "Fruit", "life": 14, "min_t": 0, "max_t": 2, "price": 4.5},
    {"id": "SKU-1006", "name": "Oranges", "cat": "Fruit", "life": 21, "min_t": 3, "max_t": 8, "price": 2.5},
    {"id": "SKU-1007", "name": "Mangoes", "cat": "Fruit", "life": 7, "min_t": 10, "max_t": 13, "price": 4.0},
    
    # === VEGETABLES (Very Short Shelf Life) ===
    {"id": "SKU-2001", "name": "Spinach", "cat": "Veg", "life": 5, "min_t": 0, "max_t": 2, "price": 3.0},
    {"id": "SKU-2002", "name": "Lettuce", "cat": "Veg", "life": 7, "min_t": 0, "max_t": 2, "price": 2.5},
    {"id": "SKU-2003", "name": "Broccoli", "cat": "Veg", "life": 10, "min_t": 0, "max_t": 2, "price": 3.5},
    {"id": "SKU-2004", "name": "Tomatoes", "cat": "Veg", "life": 7, "min_t": 10, "max_t": 13, "price": 2.0},  # Chill injury below 10°C
    {"id": "SKU-2005", "name": "Carrots", "cat": "Veg", "life": 21, "min_t": 0, "max_t": 4, "price": 1.5},
    {"id": "SKU-2006", "name": "Bell Peppers", "cat": "Veg", "life": 10, "min_t": 7, "max_t": 10, "price": 3.0},
    {"id": "SKU-2007", "name": "Mushrooms", "cat": "Veg", "life": 5, "min_t": 0, "max_t": 4, "price": 5.0},
    
    # === DAIRY (Strict Cold Chain Required) ===
    {"id": "SKU-3001", "name": "Fresh Milk", "cat": "Dairy", "life": 10, "min_t": 1, "max_t": 4, "price": 4.0},
    {"id": "SKU-3002", "name": "Yogurt", "cat": "Dairy", "life": 21, "min_t": 2, "max_t": 6, "price": 1.5},
    {"id": "SKU-3003", "name": "Cheddar Cheese", "cat": "Dairy", "life": 60, "min_t": 2, "max_t": 6, "price": 8.0},
    {"id": "SKU-3004", "name": "Butter", "cat": "Dairy", "life": 90, "min_t": 2, "max_t": 6, "price": 5.0},
    {"id": "SKU-3005", "name": "Cream", "cat": "Dairy", "life": 14, "min_t": 1, "max_t": 4, "price": 3.5},
    {"id": "SKU-3006", "name": "Cottage Cheese", "cat": "Dairy", "life": 14, "min_t": 2, "max_t": 6, "price": 4.0},
    
    # === FRESH MEAT (High Risk, Very Short Life) ===
    {"id": "SKU-4001", "name": "Chicken Breast", "cat": "Meat", "life": 5, "min_t": 0, "max_t": 4, "price": 8.0},
    {"id": "SKU-4002", "name": "Chicken Wings", "cat": "Meat", "life": 4, "min_t": 0, "max_t": 4, "price": 7.0},
    {"id": "SKU-4003", "name": "Pork Chops", "cat": "Meat", "life": 5, "min_t": 0, "max_t": 4, "price": 9.0},
    {"id": "SKU-4004", "name": "Lamb Chops", "cat": "Meat", "life": 5, "min_t": 0, "max_t": 4, "price": 15.0},
    {"id": "SKU-4005", "name": "Turkey Breast", "cat": "Meat", "life": 5, "min_t": 0, "max_t": 4, "price": 12.0},
    
    # === FISH & SEAFOOD (Extremely Short Life, Highest Risk) ===
    {"id": "SKU-5001", "name": "Salmon Fillet", "cat": "Fish", "life": 3, "min_t": 0, "max_t": 2, "price": 15.0},
    {"id": "SKU-5002", "name": "Tuna Steak", "cat": "Fish", "life": 3, "min_t": 0, "max_t": 2, "price": 18.0},
    {"id": "SKU-5003", "name": "Shrimp", "cat": "Seafood", "life": 2, "min_t": 0, "max_t": 2, "price": 20.0},
    {"id": "SKU-5004", "name": "Cod Fillet", "cat": "Fish", "life": 3, "min_t": 0, "max_t": 2, "price": 12.0},
    {"id": "SKU-5005", "name": "Mussels", "cat": "Seafood", "life": 2, "min_t": 0, "max_t": 4, "price": 10.0},
]

STAGES = ["Collection", "Transport", "DC", "Backroom", "Shelf", "Sold"]

def generate_synthetic_data():
    print("Generating Synthetic Data...")
    
    batches = []
    transport_data = []
    dc_data = []
    backroom_data = []
    fulfillment_data = []
    last_mile_data = []
    pos_data = []
    
    current_time = datetime.now()
    
    # Generate 50 Batches
    for i in range(1, 51):
        batch_id = f"BATCH-{i:04d}"
        sku = random.choice(SKUS)
        
        # Distribute across ACTIVE stages (not Sold - that's post-purchase)
        # Collection: 20%, Transport: 20%, DC: 20%, Backroom: 20%, Shelf: 20%
        stage_weights = ["Collection"] * 10 + ["Transport"] * 10 + ["DC"] * 10 + ["Backroom"] * 10 + ["Shelf"] * 10
        stage = random.choice(stage_weights)
        
        # Base Dates - Make Harvest Time realistic based on Stage and Shelf Life
        # If Salmon (3 days) is in Collection, Harvest must be < 1 day ago.
        # If in Shelf, it can be 2 days ago.
        
        life_factor = sku['life'] / 10.0 # Normalize roughly
        days_ago = 0
        if stage == "Collection": days_ago = random.uniform(0, 0.5 * life_factor)
        elif stage == "Transport": days_ago = random.uniform(0.5, 1.5 * life_factor)
        elif stage == "DC": days_ago = random.uniform(1.0, 3.0 * life_factor)
        elif stage == "Backroom": days_ago = random.uniform(2.0, 4.0 * life_factor)
        elif stage == "Shelf": days_ago = random.uniform(3.0, 6.0 * life_factor)
        elif stage == "Sold": days_ago = random.uniform(4.0, 8.0 * life_factor)
        
        # Cap days_ago at shelf_life - 1 for "Good" batches to ensure they aren't dead on arrival
        # But allow some to be old (for markdown testing)
        if i % 5 != 0: # 80% of batches should be within shelf life
             days_ago = min(days_ago, sku['life'] * 0.8)

        # DEMO SCENARIOS: Create specific batches for demonstration
        if i == 1:  # BATCH-0001: FRESH/SELL scenario (Yogurt)
            sku = next(s for s in SKUS if s['id'] == 'SKU-3002')  # Yogurt (21-day shelf life)
            stage = "Backroom"
            days_ago = 2.0  # 2 days old, plenty of shelf life remaining
        elif i == 2:  # BATCH-0002: MARKDOWN scenario
            # Use Salmon (3-day shelf life) for better markdown demo
            sku = next(s for s in SKUS if s['id'] == 'SKU-5001')  # Salmon (3 days)
            stage = "Shelf"  # At shelf stage
            days_ago = 1.5  # 1.5 days old, leaving ~1.5 days RSL -> should trigger markdown
        elif i == 3:  # BATCH-0003: DISPOSE scenario
            # Use Shrimp with very old age (nearly expired)
            sku = next(s for s in SKUS if s['id'] == 'SKU-5003')  # Shrimp (2 days)
            stage = "Shelf"
            days_ago = 1.8  # 1.8 days old, only 0.2 days left -> DISPOSE
        elif i == 4:  # BATCH-0004: FRESH/SELL scenario
            # Use dairy with good shelf life
            sku = next(s for s in SKUS if s['id'] == 'SKU-3002')  # Yogurt
            stage = "Transport"
            days_ago = 0.5  # Very fresh

        harvest_date = current_time - timedelta(days=days_ago)
        
        # --- 1. COLLECTION (All batches have this) ---
        col_temp = random.uniform(sku['min_t'], sku['max_t'])
        batches.append({
            "Batch_ID": batch_id,
            "SKU_ID": sku['id'],
            "Harvest_Time": harvest_date,
            "Initial_Temp": round(col_temp, 2),
            "Edge_Visual_Score": round(random.uniform(0.8, 1.0), 2),
            "Current_Stage": stage # Track where the batch is right now
        })
        
        # --- 2. TRANSPORT (If Stage >= Transport) ---
        if STAGES.index(stage) >= STAGES.index("Transport"):
            # Normal
            avg_t = random.uniform(sku['min_t'], sku['max_t'])
            max_t = avg_t + random.uniform(0, 1)
            vib = random.uniform(0, 0.3)
            
            # ANOMALY: Transport Risk Agent (High Vibration)
            # Skip anomalies for first 5 batches
            if i > 5 and i % 10 == 0: 
                vib = 0.95 
                print(f"  [Anomaly] {batch_id} ({sku['name']}): High Vibration")

            # ANOMALY: Sensor Agent (Temp Spike)
            if i > 5 and i % 12 == 0:
                max_t = sku['max_t'] + 10
                print(f"  [Anomaly] {batch_id} ({sku['name']}): Transport Temp Spike {max_t:.1f}C")

            # Simulate Past Agent Result if we are past this stage
            audit_risk = "Low"
            if vib > 0.5: audit_risk = "High"
            
            transport_data.append({
                "Batch_ID": batch_id,
                "Transport_Start": harvest_date + timedelta(hours=2),
                "Avg_Temp": round(avg_t, 2),
                "Max_Temp": round(max_t, 2),
                "Vibration_Index": round(vib, 2),
                "Door_Open_Count": random.randint(0, 5),
                "Audit_Transport_Risk": audit_risk if STAGES.index(stage) > STAGES.index("Transport") else ""
            })

        # --- 3. DC STORAGE (If Stage >= DC) ---
        if STAGES.index(stage) >= STAGES.index("DC"):
            dc_entry = harvest_date + timedelta(days=1)
            # For demo batches (1-4), use proper zone to avoid unknown zone penalty
            zone = "Cold-1" if i in [1, 2, 3, 4] else random.choice(["Cold-1", "Cold-2", "Unknown"])
            dc_data.append({
                "Batch_ID": batch_id,
                "DC_Entry": dc_entry,
                "Zone": zone,
                "Zone_Avg_Temp": round(random.uniform(sku['min_t'], sku['max_t']), 2)
            })

        # --- 4. BACKROOM (If Stage >= Backroom) ---
        if STAGES.index(stage) >= STAGES.index("Backroom"):
            br_arrival = harvest_date + timedelta(days=2)
            dwell = random.randint(4, 24)
            
            # ANOMALY: Storage Risk Agent (Long Dwell)
            if i % 15 == 0:
                dwell = 96 # 4 days
                print(f"  [Anomaly] {batch_id} ({sku['name']}): Long Backroom Dwell {dwell}h")
            
            # Simulate Past Agent Result
            audit_storage = "OK"
            if dwell > 48: audit_storage = "High Risk"

            backroom_data.append({
                "Batch_ID": batch_id,
                "Backroom_Arrival": br_arrival,
                "Backroom_Temp": round(random.uniform(sku['min_t'], sku['max_t']), 2),
                "Hours_In_Backroom": dwell,
                "Audit_Storage_Risk": audit_storage if STAGES.index(stage) > STAGES.index("Backroom") else ""
            })

        # --- 5. FULFILLMENT (If Stage >= Shelf) ---
        if STAGES.index(stage) >= STAGES.index("Shelf"):
            pick_time = harvest_date + timedelta(days=3)
            fulfillment_data.append({
                "Batch_ID": batch_id,
                "Pick_Time": pick_time,
                "Shipped_Qty": 100,
                "Audit_Fulfillment_Status": "Optimal" if STAGES.index(stage) > STAGES.index("Shelf") else ""
            })

        # --- 6. LAST MILE (If Stage >= Sold) ---
        if STAGES.index(stage) >= STAGES.index("Sold"):
            delay = 0
            # ANOMALY: Last Mile Agent (Delay)
            if i % 8 == 0:
                delay = 6
                print(f"  [Anomaly] {batch_id} ({sku['name']}): Last Mile Delay {delay}h")
            
            audit_lm = "On Time"
            if delay > 4: audit_lm = "Delayed"

            last_mile_data.append({
                "Batch_ID": batch_id,
                "Delay_Hours": delay,
                "Audit_Last_Mile_Risk": audit_lm
            })
            
            # POS Data (Sales)
            pos_data.append({
                "Batch_ID": batch_id,
                "SKU_ID": sku['id'],
                "Qty_Sold": random.randint(1, 10),
                "Price": sku['price']
            })

    # Save to CSVs - Ensure all files have headers even if empty
    pd.DataFrame(batches).to_csv(os.path.join(DATA_DIR, "collection_center.csv"), index=False)
    pd.DataFrame(transport_data).to_csv(os.path.join(DATA_DIR, "transport.csv"), index=False)
    pd.DataFrame(dc_data).to_csv(os.path.join(DATA_DIR, "dc_storage.csv"), index=False)
    pd.DataFrame(backroom_data).to_csv(os.path.join(DATA_DIR, "backroom.csv"), index=False)
    pd.DataFrame(fulfillment_data).to_csv(os.path.join(DATA_DIR, "fulfillment.csv"), index=False)
    
    # Last Mile and POS might be empty if no batches are "Sold" - create with headers
    if last_mile_data:
        pd.DataFrame(last_mile_data).to_csv(os.path.join(DATA_DIR, "last_mile.csv"), index=False)
    else:
        # Create empty CSV with proper headers
        pd.DataFrame(columns=["Batch_ID", "Delay_Hours", "Audit_Last_Mile_Risk"]).to_csv(os.path.join(DATA_DIR, "last_mile.csv"), index=False)
    
    if pos_data:
        pd.DataFrame(pos_data).to_csv(os.path.join(DATA_DIR, "pos.csv"), index=False)
    else:
        # Create empty CSV with proper headers
        pd.DataFrame(columns=["Batch_ID", "SKU_ID", "Qty_Sold", "Price"]).to_csv(os.path.join(DATA_DIR, "pos.csv"), index=False)
    
    # Save SKU Master
    sku_df = pd.DataFrame(SKUS)
    sku_df.rename(columns={"id": "SKU_ID", "name": "Name", "cat": "Category", "life": "Shelf_Life_Days", "min_t": "Storage_Temp_Min", "max_t": "Storage_Temp_Max"}, inplace=True)
    sku_df.to_csv(os.path.join(DATA_DIR, "sku_master.csv"), index=False)

    print("\nSuccessfully generated synthetic dataset with anomalies.")

if __name__ == "__main__":
    generate_synthetic_data()
