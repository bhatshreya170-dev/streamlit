# 🛡️ AI Supply Chain Guardian

**Multi-Agent Perishable Goods Decay Prediction & Dynamic Pricing System**

An intelligent supply chain management system that uses multiple AI agents to predict product decay, optimize pricing, and minimize waste for perishable goods across the entire supply chain.

---

## 🎯 Features

### **Multi-Agent AI System**
- **6 Specialized AI Agents** working together to analyze product quality and optimize pricing
- Real-time decay prediction using environmental data
- Dynamic markdown recommendations to maximize profit while minimizing waste
- Role-based access control for different supply chain stages

### **Interactive Dashboard**
- Real-time batch monitoring across supply chain stages
- Visual supply chain progress tracking
- One-click AI analysis for each batch
- Detailed agent reasoning and recommendations

### **Role-Based Authentication**
- **Admin**: Full access to all batches across all stages
- **Stage Managers**: Access only to batches in their specific stage
  - Collection Manager
  - Transport Manager
  - DC Manager
  - Backroom Manager
  - Shelf Manager

---

## 🤖 AI Agents

### 1. **📡 Sensor Interpretation Agent**
- Analyzes environmental data (temperature, humidity)
- Detects violations of storage constraints
- Calculates cumulative thermal stress
- **Output**: Risk status (OK/RISK) with thermal stress metrics

### 2. **🚚 Transport Risk Agent**
- Evaluates physical handling risks during transport
- Monitors vibration levels and door openings
- Assesses damage probability
- **Output**: Physical risk score (0.0-1.0) and damage probability

### 3. **📦 Storage Risk Agent**
- Analyzes DC and backroom storage conditions
- Monitors storage duration and temperature
- Identifies long dwell times
- **Output**: Storage risk score (0.0-1.0) with issue identification

### 4. **⏱️ Decay Prediction Agent**
- Synthesizes all risk factors to predict spoilage
- Calculates Remaining Shelf Life (RSL) using multiplicative risk compounding
- Provides actionable recommendations
- **Output**: RSL (days), decay probability, recommendation (SELL/MARKDOWN/DISPOSE)

### 5. **💰 Markdown Optimization Agent**
- Determines optimal discount percentage
- Balances profit maximization with waste reduction
- Follows strict pricing rules based on RSL
- **Output**: Markdown percentage (0-70%) with pricing strategy

### 6. **📊 Seasonal Demand Forecast Agent**
- Predicts demand trends for the next 28 days
- Considers seasonality patterns
- **Output**: Forecast quantity and trend (STABLE/INCREASING/DECREASING)

### 7. **💬 RAG Chatbot Assistant**
- **Architecture**: Hybrid Retrieval-Augmented Generation (RAG)
- **Vector DB**: ChromaDB (Stores system rules, documentation, and active batch data)
- **Model**: Gemini 1.5 Flash
- **Functionality**:
  - Answers questions based on *real-time* supply chain data
  - Role-aware: Filters answers based on user's access level
  - Provides instant counts and status summaries

---

## 📦 Product Categories & Data

### **31 SKUs Across 5 Categories**

#### **Fruits** (7 SKUs)
- Strawberries, Bananas, Blueberries, Apples, Grapes, Oranges, Mangoes
- Shelf life: 7-30 days
- Temperature: 0-15°C (varies by product)

#### **Vegetables** (7 SKUs)
- Spinach, Lettuce, Broccoli, Tomatoes, Carrots, Bell Peppers, Mushrooms
- Shelf life: 5-21 days
- Temperature: 0-13°C

#### **Dairy** (6 SKUs)
- Fresh Milk, Yogurt, Cheddar Cheese, Butter, Cream, Cottage Cheese
- Shelf life: 10-90 days
- Temperature: 1-6°C (strict cold chain)

#### **Fresh Meat** (5 SKUs)
- Chicken Breast, Chicken Wings, Pork Chops, Lamb Chops, Turkey Breast
- Shelf life: 4-5 days
- Temperature: 0-4°C (high risk)

#### **Fish & Seafood** (5 SKUs)
- Salmon, Tuna, Shrimp, Cod, Mussels
- Shelf life: 2-3 days
- Temperature: 0-4°C (highest risk)

### **Supply Chain Stages**
1. **Collection Center** - Initial harvest/collection
2. **Transport** - Movement to distribution center
3. **DC Storage** - Distribution center warehousing
4. **Backroom** - Store backroom storage
5. **Shelf** - Retail shelf display
6. **Sold** - Customer purchase (not analyzed)

---

## 👥 User Personas

### **Admin**
- **Access**: All batches across all stages
- **Use Case**: Overall supply chain monitoring, system-wide analytics
- **Login**: `admin` / `admin123`

### **Collection Manager**
- **Access**: Batches in Collection stage only
- **Use Case**: Monitor harvest quality, initial temperature compliance
- **Login**: `collection_mgr` / `collection123`

### **Transport Manager**
- **Access**: Batches in Transport stage only
- **Use Case**: Monitor transit conditions, vibration, temperature during shipping
- **Login**: `transport_mgr` / `transport123`

### **DC Manager**
- **Access**: Batches in DC stage only
- **Use Case**: Warehouse storage monitoring, zone temperature management
- **Login**: `dc_mgr` / `dc123`

### **Backroom Manager**
- **Access**: Batches in Backroom stage only
- **Use Case**: Store backroom inventory, dwell time optimization
- **Login**: `backroom_mgr` / `backroom123`

### **Shelf Manager**
- **Access**: Batches in Shelf stage only
- **Use Case**: Retail shelf monitoring, markdown decisions, customer-facing quality
- **Login**: `shelf_mgr` / `shelf123`

---

## 🚀 How to Run

### **Prerequisites**
- Python 3.8+
- Node.js 16+
- npm or yarn

### **1. Backend Setup**

```bash
# Navigate to project directory
cd your_folder

# Install Python dependencies
pip install flask flask-cors pandas google-generativeai

# Initialize database (creates SQLite DB with user accounts)
python init_db.py

# Generate synthetic dataset (50 batches across all stages)
python generate_synthetic_data.py

# Start Flask API server
python app.py
```

Backend will run on `http://localhost:5000`

### **2. Frontend Setup**

```bash
# Navigate to React app
cd sample-react

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will run on `http://localhost:5173`

### **3. Access the Application**

1. Open browser to `http://localhost:5173`
2. You'll see the login page
3. Click any demo account button (or enter credentials manually)
4. Click **"Start Live Analysis"** to run AI agents on all batches
5. Click any analyzed batch card to view detailed agent reasoning

---

## 📊 Demo Scenarios

The system includes pre-configured demo batches:

- **BATCH-0001** (Yogurt, Backroom): Fresh product → **SELL** at full price
- **BATCH-0002** (Salmon, Shelf): Moderate RSL (1.5 days) → **MARKDOWN** (15-25%)
- **BATCH-0003** (Shrimp, Shelf): Nearly expired (< 1 day RSL) → **DISPOSE**

---

## 🔧 Configuration

### **API Key**
Update the Gemini API key in `agents.py`:
```python
API_KEY = os.environ.get("GEMINI_API_KEY", "your-api-key-here")
```

### **Markdown Rules**
Adjust pricing rules in `agents.py` → `MarkdownOptimizationAgent`:
- RSL > 3 days: 0% markdown
- RSL 2-3 days: 10-20%
- RSL 1-2 days: 20-40%
- RSL < 1 day: 50-70%

### **User Accounts**
Add/modify users in `init_db.py` before running initialization.

---

## 📁 Project Structure

```
ai_friday/
├── app.py                      # Flask API server
├── simulation.py               # Core simulation logic
├── agents.py                   # AI agent implementations
├── init_db.py                  # Database initialization
├── generate_synthetic_data.py  # Dataset generation
├── supply_chain.db             # SQLite database
├── dataset/                    # CSV data files
│   ├── collection_center.csv
│   ├── transport.csv
│   ├── dc_storage.csv
│   ├── backroom.csv
│   └── ...
└── sample-react/               # React frontend
    ├── src/
    │   ├── components/
    │   │   ├── Dashboard.jsx
    │   │   ├── BatchCard.jsx
    │   │   ├── Login.jsx
    │   │   └── ...
    │   └── App.jsx
    └── package.json
```

---

## 🎓 Key Concepts

### **RSL Calculation**
Remaining Shelf Life is calculated using **multiplicative risk compounding**:

```
Base RSL = Shelf Life - Age
Final RSL = Base RSL × (1 - thermal_factor) × (1 - physical_factor) × (1 - storage_factor) × (1 - lastmile_factor)
```

This ensures risks compound realistically rather than adding up to unrealistic reductions.

### **Profit Protection**
The system is designed to **maximize profit** while minimizing waste:
- Conservative markdown recommendations
- Default to full price when uncertain
- Never exceed 70% discount
- Preserve brand value through strategic pricing

---

## 🛠️ Technologies Used

- **Backend**: Flask, Python, SQLite, Pandas
- **Frontend**: React, Vite, Vanilla CSS
- **AI**: Google Gemini 1.5 Flash
- **Authentication**: Session-based with role-based access control

---

## 📝 License

This project is for demonstration purposes.

---

## 🤝 Contributing

This is a demo project. For production use, consider:
- Implementing real sensor integrations
- Adding computer vision for visual quality assessment
- Integrating with existing ERP/WMS systems
- Deploying to cloud infrastructure
- Adding comprehensive testing

---

**Built with ❤️ for smarter supply chain management**
