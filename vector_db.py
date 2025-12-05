import chromadb
from chromadb.utils import embedding_functions
import os
import pandas as pd
import google.generativeai as genai
import json

# Initialize ChromaDB
# Using a persistent client so data is saved to disk
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Use Google Generative AI Embeddings
# This requires the GEMINI_API_KEY to be set
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    # Fallback to default sentence-transformers if no API key (for local dev without key)
    # But since we have the key in the environment, we'll try to use it or a compatible one.
    # For simplicity and reliability in this demo, let's use the default sentence-transformers
    # which comes with chromadb's default embedding function if not specified.
    # It downloads a small model locally.
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
else:
    # We can use Google's embedding model if we want, but chromadb's built-in is easier to setup quickly
    # Let's stick to the default for robustness unless requested otherwise.
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

collection = chroma_client.get_or_create_collection(
    name="supply_chain_knowledge",
    embedding_function=embedding_func
)

def ingest_documentation():
    """Ingests README.md and agents.py for system knowledge"""
    documents = []
    metadatas = []
    ids = []

    # 1. Ingest README.md (System Overview)
    try:
        with open("README.md", "r", encoding="utf-8") as f:
            readme_content = f.read()
            # Split by headers to make chunks more retrievable
            sections = readme_content.split("## ")
            for i, section in enumerate(sections):
                if not section.strip(): continue
                documents.append(f"## {section}")
                metadatas.append({"source": "README.md", "type": "documentation", "role_access": "all"})
                ids.append(f"readme_section_{i}")
    except Exception as e:
        print(f"Error reading README.md: {e}")

    # 2. Ingest agents.py (Business Rules)
    try:
        with open("agents.py", "r", encoding="utf-8") as f:
            agents_content = f.read()
            # Naive chunking by class definitions
            chunks = agents_content.split("class ")
            for i, chunk in enumerate(chunks):
                if not chunk.strip(): continue
                content = f"class {chunk}" if i > 0 else chunk # Add 'class' back
                documents.append(content[:2000]) # Limit chunk size
                metadatas.append({"source": "agents.py", "type": "code_logic", "role_access": "all"})
                ids.append(f"agents_code_{i}")
    except Exception as e:
        print(f"Error reading agents.py: {e}")

    if documents:
        collection.upsert(documents=documents, metadatas=metadatas, ids=ids)
        print(f"✅ Ingested {len(documents)} documentation chunks.")

def ingest_batch_data():
    """Ingests active batch data from CSVs"""
    documents = []
    metadatas = []
    ids = []

    # Map stages to roles for filtering
    stage_role_map = {
        "Collection": "collection",
        "Transport": "transport",
        "DC": "dc",
        "Backroom": "backroom",
        "Shelf": "shelf"
    }

    try:
        # Load all CSVs
        csv_files = {
            "collection": "dataset/collection_center.csv",
            "transport": "dataset/transport.csv",
            "dc": "dataset/dc_storage.csv",
            "backroom": "dataset/backroom.csv",
            "fulfillment": "dataset/fulfillment.csv" # Shelf/Fulfillment
        }
        
        # We need to join them to get a full view, but for RAG, individual records are fine.
        # Let's read the generated synthetic data directly if possible, or just the CSVs.
        # Reading CSVs is safer as they are the "db".
        
        # Read Collection (Base info)
        df_col = pd.read_csv(csv_files["collection"])
        
        for _, row in df_col.iterrows():
            batch_id = row['Batch_ID']
            stage = row['Current_Stage']
            
            # Create a text summary of the batch
            summary = f"Batch {batch_id}: SKU {row['SKU_ID']}, Harvested {row['Harvest_Time']}, Initial Temp {row['Initial_Temp']}C. Current Stage: {stage}."
            
            # Determine role access
            # Admin sees all. Stage managers see only their stage? 
            # Actually, usually managers need to see upstream info too, but let's stick to the strict rule:
            # "see the cards only for their stage batches" -> implies strict filtering.
            # But for RAG, maybe they can ask about "Where is batch X?"
            # Let's set 'role_access' to the stage name.
            
            role_access = stage_role_map.get(stage, "admin")
            
            documents.append(summary)
            metadatas.append({"source": "batch_data", "type": "batch_info", "batch_id": batch_id, "stage": stage, "role_access": role_access})
            ids.append(f"batch_{batch_id}")

    except Exception as e:
        print(f"Error ingesting batch data: {e}")

    if documents:
        collection.upsert(documents=documents, metadatas=metadatas, ids=ids)
        print(f"✅ Ingested {len(documents)} batch records.")

def query_vector_db(query, role="admin", n_results=5):
    """
    Query the vector DB with role-based filtering.
    """
    # 1. Query for relevant documents
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    
    # 2. Filter results based on role
    # Admin sees everything.
    # Managers see:
    #   - Documentation (role_access="all")
    #   - Batches in their stage (role_access=their_role)
    #   - Maybe generic info?
    
    filtered_docs = []
    
    if results['documents']:
        for i, doc in enumerate(results['documents'][0]):
            metadata = results['metadatas'][0][i]
            access = metadata.get('role_access', 'all')
            
            if role == 'admin':
                filtered_docs.append(doc)
            elif access == 'all':
                filtered_docs.append(doc)
            elif access.lower() == role.lower(): # Match specific stage role
                filtered_docs.append(doc)
            # We could allow seeing upstream data, but let's be strict for now as requested.
            
    return filtered_docs

if __name__ == "__main__":
    # Initial ingestion when run as script
    print("Initializing Vector DB...")
    ingest_documentation()
    ingest_batch_data()
    print("Vector DB Ready.")
