"""
Dependency Graph Builder
Manages task dependencies and execution order
"""
from typing import Dict, List, Set, Optional, Tuple
from collections import defaultdict, deque
from loguru import logger


class DependencyGraph:
    """
    Build and manage task dependency graphs
    Supports topological sorting and parallel execution planning
    """
    
    def __init__(self):
        """Initialize dependency graph"""
        self.graph: Dict[str, List[str]] = defaultdict(list)
        self.in_degree: Dict[str, int] = defaultdict(int)
        self.tasks: Dict[str, Dict] = {}
    
    def add_task(self, task_id: str, task_data: Dict):
        """
        Add task to graph
        
        Args:
            task_id: Unique task identifier
            task_data: Task information
        """
        self.tasks[task_id] = task_data
        if task_id not in self.in_degree:
            self.in_degree[task_id] = 0
    
    def add_dependency(self, task_id: str, depends_on: str):
        """
        Add dependency: task_id depends on depends_on
        
        Args:
            task_id: Task that has dependency
            depends_on: Task that must complete first
        """
        self.graph[depends_on].append(task_id)
        self.in_degree[task_id] += 1
        
        logger.debug(f"Added dependency: {task_id} depends on {depends_on}")
    
    def detect_circular_dependencies(self) -> Optional[List[str]]:
        """
        Detect circular dependencies using DFS
        
        Returns:
            List of tasks in cycle, or None if no cycle
        """
        visited = set()
        rec_stack = set()
        
        def dfs(node: str, path: List[str]) -> Optional[List[str]]:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            
            for neighbor in self.graph.get(node, []):
                if neighbor not in visited:
                    cycle = dfs(neighbor, path.copy())
                    if cycle:
                        return cycle
                elif neighbor in rec_stack:
                    # Found cycle
                    cycle_start = path.index(neighbor)
                    return path[cycle_start:] + [neighbor]
            
            rec_stack.remove(node)
            return None
        
        for task_id in self.tasks:
            if task_id not in visited:
                cycle = dfs(task_id, [])
                if cycle:
                    logger.warning(f"Circular dependency detected: {' -> '.join(cycle)}")
                    return cycle
        
        return None
    
    def topological_sort(self) -> List[str]:
        """
        Get topological order of tasks (Kahn's algorithm)
        
        Returns:
            List of task IDs in execution order
            
        Raises:
            ValueError: If circular dependency detected
        """
        # Check for cycles first
        cycle = self.detect_circular_dependencies()
        if cycle:
            raise ValueError(f"Circular dependency: {' -> '.join(cycle)}")
        
        # Create copy of in-degrees
        in_deg = self.in_degree.copy()
        
        # Find all tasks with no dependencies
        queue = deque([task for task in self.tasks if in_deg[task] == 0])
        
        result = []
        
        while queue:
            task = queue.popleft()
            result.append(task)
            
            # Reduce in-degree for dependent tasks
            for dependent in self.graph.get(task, []):
                in_deg[dependent] -= 1
                if in_deg[dependent] == 0:
                    queue.append(dependent)
        
        if len(result) != len(self.tasks):
            raise ValueError("Graph has cycles or disconnected components")
        
        logger.info(f"Topological sort: {' -> '.join(result)}")
        return result
    
    def get_parallel_groups(self) -> List[List[str]]:
        """
        Group tasks that can be executed in parallel
        
        Returns:
            List of groups, each group can run in parallel
        """
        # Check for cycles
        cycle = self.detect_circular_dependencies()
        if cycle:
            raise ValueError(f"Circular dependency: {' -> '.join(cycle)}")
        
        in_deg = self.in_degree.copy()
        groups = []
        
        while any(deg == 0 for deg in in_deg.values() if deg >= 0):
            # Find all tasks with no remaining dependencies
            current_group = [
                task for task in self.tasks 
                if in_deg[task] == 0
            ]
            
            if not current_group:
                break
            
            groups.append(current_group)
            
            # Mark as processed
            for task in current_group:
                in_deg[task] = -1
                
                # Reduce in-degree for dependents
                for dependent in self.graph.get(task, []):
                    in_deg[dependent] -= 1
        
        logger.info(f"Parallel execution: {len(groups)} groups")
        for i, group in enumerate(groups):
            logger.debug(f"  Group {i+1}: {', '.join(group)}")
        
        return groups
    
    def get_critical_path(self) -> Tuple[List[str], float]:
        """
        Find critical path (longest path in terms of time)
        
        Returns:
            (critical_path, total_time)
        """
        # Topological sort
        order = self.topological_sort()
        
        # Calculate earliest start times
        earliest = {task: 0.0 for task in self.tasks}
        
        for task in order:
            task_time = self.tasks[task].get('estimated_time', 1.0)
            
            for dependent in self.graph.get(task, []):
                earliest[dependent] = max(
                    earliest[dependent],
                    earliest[task] + task_time
                )
        
        # Find task with maximum earliest time
        critical_task = max(earliest, key=earliest.get)
        total_time = earliest[critical_task] + self.tasks[critical_task].get('estimated_time', 1.0)
        
        # Backtrack to find path
        path = [critical_task]
        current = critical_task
        
        while True:
            # Find predecessor with matching time
            predecessors = [
                task for task in self.tasks
                if current in self.graph.get(task, [])
            ]
            
            if not predecessors:
                break
            
            # Find the one on critical path
            pred = max(
                predecessors,
                key=lambda t: earliest[t] + self.tasks[t].get('estimated_time', 1.0)
            )
            
            path.insert(0, pred)
            current = pred
        
        logger.info(f"Critical path: {' -> '.join(path)} ({total_time:.1f}s)")
        return path, total_time
    
    def get_dependencies(self, task_id: str) -> List[str]:
        """Get all tasks that given task depends on"""
        dependencies = []
        
        for task, dependents in self.graph.items():
            if task_id in dependents:
                dependencies.append(task)
        
        return dependencies
    
    def get_dependents(self, task_id: str) -> List[str]:
        """Get all tasks that depend on given task"""
        return self.graph.get(task_id, [])
    
    def visualize(self) -> str:
        """
        Create ASCII visualization of dependency graph
        
        Returns:
            String representation of graph
        """
        lines = ["Dependency Graph:", "=" * 50]
        
        for task_id in self.topological_sort():
            deps = self.get_dependencies(task_id)
            
            if deps:
                lines.append(f"{task_id} depends on: {', '.join(deps)}")
            else:
                lines.append(f"{task_id} (no dependencies)")
        
        lines.append("=" * 50)
        return "\n".join(lines)
