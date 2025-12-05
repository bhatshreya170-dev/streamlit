from flask import Flask, jsonify, request, session
from flask_cors import CORS
import simulation
import sqlite3
import hashlib
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'  # Change this in production
CORS(app, supports_credentials=True, origins=['http://localhost:5173'])

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_db():
    conn = sqlite3.connect('supply_chain.db')
    conn.row_factory = sqlite3.Row
    return conn

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    user = cursor.execute(
        'SELECT * FROM users WHERE username = ? AND password_hash = ?',
        (username, hash_password(password))
    ).fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        session['full_name'] = user['full_name']
        
        return jsonify({
            "success": True,
            "user": {
                "username": user['username'],
                "role": user['role'],
                "full_name": user['full_name']
            }
        })
    else:
        return jsonify({"error": "Invalid credentials"}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"success": True})

@app.route('/api/me', methods=['GET'])
@login_required
def get_current_user():
    return jsonify({
        "username": session['username'],
        "role": session['role'],
        "full_name": session['full_name']
    })

@app.route('/api/batches', methods=['GET'])
@login_required
def get_batches():
    try:
        role = session['role']
        all_batches = simulation.get_all_batches()
        
        # Filter batches based on role
        if role == 'admin':
            # Admin sees all batches
            filtered_batches = all_batches
        else:
            # Stage managers see only their stage batches
            stage_mapping = {
                'collection': 'Collection',
                'transport': 'Transport',
                'dc': 'DC',
                'backroom': 'Backroom',
                'shelf': 'Shelf'
            }
            user_stage = stage_mapping.get(role)
            filtered_batches = [b for b in all_batches if b['stage'] == user_stage]
        
        return jsonify(filtered_batches)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze/<batch_id>', methods=['POST'])
@login_required
def analyze_batch_api(batch_id):
    try:
        result = simulation.analyze_batch(batch_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/chat', methods=['POST'])
@login_required
def chat():
    data = request.json
    query = data.get('query')
    role = session.get('role', 'admin') # Default to admin if not set (though login_required ensures it)
    
    if not query:
        return jsonify({"error": "Query required"}), 400
        
    try:
        # 1. Retrieve Context from Vector DB
        import vector_db
        context_docs = vector_db.query_vector_db(query, role=role)
        
        context_text = "\n\n".join(context_docs)
        
        if not context_text:
            context_text = "No specific data found for this query in your access scope."
            
        # --- ENHANCEMENT: Inject Real-Time System Stats ---
        # RAG is bad at counting, so we provide explicit counts in context
        try:
            import simulation
            import pandas as pd
            
            # Load master data to get current stages
            # We use collection_center.csv as the source of truth for Current_Stage
            df = pd.read_csv('dataset/collection_center.csv')
            stage_counts = df['Current_Stage'].value_counts().to_dict()
            
            # Calculate counts
            stats = []
            total_batches = len(df)
            
            # Define standard order
            stages = ['Collection', 'Transport', 'DC', 'Backroom', 'Shelf', 'Sold']
            
            for stage in stages:
                count = stage_counts.get(stage, 0)
                stats.append(f"- {stage}: {count} batches")
                
            stats_text = "\n".join(stats)
            
            system_summary = f"""
--- REAL-TIME SYSTEM STATISTICS ---
Total Batches: {total_batches}
Active Batches by Stage:
{stats_text}
-----------------------------------
"""
            # Prepend stats to context so LLM sees it first
            context_text = system_summary + "\n\n" + context_text
            
        except Exception as e:
            print(f"Stats Injection Error: {e}")
            
        # 2. Call LLM with Context
        # Instantiate a new agent to get access to the model
        from agents import DecayPredictionAgent
        agent = DecayPredictionAgent()
        model = agent.model 
        
        prompt = f"""
You are the AI Supply Chain Assistant. Answer the user's question based ONLY on the provided context.
You are speaking to a user with the role: {role.upper()}.
- If the user asks about data they don't have access to (based on context), politely explain you can't see that data.
- Be concise and helpful.

Context:
{context_text}

User Question: {query}

Answer:
"""
        response = model.generate_content(prompt)
        answer = response.text.strip()
        
        return jsonify({
            "answer": answer,
            "context_used": len(context_docs) > 0
        })
        
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
