import json
import os
import google.generativeai as genai
import time

# Configure Gemini
API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyBGj9RcKH-HOFhG3Ke6VMbhkae5T_ITg-w")
genai.configure(api_key=API_KEY)

class LLMAgent:
    def __init__(self, name):
        self.name = name
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def call_llm(self, prompt, mock_response=None):
        """
        Calls Gemini 1.5 Flash.
        Falls back to mock_response if API call fails (for robustness).
        """
        try:
            # Enforce JSON output in the prompt
            full_prompt = prompt + "\n\nIMPORTANT: Output ONLY valid JSON."
            
            response = self.model.generate_content(full_prompt)
            text = response.text.strip()
            
            # Clean up potential markdown code blocks
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            
            return json.loads(text.strip())
        except Exception as e:
            print(f"[{self.name}] API Error: {e}. Using mock response.")
            if mock_response:
                return mock_response
            return {"error": str(e)}

class SensorInterpretationAgent(LLMAgent):
    def __init__(self):
        super().__init__("SensorInterpretationAgent")

    def analyze(self, batch_id, product_name, constraints, stages):
        prompt = f"""
You are the Sensor Interpretation Agent. Analyze the environmental data for Batch {batch_id} ({product_name}).

Master Constraints:
- Min Temp: {constraints['min_temp']}°C, Max Temp: {constraints['max_temp']}°C

Data Stages:
1. Collection: Temp={stages['collection']['temp']}
2. Transport: AvgTemp={stages['transport']['avg_temp']}, MaxTemp={stages['transport']['max_temp']}
3. DC Storage: AvgTemp={stages['dc']['avg_temp']}, Duration={stages['dc']['duration']}h
4. Backroom: AvgTemp={stages['backroom']['avg_temp']}, Duration={stages['backroom']['duration']}h

Task:
Identify ANY excursions where temperature or humidity violated the constraints.
Calculate the "Cumulative Thermal Stress" (approx degree-hours above max).

Output JSON format:
{{
  "excursions": ["list of strings"],
  "cumulative_thermal_stress": float,
  "status": "OK" or "RISK",
  "human_readable_reason": "Brief explanation of the status and any actions needed."
}}
"""
        # Mock Fallback
        return self.call_llm(prompt, {
            "excursions": ["Mock Excursion"],
            "cumulative_thermal_stress": 10.0,
            "status": "RISK",
            "human_readable_reason": "Temperature spike detected during transport."
        })

class TransportRiskAgent(LLMAgent):
    def __init__(self):
        super().__init__("TransportRiskAgent")

    def analyze(self, batch_id, transport_data):
        prompt = f"""
You are the Transport Risk Agent. Analyze the logistics data for Batch {batch_id}.

Data:
- Vibration Index: {transport_data['vibration']} (Threshold: 0.5)
- Door Openings: {transport_data['door_openings']}

Task:
Assess the risk of physical damage.

Output JSON format:
{{
  "physical_risk_score": float (0.0 to 1.0),
  "risk_factors": ["list of strings"],
  "damage_probability": "LOW" or "MEDIUM" or "HIGH",
  "human_readable_reason": "Brief assessment of physical handling risks."
}}
"""
        return self.call_llm(prompt, {
            "physical_risk_score": 0.1,
            "risk_factors": [],
            "damage_probability": "LOW",
            "human_readable_reason": "Transport conditions were smooth with no significant vibration."
        })

class StorageRiskAgent(LLMAgent):
    def __init__(self):
        super().__init__("StorageRiskAgent")

    def analyze(self, dc_data, backroom_data):
        prompt = f"""
You are the Storage Risk Agent. Analyze storage conditions.
DC Zone: {dc_data['zone']}
Backroom Duration: {backroom_data['duration']}h

Output JSON format:
{{
  "storage_risk_score": float (0.0 to 1.0),
  "issues": ["list of strings"],
  "human_readable_reason": "Brief evaluation of storage conditions."
}}
"""
        return self.call_llm(prompt, {
            "storage_risk_score": 0.1,
            "issues": [],
            "human_readable_reason": "Storage duration and temperature are within limits."
        })

class FulfillmentEfficiencyAgent(LLMAgent):
    def __init__(self):
        super().__init__("FulfillmentEfficiencyAgent")

    def analyze(self, batch_id, fulfillment_data):
        prompt = f"""
You are the Fulfillment Efficiency Agent. Analyze warehouse operations for Batch {batch_id}.
Shipped Qty: {fulfillment_data['shipped_qty']}

Output JSON format:
{{
  "processing_delay_hours": float,
  "efficiency_status": "OPTIMAL" or "DELAYED",
  "human_readable_reason": "Brief comment on fulfillment speed."
}}
"""
        return self.call_llm(prompt, {
            "processing_delay_hours": 0.0,
            "efficiency_status": "OPTIMAL",
            "human_readable_reason": "Order processed and shipped on time."
        })

class LastMileDeliveryAgent(LLMAgent):
    def __init__(self):
        super().__init__("LastMileDeliveryAgent")

    def analyze(self, delivery_data, max_temp):
        prompt = f"""
You are the Last-Mile Delivery Agent.
Delivery Duration: {delivery_data['duration_hours']} hours
Delay: {delivery_data['delay_hours']} hours

Output JSON format:
{{
  "last_mile_risk": "LOW" or "MEDIUM" or "HIGH",
  "reason": "string",
  "human_readable_reason": "Brief explanation of delivery risk."
}}
"""
        return self.call_llm(prompt, {
            "last_mile_risk": "LOW",
            "reason": "On time",
            "human_readable_reason": "Delivery is on schedule."
        })

class DecayPredictionAgent(LLMAgent):
    def __init__(self):
        super().__init__("DecayPredictionAgent")

    def predict(self, product_name, shelf_life, age_days, risks):
        prompt = f"""
You are the Decay Prediction Agent. Synthesize all risks to predict spoilage.

Product: {product_name} (Shelf Life: {shelf_life} days)
Current Age: {age_days} days

Inputs:
- Sensor Stress: {risks['thermal_stress']} (degree-hours of thermal abuse)
- Physical Risk: {risks['physical_risk']} (0.0 to 1.0 scale)
- Storage Risk: {risks['storage_risk']} (0.0 to 1.0 scale)
- Last Mile Risk: {risks['last_mile_risk']} (LOW/MEDIUM/HIGH)

Task:
1. Calculate the Remaining Shelf Life (RSL) using a realistic decay model
2. Predict if the batch will decay soon
3. Provide a recommendation

RSL CALCULATION METHODOLOGY:
Step 1: Calculate Base RSL = Shelf Life - Age
Step 2: Apply risk reductions using MULTIPLICATIVE compounding (not additive):
   - Each risk reduces the remaining life by a percentage
   - Formula: RSL = Base RSL × (1 - thermal_factor) × (1 - physical_factor) × (1 - storage_factor) × (1 - lastmile_factor)
   
Risk Factor Guidelines:
- Thermal stress: If > 50 degree-hours, factor = 0.3; if 20-50, factor = 0.15; if < 20, factor = 0.05
- Physical risk: Use the score directly as factor (e.g., 0.38 risk = 0.38 factor means 38% reduction)
- Storage risk: Use the score directly as factor
- Last mile: LOW = 0.05, MEDIUM = 0.15, HIGH = 0.30

Example: Base RSL = 13.9 days, Physical = 0.38, others = 0.05
RSL = 13.9 × (1 - 0.05) × (1 - 0.38) × (1 - 0.05) × (1 - 0.05)
RSL = 13.9 × 0.95 × 0.62 × 0.95 × 0.95 = 7.4 days

CRITICAL BUSINESS RULES (MUST FOLLOW):
- If RSL > 3 days: Recommendation MUST be "SELL" (full price, no markdown)
- If RSL is 1-3 days AND risks are HIGH: Recommendation can be "MARKDOWN"
- If RSL < 1 day OR severe contamination: Recommendation is "DISPOSE"
- Be CONSERVATIVE: Only recommend markdown if there's clear evidence of accelerated decay
- Default to "SELL" when in doubt to protect profit margins

Output JSON format:
{{
  "decay_probability_today": float (0.0 to 1.0),
  "predicted_rsl_days": float,
  "recommendation": "SELL" or "DISPOSE" or "MARKDOWN",
  "human_readable_reason": "Clear explanation showing: Base RSL calculation, each risk factor applied, final RSL, and why this recommendation was chosen."
}}
"""
        return self.call_llm(prompt, {
            "decay_probability_today": 0.1,
            "predicted_rsl_days": 5.0,
            "recommendation": "SELL",
            "human_readable_reason": "Product is fresh with no significant risks detected."
        })

class SeasonalDemandForecastAgent(LLMAgent):
    def __init__(self):
        super().__init__("SeasonalDemandForecastAgent")

    def forecast(self, product_name):
        prompt = f"""
Forecast demand for {product_name} for the next 28 days based on typical seasonality.
Output JSON format:
{{
  "forecast_next_28_days": int,
  "trend": "STABLE" or "INCREASING" or "DECREASING"
}}
"""
        return self.call_llm(prompt, {
            "forecast_next_28_days": 1000,
            "trend": "STABLE"
        })

class MarkdownOptimizationAgent(LLMAgent):
    def __init__(self):
        super().__init__("MarkdownOptimizationAgent")

    def optimize(self, product_name, current_price, rsl, demand):
        prompt = f"""
You are the Markdown Optimization Agent. Your goal is to MAXIMIZE PROFIT while minimizing waste.

Product: {product_name}
Price: ${current_price}
RSL: {rsl} days
Demand: {demand}

Task:
Determine the optimal markdown % to balance profit and waste reduction.

STRICT MARKDOWN RULES (MUST FOLLOW):
1. If RSL > 3 days: Markdown MUST be 0% (SELL at full price)
2. If RSL is 2-3 days: Markdown should be 15-25% (Clearance to avoid spoilage)
   - Even if demand is normal, apply at least 15% to accelerate sales.
   - Only skip markdown if demand is EXTREMELY high (> 2x normal).
3. If RSL is 1-2 days: Markdown should be 30-50% (Urgent clearance)
4. If RSL < 1 day: Markdown can be 50-70% (Last resort)
5. NEVER exceed 70% markdown.

PROFIT PROTECTION:
- For RSL > 3 days, protect margin (0% discount).
- For RSL < 3 days, PRIORITY SHIFTS TO WASTE REDUCTION. Better to sell at 20% off than lose 100% to spoilage.
- Do not be too conservative when RSL is low (under 3 days).

Output JSON format:
{{
  "markdown_percentage": int,
  "new_price": float,
  "reason": "string",
  "human_readable_reason": "Explanation of the pricing strategy and profit impact."
}}
"""
        return self.call_llm(prompt, {
            "markdown_percentage": 0,
            "new_price": current_price,
            "reason": "Healthy RSL",
            "human_readable_reason": "No discount needed as product has good shelf life."
        })
