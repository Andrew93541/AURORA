"""
Script Generator
Generates executable scripts from task plans
"""
from typing import Dict, Any, List, Optional
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, Template
from loguru import logger
import json


class ScriptGenerator:
    """
    Generates executable scripts from task plans
    Supports Python, PowerShell, and Bash
    """
    
    def __init__(self):
        """Initialize script generator with templates"""
        self.templates_dir = Path(__file__).parent / "templates"
        self.templates_dir.mkdir(exist_ok=True)
        
        # Initialize Jinja2 environment
        try:
            self.env = Environment(
                loader=FileSystemLoader(str(self.templates_dir)),
                autoescape=False
            )
            logger.info("Script generator initialized")
        except Exception as e:
            logger.warning(f"Template loader failed: {e}, using inline templates")
            self.env = None
    
    def generate_python_script(
        self,
        task_type: str,
        parameters: Dict[str, Any]
    ) -> str:
        """
        Generate Python script for task
        
        Args:
            task_type: Type of task (organize_files, find_files, etc.)
            parameters: Task parameters
            
        Returns:
            Python script as string
        """
        if task_type == "organize_files":
            return self._generate_organize_script(parameters)
        elif task_type == "find_files":
            return self._generate_find_script(parameters)
        elif task_type == "backup_files":
            return self._generate_backup_script(parameters)
        elif task_type == "system_info":
            return self._generate_system_info_script(parameters)
        else:
            return self._generate_generic_script(task_type, parameters)
    
    def generate_powershell_script(
        self,
        task_type: str,
        parameters: Dict[str, Any]
    ) -> str:
        """Generate PowerShell script for task"""
        if task_type == "system_info":
            return self._generate_system_info_ps(parameters)
        elif task_type == "organize_files":
            return self._generate_organize_ps(parameters)
        else:
            return self._generate_generic_ps(task_type, parameters)
    
    def _generate_organize_script(self, params: Dict[str, Any]) -> str:
        """Generate file organization Python script"""
        location = params.get("location", "downloads")
        criteria = params.get("criteria", "by_type")
        
        script = f'''#!/usr/bin/env python3
"""
Auto-generated file organization script
Location: {location}
Criteria: {criteria}
"""
import os
import shutil
from pathlib import Path
from collections import defaultdict

def get_file_type(file_path):
    """Determine file type from extension"""
    ext = file_path.suffix.lower()
    
    type_map = {{
        # Documents
        '.pdf': 'Documents/PDFs',
        '.doc': 'Documents/Word',
        '.docx': 'Documents/Word',
        '.txt': 'Documents/Text',
        '.xlsx': 'Documents/Excel',
        '.pptx': 'Documents/PowerPoint',
        
        # Images
        '.jpg': 'Images/JPEG',
        '.jpeg': 'Images/JPEG',
        '.png': 'Images/PNG',
        '.gif': 'Images/GIF',
        '.svg': 'Images/SVG',
        
        # Videos
        '.mp4': 'Videos/MP4',
        '.avi': 'Videos/AVI',
        '.mkv': 'Videos/MKV',
        
        # Audio
        '.mp3': 'Audio/MP3',
        '.wav': 'Audio/WAV',
        
        # Archives
        '.zip': 'Archives/ZIP',
        '.rar': 'Archives/RAR',
        '.7z': 'Archives/7Z',
    }}
    
    return type_map.get(ext, 'Other')

def organize_by_type(source_dir):
    """Organize files by type"""
    source = Path(source_dir)
    
    if not source.exists():
        print(f"Error: {{source}} does not exist")
        return
    
    files_moved = 0
    
    for file_path in source.iterdir():
        if file_path.is_file():
            file_type = get_file_type(file_path)
            dest_dir = source / file_type
            dest_dir.mkdir(parents=True, exist_ok=True)
            
            dest_path = dest_dir / file_path.name
            
            # Handle duplicates
            counter = 1
            while dest_path.exists():
                dest_path = dest_dir / f"{{file_path.stem}}_{{counter}}{{file_path.suffix}}"
                counter += 1
            
            print(f"Moving {{file_path.name}} -> {{file_type}}")
            shutil.move(str(file_path), str(dest_path))
            files_moved += 1
    
    print(f"\\nOrganization complete! Moved {{files_moved}} files.")

if __name__ == "__main__":
    # Get user's {location} folder
    home = Path.home()
    target = home / "{location.capitalize()}"
    
    print(f"Organizing {{target}}...")
    organize_by_type(target)
'''
        return script
    
    def _generate_find_script(self, params: Dict[str, Any]) -> str:
        """Generate file search Python script"""
        file_type = params.get("file_type", "")
        time_ref = params.get("time_reference", "")
        
        script = f'''#!/usr/bin/env python3
"""
Auto-generated file search script
File type: {file_type}
Time reference: {time_ref}
"""
import os
from pathlib import Path
from datetime import datetime, timedelta

def find_files(search_dir, file_type="{file_type}", days_ago=None):
    """Search for files matching criteria"""
    results = []
    search_path = Path(search_dir)
    
    # Calculate time threshold
    time_threshold = None
    if days_ago:
        time_threshold = datetime.now() - timedelta(days=days_ago)
    
    for file_path in search_path.rglob("*"):
        if not file_path.is_file():
            continue
        
        # Check file type
        if file_type and file_type.lower() not in file_path.suffix.lower():
            continue
        
        # Check time
        if time_threshold:
            file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
            if file_time < time_threshold:
                continue
        
        results.append(file_path)
    
    return results

if __name__ == "__main__":
    home = Path.home()
    
    print("Searching for files...")
    files = find_files(home, file_type="{file_type}")
    
    print(f"\\nFound {{len(files)}} files:\\n")
    for f in files[:50]:  # Limit to 50 results
        size_mb = f.stat().st_size / (1024 * 1024)
        print(f"  {{f.name}} ({{size_mb:.2f}} MB) - {{f.parent}}")
    
    if len(files) > 50:
        print(f"\\n... and {{len(files) - 50}} more files")
'''
        return script
    
    def _generate_backup_script(self, params: Dict[str, Any]) -> str:
        """Generate backup Python script"""
        source = params.get("source", "documents")
        destination = params.get("destination", "backup")
        
        script = f'''#!/usr/bin/env python3
"""
Auto-generated backup script
Source: {source}
Destination: {destination}
"""
import shutil
from pathlib import Path
from datetime import datetime

def backup_directory(source_dir, dest_dir):
    """Backup directory with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"backup_{{timestamp}}"
    
    source = Path(source_dir)
    dest = Path(dest_dir) / backup_name
    
    print(f"Backing up {{source}} to {{dest}}...")
    
    shutil.copytree(source, dest)
    
    print(f"Backup complete! Size: {{get_dir_size(dest) / (1024**3):.2f}} GB")

def get_dir_size(path):
    """Calculate directory size"""
    total = 0
    for entry in Path(path).rglob("*"):
        if entry.is_file():
            total += entry.stat().st_size
    return total

if __name__ == "__main__":
    home = Path.home()
    source = home / "{source.capitalize()}"
    dest = home / "{destination.capitalize()}"
    
    dest.mkdir(exist_ok=True)
    backup_directory(source, dest)
'''
        return script
    
    def _generate_system_info_script(self, params: Dict[str, Any]) -> str:
        """Generate system information Python script"""
        info_type = params.get("info_type", "all")
        
        script = '''#!/usr/bin/env python3
"""
Auto-generated system information script
"""
import psutil
import platform
from datetime import datetime

def get_system_info():
    """Gather system information"""
    info = {}
    
    # CPU
    info['cpu_percent'] = psutil.cpu_percent(interval=1)
    info['cpu_count'] = psutil.cpu_count()
    
    # Memory
    mem = psutil.virtual_memory()
    info['memory_total_gb'] = mem.total / (1024**3)
    info['memory_used_gb'] = mem.used / (1024**3)
    info['memory_percent'] = mem.percent
    
    # Disk
    disk = psutil.disk_usage('/')
    info['disk_total_gb'] = disk.total / (1024**3)
    info['disk_used_gb'] = disk.used / (1024**3)
    info['disk_percent'] = disk.percent
    
    # System
    info['platform'] = platform.system()
    info['platform_version'] = platform.version()
    info['hostname'] = platform.node()
    
    # Uptime
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot_time
    info['uptime_hours'] = uptime.total_seconds() / 3600
    
    return info

if __name__ == "__main__":
    info = get_system_info()
    
    print("="*50)
    print("SYSTEM INFORMATION")
    print("="*50)
    print(f"Platform: {info['platform']} {info['platform_version']}")
    print(f"Hostname: {info['hostname']}")
    print(f"Uptime: {info['uptime_hours']:.1f} hours")
    print()
    print(f"CPU Usage: {info['cpu_percent']}% ({info['cpu_count']} cores)")
    print(f"Memory: {info['memory_used_gb']:.1f}/{info['memory_total_gb']:.1f} GB ({info['memory_percent']}%)")
    print(f"Disk: {info['disk_used_gb']:.1f}/{info['disk_total_gb']:.1f} GB ({info['disk_percent']}%)")
    print("="*50)
'''
        return script
    
    def _generate_system_info_ps(self, params: Dict[str, Any]) -> str:
        """Generate system information PowerShell script"""
        script = '''# Auto-generated system information script

Write-Host "="*50 -ForegroundColor Cyan
Write-Host "SYSTEM INFORMATION" -ForegroundColor Cyan
Write-Host "="*50 -ForegroundColor Cyan

# Computer info
$computerInfo = Get-ComputerInfo
Write-Host "Hostname: $($computerInfo.CsName)" -ForegroundColor Yellow
Write-Host "OS: $($computerInfo.WindowsProductName)" -ForegroundColor Yellow

# CPU
$cpu = Get-WmiObject Win32_Processor
Write-Host "`nCPU: $($cpu.Name)" -ForegroundColor Green
Write-Host "Cores: $($cpu.NumberOfCores)" -ForegroundColor Green

# Memory
$memory = Get-WmiObject Win32_OperatingSystem
$totalMem = [math]::Round($memory.TotalVisibleMemorySize / 1MB, 2)
$freeMem = [math]::Round($memory.FreePhysicalMemory / 1MB, 2)
$usedMem = $totalMem - $freeMem
Write-Host "`nMemory: $usedMem / $totalMem GB" -ForegroundColor Magenta

# Disk
$disk = Get-WmiObject Win32_LogicalDisk -Filter "DeviceID='C:'"
$totalDisk = [math]::Round($disk.Size / 1GB, 2)
$freeDisk = [math]::Round($disk.FreeSpace / 1GB, 2)
$usedDisk = $totalDisk - $freeDisk
Write-Host "Disk C: $usedDisk / $totalDisk GB" -ForegroundColor Blue

Write-Host "="*50 -ForegroundColor Cyan
'''
        return script
    
    def _generate_organize_ps(self, params: Dict[str, Any]) -> str:
        """Generate file organization PowerShell script"""
        location = params.get("location", "downloads")
        
        script = f'''# Auto-generated file organization script

$sourceDir = "$env:USERPROFILE\\{location.capitalize()}"

Write-Host "Organizing $sourceDir..." -ForegroundColor Cyan

$fileTypes = @{{
    '.pdf' = 'Documents\\PDFs'
    '.doc' = 'Documents\\Word'
    '.docx' = 'Documents\\Word'
    '.jpg' = 'Images\\JPEG'
    '.png' = 'Images\\PNG'
    '.mp4' = 'Videos\\MP4'
    '.zip' = 'Archives\\ZIP'
}}

$filesMoved = 0

Get-ChildItem -Path $sourceDir -File | ForEach-Object {{
    $ext = $_.Extension.ToLower()
    $destFolder = $fileTypes[$ext]
    
    if ($destFolder) {{
        $destPath = Join-Path $sourceDir $destFolder
        New-Item -ItemType Directory -Force -Path $destPath | Out-Null
        
        Write-Host "Moving $($_.Name) -> $destFolder" -ForegroundColor Yellow
        Move-Item -Path $_.FullName -Destination $destPath
        $filesMoved++
    }}
}}

Write-Host "`nOrganization complete! Moved $filesMoved files." -ForegroundColor Green
'''
        return script
    
    def _generate_generic_script(self, task_type: str, params: Dict[str, Any]) -> str:
        """Generate generic Python script"""
        return f'''#!/usr/bin/env python3
"""
Auto-generated script for: {task_type}
Parameters: {json.dumps(params, indent=2)}
"""

def main():
    print("Executing task: {task_type}")
    print("Parameters:", {json.dumps(params)})
    
    # TODO: Implement {task_type} logic
    pass

if __name__ == "__main__":
    main()
'''
    
    def _generate_generic_ps(self, task_type: str, params: Dict[str, Any]) -> str:
        """Generate generic PowerShell script"""
        return f'''# Auto-generated script for: {task_type}

Write-Host "Executing task: {task_type}" -ForegroundColor Cyan
Write-Host "Parameters: {json.dumps(params)}" -ForegroundColor Yellow

# TODO: Implement {task_type} logic
'''
    
    def validate_script(self, script: str, language: str = "python") -> bool:
        """
        Validate generated script syntax
        
        Args:
            script: Script content
            language: Script language
            
        Returns:
            True if valid, False otherwise
        """
        if language == "python":
            try:
                compile(script, '<string>', 'exec')
                return True
            except SyntaxError as e:
                logger.error(f"Python syntax error: {e}")
                return False
        
        # For PowerShell and Bash, basic validation
        return len(script) > 0 and script.strip() != ""


# Global instance
script_generator = ScriptGenerator()
