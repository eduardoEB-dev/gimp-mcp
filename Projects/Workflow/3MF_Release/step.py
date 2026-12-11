"""Step runner for this workflow. The ONLY command the agent types. Usage: python -I step.py (no args).
Engine: G:\\Blender\\blender-mcp\\Projects\\Workflows\\_runner\\engine.py; config: steps.json; hooks: flow_hooks.py."""
import os, sys
sys.path.insert(0, r"G:\Blender\blender-mcp\Projects\Workflows\_runner")
import engine
engine.main(os.path.dirname(os.path.abspath(__file__)))
