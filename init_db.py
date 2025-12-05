import sqlite3
import hashlib

def hash_password(password):
    """Simple password hashing using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def init_database():
    conn = sqlite3.connect('supply_chain.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            full_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Seed initial users
    users = [
        ('admin', 'admin123', 'admin', 'System Administrator'),
        ('collection_mgr', 'collection123', 'collection', 'Collection Manager'),
        ('transport_mgr', 'transport123', 'transport', 'Transport Manager'),
        ('dc_mgr', 'dc123', 'dc', 'DC Manager'),
        ('backroom_mgr', 'backroom123', 'backroom', 'Backroom Manager'),
        ('shelf_mgr', 'shelf123', 'shelf', 'Shelf Manager'),
    ]
    
    for username, password, role, full_name in users:
        try:
            cursor.execute('''
                INSERT INTO users (username, password_hash, role, full_name)
                VALUES (?, ?, ?, ?)
            ''', (username, hash_password(password), role, full_name))
            print(f"✓ Created user: {username} (Role: {role})")
        except sqlite3.IntegrityError:
            print(f"⚠ User {username} already exists")
    
    conn.commit()
    conn.close()
    print("\n✅ Database initialized successfully!")
    print("\n📋 Login Credentials:")
    print("=" * 50)
    print("Admin:")
    print("  Username: admin | Password: admin123")
    print("\nStage Managers:")
    print("  Username: collection_mgr | Password: collection123")
    print("  Username: transport_mgr  | Password: transport123")
    print("  Username: dc_mgr         | Password: dc123")
    print("  Username: backroom_mgr   | Password: backroom123")
    print("  Username: shelf_mgr      | Password: shelf123")
    print("=" * 50)

if __name__ == "__main__":
    init_database()
