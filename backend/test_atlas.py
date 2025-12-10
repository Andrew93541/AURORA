"""
Test MongoDB Atlas Connection
"""
from pymongo import MongoClient
import sys

# Connection string
MONGODB_URL = "mongodb+srv://aurora_user:aurora123@aurora-cluster.pvlqmn6.mongodb.net/?retryWrites=true&w=majority&appName=aurora-cluster"

print("="*50)
print("Testing MongoDB Atlas Connection")
print("="*50)

try:
    print("\n1. Connecting to MongoDB Atlas...")
    client = MongoClient(MONGODB_URL, serverSelectionTimeoutMS=5000)
    
    print("2. Pinging server...")
    result = client.admin.command('ping')
    
    print("3. Getting server info...")
    server_info = client.server_info()
    
    print("\n" + "="*50)
    print("✓ SUCCESS! Connected to MongoDB Atlas")
    print("="*50)
    print(f"✓ Server version: {server_info['version']}")
    print(f"✓ Cluster: aurora-cluster.pvlqmn6.mongodb.net")
    print(f"✓ Connection: Active")
    print("="*50)
    
    # List databases
    print("\nAvailable databases:")
    for db_name in client.list_database_names():
        print(f"  - {db_name}")
    
    # Test aurora database
    db = client['aurora']
    print(f"\n✓ Aurora database ready")
    print(f"  Collections: {db.list_collection_names() or 'None (will be created on first use)'}")
    
    client.close()
    print("\n✓ Connection test completed successfully!")
    sys.exit(0)
    
except Exception as e:
    print("\n" + "="*50)
    print("✗ CONNECTION FAILED")
    print("="*50)
    print(f"Error: {e}")
    print("\nPlease check:")
    print("1. Username and password are correct")
    print("2. IP address is whitelisted (0.0.0.0/0)")
    print("3. Cluster is running")
    print("="*50)
    sys.exit(1)
