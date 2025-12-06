import pandas as pd
import os
from datetime import datetime
from agents import (
    SensorInterpretationAgent, TransportRiskAgent, StorageRiskAgent,
    FulfillmentEfficiencyAgent, LastMileDeliveryAgent, DecayPredictionAgent,
    SeasonalDemandForecastAgent, MarkdownOptimizationAgent
)

DATA_DIR = "dataset"

def load_csv(filename):
    path = os.path.join(DATA_DIR, filename)
    if os.path.exists(path):
        return pd.read_csv(path)
    return None

STAGES_ORDER = ["Collection", "Transport", "DC", "Backroom", "Shelf", "Sold"]

def get_stage_index(stage_name):
    try:
        return STAGES_ORDER.index(stage_name)
    except:
        return -1

# Global Data Cache
_DATA_CACHE = None

def load_data():
    global _DATA_CACHE
    if _DATA_CACHE is not None:
        return _DATA_CACHE
        
    print("Loading Data...")
    sku_df = load_csv("sku_master.csv")
    collection_df = load_csv("collection_center.csv")
    transport_df = load_csv("transport.csv")
    dc_df = load_csv("dc_storage.csv")
    backroom_df = load_csv("backroom.csv")
    fulfillment_df = load_csv("fulfillment.csv")
    last_mile_df = load_csv("last_mile.csv")
    
    # Simple SKU lookup
    sku_master = {}
    for _, row in sku_df.iterrows():
        sku_master[row['SKU_ID']] = {
            'name': row['Name'],
            'min_temp': row['Storage_Temp_Min'],
            'max_temp': row['Storage_Temp_Max'],
            'shelf_life': row['Shelf_Life_Days']
        }
        
    _DATA_CACHE = {
        'sku_master': sku_master,
        'collection': collection_df,
        'transport': transport_df,
        'dc': dc_df,
        'backroom': backroom_df,
        'fulfillment': fulfillment_df,
        'last_mile': last_mile_df
    }
    return _DATA_CACHE

def get_all_batches():
    data = load_data()
    batches = []
    # Return batches that are NOT sold yet (only active supply chain stages)
    # Look at more batches to ensure we get enough active ones
    for i, batch in data['collection'].head(50).iterrows():
        batch_id = batch['Batch_ID']
        sku_id = batch['SKU_ID']
        sku_info = data['sku_master'].get(sku_id, {})
        
        # Calculate age
        harvest_time = pd.to_datetime(batch['Harvest_Time'])
        age_days = (datetime.now() - harvest_time).days
        
        # Get current stage info
        current_stage = batch.get('Current_Stage', 'Unknown')
        current_stage_idx = get_stage_index(current_stage)
        
        # SKIP SOLD BATCHES - They're already purchased, no analysis needed
        if current_stage == "Sold":
            continue
        
        # Build stage progress (which stages are complete)
        stages_complete = STAGES_ORDER[:current_stage_idx] if current_stage_idx > 0 else []
        
        batches.append({
            'batch_id': batch_id,
            'product_name': sku_info.get('name', 'Unknown'),
            'stage': current_stage,
            'harvest_time': harvest_time.strftime('%Y-%m-%d'),
            'age_days': age_days,
            'initial_temp': batch.get('Initial_Temp', 'N/A'),
            'shelf_life': sku_info.get('shelf_life', 'N/A'),
            'stages_complete': stages_complete,
            'status': 'Ready'
        })
    
    # Return all active batches (should be 50 since we removed "Sold" from generation)
    return batches

def run_analysis(batch_input):
    data = load_data()
    
    batch_id = None
    if isinstance(batch_input, dict):
        batch_id = batch_input.get('Batch_ID')
    else:
        batch_id = batch_input
        
    # Find the batch row
    batch_row = data['collection'][data['collection']['Batch_ID'] == batch_id]
    if batch_row.empty:
        return {"error": "Batch not found"}
    batch = batch_row.iloc[0]
    
    sku_id = batch['SKU_ID']
    sku_info = data['sku_master'].get(sku_id, {})
    product_name = sku_info.get('name', 'Unknown')
    current_stage = batch.get('Current_Stage', 'Unknown')
    current_stage_idx = get_stage_index(current_stage)
    
    batch_result = {
        'batch_id': batch_id,
        'product_name': product_name,
        'stage': current_stage,
        'timestamp': datetime.now().isoformat()
    }

    # Gather Data
    t_row = data['transport'][data['transport']['Batch_ID'] == batch_id]
    t_data = t_row.iloc[0] if not t_row.empty else None
    
    dc_row = data['dc'][data['dc']['Batch_ID'] == batch_id]
    dc_data = dc_row.iloc[0] if not dc_row.empty else None
    
    br_row = data['backroom'][data['backroom']['Batch_ID'] == batch_id]
    br_data = br_row.iloc[0] if not br_row.empty else None

    ful_row = data['fulfillment'][data['fulfillment']['Batch_ID'] == batch_id]
    ful_data = ful_row.iloc[0] if not ful_row.empty else None

    lm_row = data['last_mile'][data['last_mile']['Batch_ID'] == batch_id]
    lm_data = lm_row.iloc[0] if not lm_row.empty else None

    # Initialize Agents
    sensor_agent = SensorInterpretationAgent()
    transport_agent = TransportRiskAgent()
    storage_agent = StorageRiskAgent()
    fulfillment_agent = FulfillmentEfficiencyAgent()
    last_mile_agent = LastMileDeliveryAgent()
    decay_agent = DecayPredictionAgent()
    demand_agent = SeasonalDemandForecastAgent()
    markdown_agent = MarkdownOptimizationAgent()

    # --- AGENT 1: Sensor Interpretation ---
    stages_data = {'collection': {'temp': batch['Initial_Temp']}}
    if t_data is not None: stages_data['transport'] = {'avg_temp': t_data['Avg_Temp'], 'max_temp': t_data['Max_Temp']}
    else: stages_data['transport'] = {'avg_temp': 0, 'max_temp': 0}
    
    if dc_data is not None: stages_data['dc'] = {'avg_temp': dc_data['Zone_Avg_Temp'], 'duration': 24}
    else: stages_data['dc'] = {'avg_temp': 0, 'duration': 0}

    if br_data is not None: stages_data['backroom'] = {'avg_temp': br_data['Backroom_Temp'], 'duration': br_data['Hours_In_Backroom']}
    else: stages_data['backroom'] = {'avg_temp': 0, 'duration': 0}

    sensor_res = sensor_agent.analyze(batch_id, product_name, sku_info, stages_data)
    batch_result['sensor_agent'] = sensor_res

    # --- AGENT 2: Transport Risk ---
    phys_risk = 0.0
    trans_res = {}
    if current_stage_idx >= get_stage_index("Transport"):
        if current_stage == "Transport":
            vib = t_data['Vibration_Index'] if t_data is not None else 0
            door = t_data['Door_Open_Count'] if t_data is not None else 0
            trans_res = transport_agent.analyze(batch_id, {
                'vibration': vib,
                'door_openings': door
            })
            phys_risk = trans_res['physical_risk_score']
        else:
            audit_risk = t_data.get('Audit_Transport_Risk', '') if t_data is not None else "Unknown"
            phys_risk = 0.5 if audit_risk == "High" else 0.1
            trans_res = {'physical_risk_score': phys_risk, 'human_readable_reason': f"Historical Audit: {audit_risk}"}
    else:
        trans_res = {'status': 'Not Reached'}
    batch_result['transport_agent'] = trans_res

    # --- AGENT 3: Storage Risk ---
    store_risk = 0.0
    storage_res = {}
    if current_stage_idx >= get_stage_index("Backroom"):
        if current_stage == "Backroom":
            duration = br_data['Hours_In_Backroom'] if br_data is not None else 0
            storage_res = storage_agent.analyze(
                {'zone': 'Unknown'},
                {'duration': duration}
            )
            store_risk = storage_res['storage_risk_score']
        else:
            audit_store = br_data.get('Audit_Storage_Risk', '') if br_data is not None else "Unknown"
            store_risk = 0.5 if audit_store == "High Risk" else 0.1
            storage_res = {'storage_risk_score': store_risk, 'human_readable_reason': f"Historical Audit: {audit_store}"}
    else:
        storage_res = {'status': 'Not Reached'}
    batch_result['storage_agent'] = storage_res

    # --- AGENT 4: Fulfillment ---
    ful_res = {}
    if current_stage_idx >= get_stage_index("Shelf"):
            audit_ful = ful_data.get('Audit_Fulfillment_Status', 'Optimal') if ful_data is not None else "Optimal"
            if pd.isna(audit_ful): audit_ful = "Optimal"
            ful_res = {'efficiency_status': audit_ful}
    else:
            ful_res = {'status': 'Not Reached'}
    batch_result['fulfillment_agent'] = ful_res

    # --- AGENT 5: Last Mile ---
    lm_risk = "LOW"
    lm_res = {}
    if current_stage_idx >= get_stage_index("Sold"):
        delay = lm_data['Delay_Hours'] if lm_data is not None else 0
        lm_res = last_mile_agent.analyze(
            {'duration_hours': 2, 'delay_hours': delay},
            sku_info.get('max_temp', 5)
        )
        lm_risk = lm_res['last_mile_risk']
    else:
        lm_res = {'status': 'Not Reached'}
    batch_result['last_mile_agent'] = lm_res

    # --- AGENT 6: Decay Prediction ---
    harvest_time = pd.to_datetime(batch['Harvest_Time'])
    current_time_sim = harvest_time
    if current_stage == "Collection": current_time_sim = harvest_time
    elif current_stage == "Transport" and t_data is not None: current_time_sim = pd.to_datetime(t_data['Transport_Start']) + pd.Timedelta(hours=12)
    elif current_stage == "DC" and dc_data is not None: current_time_sim = pd.to_datetime(dc_data['DC_Entry']) + pd.Timedelta(hours=12)
    elif current_stage == "Backroom" and br_data is not None: current_time_sim = pd.to_datetime(br_data['Backroom_Arrival']) + pd.Timedelta(hours=12)
    elif current_stage == "Shelf" and ful_data is not None: current_time_sim = pd.to_datetime(ful_data['Pick_Time'])
    elif current_stage == "Sold": current_time_sim = harvest_time + pd.Timedelta(days=sku_info['shelf_life'] - 1)

    age_days = (current_time_sim - harvest_time).days
    age_days = max(0.1, float(age_days))

    decay_res = decay_agent.predict(
        product_name, 
        sku_info['shelf_life'], 
        age_days,
        {
            'thermal_stress': sensor_res['cumulative_thermal_stress'],
            'physical_risk': phys_risk,
            'storage_risk': store_risk,
            'last_mile_risk': lm_risk
        }
    )
    batch_result['decay_agent'] = decay_res

    # --- AGENT 7: Demand ---
    demand_res = demand_agent.forecast(product_name)
    batch_result['demand_agent'] = demand_res
    
    # --- AGENT 8: Markdown ---
    markdown_res = {}
    if decay_res['recommendation'] == "DISPOSE":
        markdown_res = {'markdown_percentage': 0, 'human_readable_reason': 'No Markdown (Disposal Recommended)'}
    else:
        markdown_res = markdown_agent.optimize(
            product_name, 
            10.00, 
            decay_res['predicted_rsl_days'],
            demand_res['forecast_next_28_days']
        )
    batch_result['markdown_agent'] = markdown_res
    
    return batch_result

def run_simulation():
    # Legacy wrapper if needed, or just use get_all_batches + analyze_batch loop
    batches = get_all_batches()
    results = []
    for b in batches:
        results.append(analyze_batch(b['batch_id']))
    return results

if __name__ == "__main__":
    # Test
    print(run_simulation())
