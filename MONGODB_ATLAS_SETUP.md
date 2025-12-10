# MongoDB Atlas Setup Guide for AURORA

## Why Atlas?
- ✅ **Free tier** (512MB storage)
- ✅ **No local installation** needed
- ✅ **Cloud-based** - accessible anywhere
- ✅ **Easy setup** - 5 minutes
- ✅ **Automatic backups**

---

## Step-by-Step Setup

### 1. Create MongoDB Atlas Account

1. Go to: https://www.mongodb.com/cloud/atlas/register
2. Sign up with:
   - Email
   - Google account
   - GitHub account

### 2. Create a Free Cluster

1. After login, click **"Build a Database"**
2. Choose **"M0 FREE"** tier
3. Select:
   - **Provider**: AWS (or any)
   - **Region**: Closest to you (e.g., Mumbai for India)
   - **Cluster Name**: `aurora-cluster` (or any name)
4. Click **"Create"**

Wait 1-3 minutes for cluster creation.

### 3. Create Database User

1. Click **"Database Access"** (left sidebar)
2. Click **"Add New Database User"**
3. Choose **"Password"** authentication
4. Set:
   - **Username**: `aurora_user`
   - **Password**: Generate a strong password (save it!)
5. **Database User Privileges**: Select **"Read and write to any database"**
6. Click **"Add User"**

**IMPORTANT**: Save your password! You'll need it.

### 4. Whitelist Your IP Address

1. Click **"Network Access"** (left sidebar)
2. Click **"Add IP Address"**
3. Choose **"Allow Access from Anywhere"** (for development)
   - This adds `0.0.0.0/0`
4. Click **"Confirm"**

**Note**: For production, use specific IP addresses.

### 5. Get Connection String

1. Click **"Database"** (left sidebar)
2. Click **"Connect"** on your cluster
3. Choose **"Connect your application"**
4. Select:
   - **Driver**: Python
   - **Version**: 3.12 or later
5. **Copy the connection string**

It looks like:
```
mongodb+srv://aurora_user:<password>@aurora-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority
```

### 6. Update AURORA Configuration

1. Open `backend\.env` file
2. Replace the MongoDB URL:

```env
# OLD (local MongoDB)
MONGODB_URL=mongodb://localhost:27017

# NEW (MongoDB Atlas)
MONGODB_URL=mongodb+srv://aurora_user:YOUR_PASSWORD@aurora-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority

# Database name
MONGODB_DB_NAME=aurora
```

**Replace**:
- `YOUR_PASSWORD` with your actual password
- `aurora-cluster.xxxxx` with your actual cluster address

---

## Quick Configuration Script

I'll help you update the `.env` file. Just provide:
1. Your Atlas connection string
2. Your password

---

## Verify Connection

After updating `.env`, test the connection:

```powershell
cd backend
.\venv\Scripts\activate
python -c "from pymongo import MongoClient; client = MongoClient('YOUR_CONNECTION_STRING'); client.admin.command('ping'); print('✓ Connected to MongoDB Atlas!')"
```

---

## What's Next?

Once Atlas is configured:

1. ✅ Connection string in `.env`
2. ✅ Run tests: `python test_components.py`
3. ✅ Start backend: `python -m app.main`
4. ✅ Test API: http://localhost:8000

---

## Troubleshooting

### "Authentication failed"
- Check username and password in connection string
- Verify user was created in Database Access

### "IP not whitelisted"
- Go to Network Access
- Add `0.0.0.0/0` for development

### "Connection timeout"
- Check internet connection
- Verify cluster is running (should be green)

---

## Free Tier Limits

- **Storage**: 512 MB
- **RAM**: Shared
- **Connections**: 500 concurrent
- **Backups**: Not included

**Perfect for AURORA development!**

---

## Ready to Configure?

Tell me when you have:
1. ✅ Created Atlas account
2. ✅ Created cluster
3. ✅ Created database user
4. ✅ Got connection string

I'll help you update the `.env` file!
