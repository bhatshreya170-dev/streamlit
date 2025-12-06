import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import time
import os

# Set API Key for Demo (Must be before agents import)
os.environ["GEMINI_API_KEY"] = "AIzaSyAh9clwkeCKcRLMW7XGENRccErPKFZcM1g"

import simulation
import agents
import vector_db
from datetime import datetime

# --- CONFIGURATION ---
st.set_page_config(
    page_title="AI Supply Chain Guardian",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ... (CSS remains same - skipping for brevity in this replace block, can target specific sections)
# Actually, let's fix the imports separately since they are at the top, and get_filtered_batches separately.

# EDIT 1: Imports and API Key
# EDIT 2: get_filtered_batches logic

# Applying EDIT 1 now:
# I must match the exact block to replace it.
# The user's file starts with imports. I will replace the top block.

# --- CUSTOM CSS ---
def local_css():
    st.markdown("""
    <style>
        /* Main Background */
        .stApp {
            background-color: #f8f9fa;
        }
        
        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e9ecef;
        }
        
        /* Cards */
        .metric-card {
            background-color: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            text-align: center;
        }
        .metric-value {
            font-size: 24px;
            font-weight: bold;
            color: #2c3e50;
        }
        .metric-label {
            font-size: 14px;
            color: #7f8c8d;
        }
        
        /* Batch Card */
        .batch-card {
            background-color: white;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 10px;
            border-left: 5px solid #bdc3c7;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            transition: transform 0.2s;
        }
        .batch-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        
        /* Status Badges */
        .badge {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
            color: white;
        }
        .badge-ok { background-color: #2ecc71; }
        .badge-risk { background-color: #f39c12; }
        .badge-high-risk { background-color: #e74c3c; }
        .badge-sell { background-color: #27ae60; }
        .badge-markdown { background-color: #f1c40f; color: black; }
        .badge-dispose { background-color: #c0392b; }
        
        /* Chatbot */
        .chat-message {
            padding: 10px;
            border-radius: 10px;
            margin-bottom: 10px;
        }
        .chat-user {
            background-color: #e3f2fd;
            text-align: right;
        }
        .chat-bot {
            background-color: #f1f0f0;
            text-align: left;
        }
    </style>
    """, unsafe_allow_html=True)

local_css()

# --- SESSION STATE ---
if 'user' not in st.session_state:
    st.session_state.user = None
if 'role' not in st.session_state:
    st.session_state.role = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'analyzed_batches' not in st.session_state:
    st.session_state.analyzed_batches = {}

# --- AUTHENTICATION ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def check_login(username, password):
    conn = sqlite3.connect('supply_chain.db')
    c = conn.cursor()
    c.execute("SELECT role, full_name FROM users WHERE username=? AND password_hash=?", 
              (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user

def login_page():
    st.markdown("<h1 style='text-align: center;'>🛡️ AI Supply Chain Guardian</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #7f8c8d;'>Intelligent Perishable Goods Management</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            st.subheader("Login")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Sign In", use_container_width=True)
            
            if submit:
                user = check_login(username, password)
                if user:
                    st.session_state.user = user[1]
                    st.session_state.role = user[0]
                    st.rerun()
                else:
                    st.error("Invalid credentials")
        
        st.info("Demo Accounts: admin, collection_mgr, transport_mgr, dc_mgr, backroom_mgr, shelf_mgr (Password: [role]123)")

# --- DASHBOARD ---
# --- DASHBOARD ---
def get_filtered_batches(role):
    # Use the simulation's logic to get unique active batches
    batches = simulation.get_all_batches()
    df = pd.DataFrame(batches)
    
    if df.empty:
        return df

    # Deduplicate by batch_id if any exist (e.g. from multiple stage files)
    if 'batch_id' in df.columns:
        df = df.drop_duplicates(subset=['batch_id'])
        
    if role == 'admin':
        return df
    
    # Role mapping
    role_map = {
        'collection_mgr': 'Collection',
        'transport_mgr': 'Transport',
        'dc_mgr': 'DC',
        'backroom_mgr': 'Backroom',
        'shelf_mgr': 'Shelf'
    }
    
    target_stage = role_map.get(role)
    if target_stage:
        return df[df['stage'] == target_stage]
    
    return pd.DataFrame()

def analyze_batch(batch_id):
    # Simulate API call to agents
    # In Streamlit we call Python directly
    # Re-using logic from app.py/analyze_batch would be best, but for now let's mock or call simulation
    # We need to find the batch object first
    data = simulation.load_data()
    target_batch = None
    for stage in ['collection', 'transport', 'dc', 'backroom', 'fulfillment']:
        batches_df = data.get(stage, [])
        if isinstance(batches_df, pd.DataFrame):
            batches = batches_df.to_dict('records')
        else:
            batches = batches_df
            
        for b in batches:
            if b['Batch_ID'] == batch_id:
                target_batch = b
                break
        if target_batch: break
    
    if not target_batch: return None
    
    # Run Agents
    results = simulation.run_analysis(target_batch)
    return results

def dashboard_page():
    # Sidebar
    with st.sidebar:
        st.title(f"👤 {st.session_state.user}")
        st.caption(f"Role: {st.session_state.role.upper()}")
        if st.button("Logout"):
            st.session_state.user = None
            st.session_state.role = None
            st.rerun()
            
        st.divider()
        st.subheader("💬 AI Assistant")
        
        # Chat Interface
        messages = st.container(height=300)
        if prompt := st.chat_input("Ask about batches..."):
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            
            # Call RAG
            try:
                context_docs = vector_db.query_vector_db(prompt, role=st.session_state.role)
                context_text = "\n".join(context_docs)
                
                # Call LLM
                agent = agents.DecayPredictionAgent() # Reuse agent for model access
                full_prompt = f"Context:\n{context_text}\n\nUser: {prompt}\nAnswer:"
                response = agent.model.generate_content(full_prompt)
                answer = response.text
                
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {str(e)}"})
                
        # Display Chat
        for msg in st.session_state.chat_history:
            messages.chat_message(msg["role"]).write(msg["content"])

    # Main Content
    st.title("📊 Supply Chain Dashboard")
    
    df = get_filtered_batches(st.session_state.role)
    
    # KPIs
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Batches", len(df))
    c2.metric("Shelf Batches", len(df[df['stage'] == 'Shelf']) if not df.empty and 'stage' in df.columns else 0)
    
    avg_age = df['age_days'].mean() if not df.empty and 'age_days' in df.columns else 0
    c3.metric("Avg Age (Days)", f"{avg_age:.1f}")
    c4.metric("Active Alerts", "3") # Placeholder
    
    st.divider()
    
    # Batch List
    st.subheader("Active Batches")
    
    if df.empty:
        st.info("No active batches found for your role.")
        return

    for index, row in df.iterrows():
        with st.container():
            # Card-like layout
            col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 2, 1])
            
            with col1:
                st.markdown(f"**{row['batch_id']}**")
                st.caption(row['product_name'])
            
            with col2:
                st.markdown(f"📅 {row['age_days']:.1f} days old")
            
            with col3:
                st.markdown(f"📍 {row['stage']}")
            
            with col4:
                # Status Badge
                status = "PENDING"
                color = "gray"
                if row['batch_id'] in st.session_state.analyzed_batches:
                    res = st.session_state.analyzed_batches[row['batch_id']]
                    rec = res.get('decay_agent', {}).get('recommendation', 'PENDING')
                    if rec == 'SELL': color = 'green'
                    elif rec == 'MARKDOWN': color = 'orange'
                    elif rec == 'DISPOSE': color = 'red'
                    status = rec
                
                st.markdown(f":{color}[{status}]")
            
            with col5:
                if st.button("Analyze", key=row['batch_id']):
                    with st.spinner("AI Agents Analyzing..."):
                        results = analyze_batch(row['batch_id'])
                        st.session_state.analyzed_batches[row['batch_id']] = results
                        st.rerun()
            
            # Analysis Details (Expander)
            if row['batch_id'] in st.session_state.analyzed_batches:
                res = st.session_state.analyzed_batches[row['batch_id']]
                with st.expander("See AI Analysis Details", expanded=True):
                    ac1, ac2, ac3, ac4 = st.columns(4)
                    
                    with ac1:
                        st.markdown("### ⏱️ Decay")
                        rsl = res.get('decay_agent', {}).get('predicted_rsl_days', 0)
                        reason = res.get('decay_agent', {}).get('human_readable_reason', 'N/A')
                        st.info(f"RSL: {rsl:.1f} days")
                        st.caption(reason)
                        
                    with ac2:
                        st.markdown("### 💰 Pricing")
                        mk = res.get('markdown_agent', {}).get('markdown_percentage', 0)
                        strategy = res.get('markdown_agent', {}).get('human_readable_reason', 'N/A')
                        st.warning(f"Markdown: {mk}%")
                        st.caption(strategy)
                        
                    with ac3:
                        st.markdown("### 📦 Storage")
                        risk = res.get('storage_agent', {}).get('storage_risk_score', 0)
                        issues = res.get('storage_agent', {}).get('human_readable_reason', 'N/A')
                        st.error(f"Risk: {risk:.2f}")
                        st.caption(issues)
                        
                    with ac4:
                        st.markdown("### 🚚 Transport")
                        tr_risk = res.get('transport_agent', {}).get('physical_risk_score', 0)
                        st.success(f"Risk: {tr_risk:.2f}")
                        
            st.markdown("---")

# --- MAIN APP FLOW ---
if st.session_state.user:
    dashboard_page()
else:
    login_page()
