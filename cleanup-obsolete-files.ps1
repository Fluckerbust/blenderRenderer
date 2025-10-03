# PowerShell script to mark obsolete files for deletion
# These are experimental, demo, or superseded files

$obsoleteFiles = @(
    "advanced_bridge.py",
    "asset_tool_registry.json", 
    "asset_validation_system.py",
    "asset_validator.py",
    "asset_validator_and_previewer.py",
    "autonomous_agent_toolkit.py",
    "autonomous_asset_generator.py", 
    "autonomous_asset_integration.py",
    "autonomous_coordination_system.py",
    "autonomous_documentation.py",
    "AUTONOMOUS_SYSTEM_README.md",
    "autonomous_tree_blender_script.py",
    "blender_api_45_system.py",
    "blender_asset_liaison.py",
    "blender_capabilities_notes.md",
    "camera_composition_patterns.py",
    "cinematic_lighting_patterns.py",
    "clean_tree_script.py",
    "complete_blender_scene.py",
    "comprehensive_autonomous_agent.py",
    "comprehensive_integration_test.py",
    "CRASH_RECOVERY.md",
    "crash_resistant_blender_addon.py",
    "demo_complete_enhancement.py",
    "demo_complete_system.py",
    "demo_enhanced_features.py",
    "demo_enhanced_object_creation.py",
    "demo_forest_scene_generation.py",
    "demo_real_blender_code.py",
    "demo_working_features.py",
    "diagnose_blender_mcp.py",
    "docker-compose.unreal.yml",
    "Dockerfile.mcp",
    "enhanced_safe_asset_bridge.py",
    "ENHANCED_SYSTEM_COMPLETE.md",
    "enhanced_system_guide.md",
    "FINAL_COMPLETION_REPORT.md",
    "FINAL_INTEGRATION_STATUS.py",
    "fixed_bridge.py",
    "fix_addon.py",
    "forest_generator.py",
    "gentle_test.py",
    "geometry_bridge.py",
    "geometry_nodes_system.py",
    "grant_abbitt_workflow_patterns.py",
    "hunyuan_config.json",
    "HUNYUAN_INTEGRATION_README.md",
    "install_crash_resistant_addon.py",
    "install_ultra_safe_addon.py",
    "integration_test.py",
    "intelligent_object_creator.py",
    "intelligent_task_executor.py",
    "low_poly_forest_scene.py",
    "pipeline_progress_update.md",
    "pipeline_validation_report.json",
    "pipeline_validation_suite.py",
    "quick_test.py",
    "rag_autonomous_asset_integration.py",
    "rag_enhanced_agent.py",
    "rag_integration.py",
    "rag_unified_autonomous_system.py",
    "react_preview_component.jsx",
    "REAL_MODEL_INTEGRATION_GUIDE.md",
    "RESTART_INSTRUCTIONS.md",
    "safe_asset_generator.py",
    "SERVICE_MANAGEMENT.md",
    "setup-unreal-mcp.ps1",
    "show_forest_blender_code.py",
    "simple_autonomous_server.py",
    "simple_bridge.py",
    "simple_mcp_addon.py",
    "simple_test_script.py",
    "stable_bridge.py",
    "startup_complete_system.py",
    "start_all_services.bat",
    "start_react.bat",
    "STATUS_UPDATE.md",
    "step_based_generator.py",
    "step_bridge.py",
    "stop_all_services.bat",
    "test_blender_asset.py",
    "test_bridge.py",
    "test_circular_ref.py",
    "test_crash_resistant_workflow.py",
    "test_create_tree_direct.py",
    "test_dynamic_generation.py",
    "test_end_to_end.py",
    "test_enhanced_blender.py",
    "test_enhanced_request.json",
    "test_enhanced_system.py",
    "test_fixed_commands.py",
    "test_hunyuan_standalone.py",
    "test_pine.json",
    "test_real_blender_assets.py",
    "test_request.json",
    "test_scene_info.py",
    "test_ultra_simple.py",
    "test_validation_system.py",
    "ultra_safe_blender_addon.py",
    "ultra_simple_bridge.py",
    "ultra_simple_mcp_addon.py",
    "unified_autonomous_system.py",
    "unreal_bridge.py",
    "UNREAL_MCP_SETUP_GUIDE.md",
    "validate_enhanced_system.py",
    "vfx_simulation_patterns.py",
    "working_integration.py"
)

$obsoleteDirs = @(
    "blender-agent-pipeline",
    "blender-open-mcp",
    "blender_manual_v450_en.html",
    "blender_python_reference_4_5",
    "object_templates",
    "test_database",
    "unreal_mcp_server",
    "__pycache__"
)

Write-Host "Marking obsolete files for deletion..." -ForegroundColor Yellow

foreach ($file in $obsoleteFiles) {
    if (Test-Path $file) {
        $newName = "DELETE THIS - $file"
        if (-not (Test-Path $newName)) {
            Rename-Item $file $newName
            Write-Host "Marked: $file" -ForegroundColor Green
        } else {
            Write-Host "Already marked: $file" -ForegroundColor Gray
        }
    } else {
        Write-Host "Not found: $file" -ForegroundColor Red
    }
}

Write-Host "Marking obsolete directories for deletion..." -ForegroundColor Yellow

foreach ($dir in $obsoleteDirs) {
    if (Test-Path $dir) {
        $newName = "DELETE THIS - $dir"
        if (-not (Test-Path $newName)) {
            Rename-Item $dir $newName
            Write-Host "Marked directory: $dir" -ForegroundColor Green
        } else {
            Write-Host "Already marked directory: $dir" -ForegroundColor Gray
        }
    } else {
        Write-Host "Not found directory: $dir" -ForegroundColor Red
    }
}

Write-Host "Cleanup complete!" -ForegroundColor Cyan