"""
Simple test script to verify AURORA backend
Run this to check if everything is working
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

async def test_imports():
    """Test if all modules can be imported"""
    print("Testing imports...")
    
    try:
        from app.core.config import settings
        print("✓ Config loaded")
        
        from app.db.database import db
        print("✓ Database module loaded")
        
        from app.agents.perception_agent import perception_agent
        print("✓ Perception agent loaded")
        
        from app.agents.planner_agent import planner_agent
        print("✓ Planner agent loaded")
        
        from app.agents.executor_agent import executor_agent
        print("✓ Executor agent loaded")
        
        from app.agents.evaluator_agent import evaluator_agent
        print("✓ Evaluator agent loaded")
        
        from app.agents.trainer_agent import trainer_agent
        print("✓ Trainer agent loaded")
        
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

async def test_perception():
    """Test perception agent"""
    print("\nTesting Perception Agent...")
    
    try:
        from app.agents.perception_agent import perception_agent
        
        result = await perception_agent.process({
            "command": "show system information"
        })
        
        print(f"✓ Intent: {result['intent']}")
        print(f"✓ Confidence: {result['confidence']:.2f}")
        print(f"✓ Method: {result['method']}")
        
        return True
    except Exception as e:
        print(f"✗ Perception test failed: {e}")
        return False

async def test_database_connection():
    """Test MongoDB connection"""
    print("\nTesting Database Connection...")
    
    try:
        from app.db.database import db
        
        await db.connect()
        
        # Try to ping
        await db.client.admin.command('ping')
        print("✓ MongoDB connected")
        
        await db.disconnect()
        print("✓ MongoDB disconnected")
        
        return True
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        print("  Make sure MongoDB is running!")
        return False

async def main():
    """Run all tests"""
    print("="*50)
    print("AURORA Backend Test Suite")
    print("="*50)
    
    results = []
    
    # Test imports
    results.append(await test_imports())
    
    # Test perception
    results.append(await test_perception())
    
    # Test database (optional)
    try:
        results.append(await test_database_connection())
    except:
        print("⚠ Skipping database test (MongoDB not running)")
    
    print("\n" + "="*50)
    if all(results):
        print("✓ All tests passed!")
        print("="*50)
        print("\nBackend is ready to run:")
        print("  python -m app.main")
    else:
        print("✗ Some tests failed")
        print("="*50)
        print("\nCheck the errors above and fix them")

if __name__ == "__main__":
    asyncio.run(main())
