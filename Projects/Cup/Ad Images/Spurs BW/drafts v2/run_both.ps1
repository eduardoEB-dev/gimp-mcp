$R = "G:\gimp-mcp\Projects\Workflow\Renders"
$C = "G:\gimp-mcp\Projects\Cup\Ad Images\Spurs Pair"
$B = "G:\gimp-mcp\Projects\Cup\Ad Images\Spurs BW\drafts v2"
Set-Location $R
python -I run_renders.py "G:\Blender\blender-mcp\Projects\NewCupProject\Final\Etsy Spurs\Texas Basketball Team Color Cooler Cup - Final_x2d_optimized.3mf" $C --spec "$C\spec.json"
python -I run_renders.py "G:\Blender\blender-mcp\Projects\NewCupProject\Final\Etsy Spurs\Texas Basketball Team BW Cooler Cup_x2d_optimized.3mf" $B --spec "$B\spec.json"
