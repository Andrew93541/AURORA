"""
Update MongoDB Atlas connection string in .env file
"""
import os
from pathlib import Path

# Your Atlas connection string
ATLAS_CONNECTION = "mongodb+srv://aurora_user:aurora123@aurora-cluster.pvlqmn6.mongodb.net/?retryWrites=true&w=majority&appName=aurora-cluster"

# Path to .env file
env_file = Path(__file__).parent / ".env"

# Read current .env
if env_file.exists():
    with open(env_file, 'r') as f:
        lines = f.readlines()
else:
    lines = []

# Update MongoDB URL
new_lines = []
mongodb_updated = False

for line in lines:
    if line.startswith('MONGODB_URL='):
        new_lines.append(f'MONGODB_URL={ATLAS_CONNECTION}\n')
        mongodb_updated = True
        print(f"✓ Updated MONGODB_URL")
    else:
        new_lines.append(line)

# Add if not found
if not mongodb_updated:
    new_lines.append(f'MONGODB_URL={ATLAS_CONNECTION}\n')
    print(f"✓ Added MONGODB_URL")

# Ensure database name is set
if not any(line.startswith('MONGODB_DB_NAME=') for line in new_lines):
    new_lines.append('MONGODB_DB_NAME=aurora\n')
    print(f"✓ Added MONGODB_DB_NAME")

# Write back
with open(env_file, 'w') as f:
    f.writelines(new_lines)

print(f"\n✓ Configuration updated successfully!")
print(f"✓ MongoDB Atlas: aurora-cluster.pvlqmn6.mongodb.net")
print(f"✓ Database: aurora")
