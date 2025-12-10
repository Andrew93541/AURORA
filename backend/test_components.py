"""
AURORA Component Tests (No Database Required)
Tests core functionality without MongoDB dependency
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))


def test_imports():
    """Test if all modules can be imported"""
    print("\n" + "="*50)
    print("Testing Module Imports")
    print("="*50)
    
    tests_passed = 0
    tests_failed = 0
    
    # Core modules
    modules = [
        ("Config", "app.core.config", "settings"),
        ("Message Bus", "app.core.message_bus", "message_bus"),
        ("Perception Agent", "app.agents.perception_agent", "perception_agent"),
        ("Planner Agent", "app.agents.planner_agent", "planner_agent"),
        ("Executor Agent", "app.agents.executor_agent", "executor_agent"),
        ("Evaluator Agent", "app.agents.evaluator_agent", "evaluator_agent"),
        ("Trainer Agent", "app.agents.trainer_agent", "trainer_agent"),
        ("Script Generator", "app.planning.script_generator", "script_generator"),
        ("Dependency Graph", "app.planning.dependency_graph", "DependencyGraph"),
        ("Resource Estimator", "app.planning.resource_estimator", "resource_estimator"),
        ("Execution Optimizer", "app.planning.optimizer", "execution_optimizer"),
        ("File Operations", "app.execution.file_operations", "file_operations"),
    ]
    
    for name, module, attr in modules:
        try:
            mod = __import__(module, fromlist=[attr])
            getattr(mod, attr)
            print(f"✓ {name}")
            tests_passed += 1
        except Exception as e:
            print(f"✗ {name}: {e}")
            tests_failed += 1
    
    return tests_passed, tests_failed


async def test_perception_agent():
    """Test Perception Agent"""
    print("\n" + "="*50)
    print("Testing Perception Agent")
    print("="*50)
    
    from app.agents.perception_agent import perception_agent
    
    test_commands = [
        "show system information",
        "organize my downloads folder",
        "find all PDF files",
        "backup my documents"
    ]
    
    tests_passed = 0
    tests_failed = 0
    
    for command in test_commands:
        try:
            result = await perception_agent.process({"command": command})
            
            if result.get("intent") != "unknown":
                print(f"✓ '{command}'")
                print(f"  Intent: {result['intent']} (confidence: {result['confidence']:.2f})")
                print(f"  Method: {result['method']}")
                tests_passed += 1
            else:
                print(f"✗ '{command}' - Unknown intent")
                tests_failed += 1
                
        except Exception as e:
            print(f"✗ '{command}': {e}")
            tests_failed += 1
    
    return tests_passed, tests_failed


async def test_planner_agent():
    """Test Planner Agent"""
    print("\n" + "="*50)
    print("Testing Planner Agent")
    print("="*50)
    
    from app.agents.planner_agent import planner_agent
    
    test_cases = [
        {
            "intent": "system_info",
            "slots": {"info_type": "all"},
            "expected_steps": 1
        },
        {
            "intent": "organize_files",
            "slots": {"locations": ["downloads"], "criteria": "by_type"},
            "expected_steps": 5
        }
    ]
    
    tests_passed = 0
    tests_failed = 0
    
    for test in test_cases:
        try:
            result = await planner_agent.process(test)
            
            if len(result.get("steps", [])) == test["expected_steps"]:
                print(f"✓ {test['intent']}")
                print(f"  Steps: {len(result['steps'])}")
                print(f"  Time estimate: {result.get('estimated_time_seconds', 0):.1f}s")
                
                if "proposed_script" in result and result["proposed_script"]:
                    print(f"  Script generated: Yes ({result.get('script_language', 'unknown')})")
                
                if "resource_estimate" in result:
                    est = result["resource_estimate"]
                    print(f"  Resources: {est.get('estimated_memory_mb', 0):.0f}MB, "
                          f"{est.get('cpu_intensity', 'unknown')} CPU")
                
                tests_passed += 1
            else:
                print(f"✗ {test['intent']} - Expected {test['expected_steps']} steps, "
                      f"got {len(result.get('steps', []))}")
                tests_failed += 1
                
        except Exception as e:
            print(f"✗ {test['intent']}: {e}")
            tests_failed += 1
    
    return tests_passed, tests_failed


def test_script_generator():
    """Test Script Generator"""
    print("\n" + "="*50)
    print("Testing Script Generator")
    print("="*50)
    
    from app.planning.script_generator import script_generator
    
    test_cases = [
        ("organize_files", {"location": "downloads", "criteria": "by_type"}, "python"),
        ("system_info", {"info_type": "all"}, "python"),
        ("system_info", {"info_type": "all"}, "powershell"),
    ]
    
    tests_passed = 0
    tests_failed = 0
    
    for task_type, params, language in test_cases:
        try:
            if language == "python":
                script = script_generator.generate_python_script(task_type, params)
            else:
                script = script_generator.generate_powershell_script(task_type, params)
            
            # Validate script
            is_valid = script_generator.validate_script(script, language)
            
            if is_valid and len(script) > 100:
                print(f"✓ {task_type} ({language})")
                print(f"  Length: {len(script)} chars")
                print(f"  Valid: {is_valid}")
                tests_passed += 1
            else:
                print(f"✗ {task_type} ({language}) - Invalid or too short")
                tests_failed += 1
                
        except Exception as e:
            print(f"✗ {task_type} ({language}): {e}")
            tests_failed += 1
    
    return tests_passed, tests_failed


def test_dependency_graph():
    """Test Dependency Graph"""
    print("\n" + "="*50)
    print("Testing Dependency Graph")
    print("="*50)
    
    from app.planning.dependency_graph import DependencyGraph
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Simple linear dependencies
    try:
        graph = DependencyGraph()
        graph.add_task("task1", {"name": "First"})
        graph.add_task("task2", {"name": "Second"})
        graph.add_task("task3", {"name": "Third"})
        
        graph.add_dependency("task2", "task1")
        graph.add_dependency("task3", "task2")
        
        order = graph.topological_sort()
        
        if order == ["task1", "task2", "task3"]:
            print("✓ Linear dependencies")
            print(f"  Order: {' -> '.join(order)}")
            tests_passed += 1
        else:
            print(f"✗ Linear dependencies - Wrong order: {order}")
            tests_failed += 1
            
    except Exception as e:
        print(f"✗ Linear dependencies: {e}")
        tests_failed += 1
    
    # Test 2: Parallel execution
    try:
        graph = DependencyGraph()
        graph.add_task("task1", {"name": "First", "estimated_time": 1.0})
        graph.add_task("task2", {"name": "Second", "estimated_time": 2.0})
        graph.add_task("task3", {"name": "Third", "estimated_time": 1.0})
        graph.add_task("task4", {"name": "Fourth", "estimated_time": 1.0})
        
        graph.add_dependency("task4", "task1")
        graph.add_dependency("task4", "task2")
        graph.add_dependency("task4", "task3")
        
        groups = graph.get_parallel_groups()
        
        if len(groups) == 2 and len(groups[0]) == 3:
            print("✓ Parallel execution")
            print(f"  Groups: {len(groups)}")
            print(f"  Parallel tasks: {len(groups[0])}")
            tests_passed += 1
        else:
            print(f"✗ Parallel execution - Wrong grouping")
            tests_failed += 1
            
    except Exception as e:
        print(f"✗ Parallel execution: {e}")
        tests_failed += 1
    
    # Test 3: Circular dependency detection
    try:
        graph = DependencyGraph()
        graph.add_task("task1", {"name": "First"})
        graph.add_task("task2", {"name": "Second"})
        
        graph.add_dependency("task1", "task2")
        graph.add_dependency("task2", "task1")
        
        cycle = graph.detect_circular_dependencies()
        
        if cycle:
            print("✓ Circular dependency detection")
            print(f"  Cycle: {' -> '.join(cycle)}")
            tests_passed += 1
        else:
            print("✗ Circular dependency detection - Failed to detect cycle")
            tests_failed += 1
            
    except Exception as e:
        print(f"✗ Circular dependency detection: {e}")
        tests_failed += 1
    
    return tests_passed, tests_failed


def test_resource_estimator():
    """Test Resource Estimator"""
    print("\n" + "="*50)
    print("Testing Resource Estimator")
    print("="*50)
    
    from app.planning.resource_estimator import resource_estimator
    
    test_cases = [
        ("organize_files", {"location": "downloads"}),
        ("backup_files", {"source": "documents"}),
        ("system_info", {"info_type": "all"}),
    ]
    
    tests_passed = 0
    tests_failed = 0
    
    for task_type, params in test_cases:
        try:
            estimate = resource_estimator.get_full_estimate(task_type, params)
            
            if (estimate.get("estimated_time_seconds", 0) > 0 and
                estimate.get("estimated_memory_mb", 0) > 0):
                print(f"✓ {task_type}")
                print(f"  Time: {estimate['estimated_time_seconds']:.1f}s")
                print(f"  Memory: {estimate['estimated_memory_mb']:.0f}MB")
                print(f"  CPU: {estimate['cpu_intensity']}")
                print(f"  Risk: {estimate['risk_assessment']['level']}")
                tests_passed += 1
            else:
                print(f"✗ {task_type} - Invalid estimates")
                tests_failed += 1
                
        except Exception as e:
            print(f"✗ {task_type}: {e}")
            tests_failed += 1
    
    return tests_passed, tests_failed


def test_file_operations():
    """Test File Operations (Dry-Run)"""
    print("\n" + "="*50)
    print("Testing File Operations (Dry-Run)")
    print("="*50)
    
    from app.execution.file_operations import file_operations
    from pathlib import Path
    
    # Ensure dry-run mode
    file_operations.set_dry_run(True)
    
    tests_passed = 0
    tests_failed = 0
    
    # Test move operation
    try:
        source = Path("test_source.txt")
        dest = Path("test_dest.txt")
        
        result = file_operations.move_file(source, dest)
        
        if result["dry_run"] and result["success"]:
            print("✓ Move operation (dry-run)")
            print(f"  Dry-run: {result['dry_run']}")
            print(f"  Success: {result['success']}")
            tests_passed += 1
        else:
            print("✗ Move operation - Failed")
            tests_failed += 1
            
    except Exception as e:
        print(f"✗ Move operation: {e}")
        tests_failed += 1
    
    # Test copy operation
    try:
        source = Path("test_source.txt")
        dest = Path("test_copy.txt")
        
        result = file_operations.copy_file(source, dest)
        
        if result["dry_run"] and result["success"]:
            print("✓ Copy operation (dry-run)")
            tests_passed += 1
        else:
            print("✗ Copy operation - Failed")
            tests_failed += 1
            
    except Exception as e:
        print(f"✗ Copy operation: {e}")
        tests_failed += 1
    
    return tests_passed, tests_failed


async def main():
    """Run all tests"""
    print("="*50)
    print("AURORA Component Test Suite")
    print("(No Database Required)")
    print("="*50)
    
    total_passed = 0
    total_failed = 0
    
    # Run tests
    passed, failed = test_imports()
    total_passed += passed
    total_failed += failed
    
    passed, failed = await test_perception_agent()
    total_passed += passed
    total_failed += failed
    
    passed, failed = await test_planner_agent()
    total_passed += passed
    total_failed += failed
    
    passed, failed = test_script_generator()
    total_passed += passed
    total_failed += failed
    
    passed, failed = test_dependency_graph()
    total_passed += passed
    total_failed += failed
    
    passed, failed = test_resource_estimator()
    total_passed += passed
    total_failed += failed
    
    passed, failed = test_file_operations()
    total_passed += passed
    total_failed += failed
    
    # Summary
    print("\n" + "="*50)
    print("Test Summary")
    print("="*50)
    print(f"Total Tests: {total_passed + total_failed}")
    print(f"Passed: {total_passed} ✓")
    print(f"Failed: {total_failed} ✗")
    print(f"Success Rate: {(total_passed / (total_passed + total_failed) * 100):.1f}%")
    print("="*50)
    
    if total_failed == 0:
        print("\n✓ All tests passed!")
        print("\nAURORA core components are working correctly.")
        print("Ready for backend startup and API testing.")
    else:
        print(f"\n✗ {total_failed} test(s) failed")
        print("Review errors above and fix issues.")


if __name__ == "__main__":
    asyncio.run(main())
