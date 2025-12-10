"""
AURORA Planner Agent (Phase 3 - Enhanced)
Breaks tasks into steps with advanced planning capabilities
"""
from typing import Dict, Any, Optional, List
from app.agents.base_agent import BaseAgent
from app.db.models import AgentType, TaskStep, TaskStatus
from app.planning.script_generator import script_generator
from app.planning.dependency_graph import DependencyGraph
from app.planning.resource_estimator import resource_estimator
from app.planning.optimizer import execution_optimizer
from loguru import logger


class PlannerAgent(BaseAgent):
    """
    Planner Agent - Strategic planning layer (Phase 3 Enhanced)
    Responsibilities:
    - Advanced task decomposition
    - Script generation
    - Dependency management
    - Resource estimation
    - Execution optimization
    """
    
    def __init__(self):
        super().__init__(AgentType.PLANNER, "Planner Agent")
        
        # Planning templates for different intents
        self.plan_templates = {
            "organize_files": self._plan_organize_files,
            "find_files": self._plan_find_files,
            "delete_files": self._plan_delete_files,
            "backup_files": self._plan_backup_files,
            "open_app": self._plan_open_app,
            "system_info": self._plan_system_info,
        }
    
    async def process(self, input_data: Dict[str, Any], task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate advanced execution plan
        
        Args:
            input_data: {
                "intent": "intent_name",
                "slots": {...},
                "original_command": "..."
            }
            task_id: Optional task ID
            
        Returns:
            {
                "steps": [TaskStep, ...],
                "estimated_time_seconds": float,
                "requires_confirmation": bool,
                "proposed_script": Optional[str],
                "resource_estimate": {...},
                "dependency_graph": {...},
                "optimization_suggestions": [...]
            }
        """
        intent = input_data.get("intent")
        slots = input_data.get("slots", {})
        
        if intent == "unknown":
            return {
                "steps": [],
                "estimated_time_seconds": 0,
                "requires_confirmation": False,
                "error": "Cannot plan for unknown intent"
            }
        
        # Get planning function for this intent
        plan_func = self.plan_templates.get(intent)
        
        if not plan_func:
            logger.warning(f"No planning template for intent: {intent}")
            return {
                "steps": [],
                "estimated_time_seconds": 0,
                "requires_confirmation": False,
                "error": f"No planning template for intent: {intent}"
            }
        
        # Generate basic plan
        plan = plan_func(slots)
        
        # Phase 3 Enhancements
        
        # 1. Generate executable script
        try:
            script = script_generator.generate_python_script(intent, slots)
            plan["proposed_script"] = script
            plan["script_language"] = "python"
            logger.info(f"Generated Python script for {intent}")
        except Exception as e:
            logger.warning(f"Script generation failed: {e}")
            plan["proposed_script"] = None
        
        # 2. Estimate resources
        try:
            estimate = resource_estimator.get_full_estimate(intent, slots)
            plan["resource_estimate"] = estimate
            plan["estimated_time_seconds"] = estimate["estimated_time_seconds"]
            logger.info(f"Resource estimate: {estimate['estimated_time_seconds']:.1f}s")
        except Exception as e:
            logger.warning(f"Resource estimation failed: {e}")
            plan["resource_estimate"] = {}
        
        # 3. Build dependency graph (for multi-step tasks)
        if len(plan["steps"]) > 1:
            try:
                dep_graph = self._build_dependency_graph(plan["steps"])
                plan["dependency_graph"] = {
                    "tasks": list(dep_graph.tasks.keys()),
                    "execution_order": dep_graph.topological_sort(),
                    "parallel_groups": dep_graph.get_parallel_groups()
                }
                logger.info(f"Built dependency graph with {len(plan['steps'])} steps")
            except Exception as e:
                logger.warning(f"Dependency graph failed: {e}")
                plan["dependency_graph"] = {}
        
        # 4. Optimization suggestions
        try:
            suggestions = execution_optimizer.suggest_improvements([{
                "type": intent,
                "parameters": slots
            }])
            plan["optimization_suggestions"] = suggestions
        except Exception as e:
            logger.warning(f"Optimization suggestions failed: {e}")
            plan["optimization_suggestions"] = []
        
        logger.info(f"Generated enhanced plan with {len(plan['steps'])} steps for intent: {intent}")
        
        return plan
    
    def _build_dependency_graph(self, steps: List[Dict]) -> DependencyGraph:
        """Build dependency graph from steps"""
        graph = DependencyGraph()
        
        # Add all steps as tasks
        for i, step in enumerate(steps):
            task_id = f"step_{i+1}"
            graph.add_task(task_id, step)
            
            # Add dependency on previous step (sequential by default)
            if i > 0:
                prev_task_id = f"step_{i}"
                graph.add_dependency(task_id, prev_task_id)
        
        return graph
    
    def _plan_organize_files(self, slots: Dict[str, Any]) -> Dict[str, Any]:
        """Plan for organizing files"""
        steps = []
        step_num = 1
        
        # Step 1: Scan target location
        location = slots.get("locations", ["desktop"])[0] if slots.get("locations") else "desktop"
        steps.append({
            "step_number": step_num,
            "description": f"Scan {location} folder for files",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 2.0
        })
        step_num += 1
        
        # Step 2: Categorize files
        criteria = slots.get("criteria", "by_type")
        steps.append({
            "step_number": step_num,
            "description": f"Categorize files {criteria}",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 3.0
        })
        step_num += 1
        
        # Step 3: Create folder structure
        steps.append({
            "step_number": step_num,
            "description": "Create organized folder structure",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 1.0
        })
        step_num += 1
        
        # Step 4: Move files
        steps.append({
            "step_number": step_num,
            "description": "Move files to organized folders",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 4.0
        })
        step_num += 1
        
        # Step 5: Generate report
        steps.append({
            "step_number": step_num,
            "description": "Generate organization report",
            "agent": AgentType.EVALUATOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 1.0
        })
        
        return {
            "steps": steps,
            "estimated_time_seconds": 11,
            "requires_confirmation": False,
            "proposed_script": None
        }
    
    def _plan_find_files(self, slots: Dict[str, Any]) -> Dict[str, Any]:
        """Plan for finding files"""
        steps = []
        step_num = 1
        
        # Step 1: Determine search scope
        locations = slots.get("locations", ["all"])
        steps.append({
            "step_number": step_num,
            "description": f"Determine search scope: {', '.join(locations)}",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 1.0
        })
        step_num += 1
        
        # Step 2: Search for files
        search_terms = slots.get("search_terms", "")
        file_types = slots.get("file_types", [])
        search_desc = f"Search for files"
        if search_terms:
            search_desc += f" matching '{search_terms}'"
        if file_types:
            search_desc += f" of type {', '.join(file_types)}"
        
        steps.append({
            "step_number": step_num,
            "description": search_desc,
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 3.0
        })
        step_num += 1
        
        # Step 3: Present results
        steps.append({
            "step_number": step_num,
            "description": "Present search results",
            "agent": AgentType.EVALUATOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 1.0
        })
        
        return {
            "steps": steps,
            "estimated_time_seconds": 5,
            "requires_confirmation": False,
            "proposed_script": None
        }
    
    def _plan_delete_files(self, slots: Dict[str, Any]) -> Dict[str, Any]:
        """Plan for deleting files"""
        steps = []
        step_num = 1
        
        # Step 1: Identify files to delete
        steps.append({
            "step_number": step_num,
            "description": "Identify files matching deletion criteria",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 2.0
        })
        step_num += 1
        
        # Step 2: Request user confirmation
        steps.append({
            "step_number": step_num,
            "description": "Request user confirmation for deletion",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 0.5
        })
        step_num += 1
        
        # Step 3: Delete files
        steps.append({
            "step_number": step_num,
            "description": "Delete confirmed files",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 3.0
        })
        step_num += 1
        
        # Step 4: Report results
        steps.append({
            "step_number": step_num,
            "description": "Report deletion results",
            "agent": AgentType.EVALUATOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 1.0
        })
        
        return {
            "steps": steps,
            "estimated_time_seconds": 6.5,
            "requires_confirmation": True,
            "proposed_script": None
        }
    
    def _plan_backup_files(self, slots: Dict[str, Any]) -> Dict[str, Any]:
        """Plan for backing up files"""
        steps = []
        step_num = 1
        
        destination = slots.get("destination", "backup")
        
        # Step 1: Identify files to backup
        steps.append({
            "step_number": step_num,
            "description": "Identify files for backup",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 2.0
        })
        step_num += 1
        
        # Step 2: Create backup destination
        steps.append({
            "step_number": step_num,
            "description": f"Create backup destination: {destination}",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 1.0
        })
        step_num += 1
        
        # Step 3: Copy files
        steps.append({
            "step_number": step_num,
            "description": "Copy files to backup location",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 20.0
        })
        step_num += 1
        
        # Step 4: Verify backup
        steps.append({
            "step_number": step_num,
            "description": "Verify backup integrity",
            "agent": AgentType.EVALUATOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 5.0
        })
        
        return {
            "steps": steps,
            "estimated_time_seconds": 28,
            "requires_confirmation": False,
            "proposed_script": None
        }
    
    def _plan_open_app(self, slots: Dict[str, Any]) -> Dict[str, Any]:
        """Plan for opening an application"""
        app_name = slots.get("app_names", "unknown app")
        
        steps = [{
            "step_number": 1,
            "description": f"Launch application: {app_name}",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 1.0
        }]
        
        return {
            "steps": steps,
            "estimated_time_seconds": 1,
            "requires_confirmation": False,
            "proposed_script": None
        }
    
    def _plan_system_info(self, slots: Dict[str, Any]) -> Dict[str, Any]:
        """Plan for getting system information"""
        info_type = slots.get("info_type", "all")
        
        steps = [{
            "step_number": 1,
            "description": f"Gather {info_type} system information",
            "agent": AgentType.EXECUTOR,
            "status": TaskStatus.PENDING,
            "estimated_time": 0.5
        }]
        
        return {
            "steps": steps,
            "estimated_time_seconds": 0.5,
            "requires_confirmation": False,
            "proposed_script": None
        }


# Global instance
planner_agent = PlannerAgent()
