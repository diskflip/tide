using UnrealBuildTool;

public class TIDEEditorTarget : TargetRules
{
    public TIDEEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("TIDE");
    }
}
