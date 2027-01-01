using UnrealBuildTool;

public class TIDETarget : TargetRules
{
    public TIDETarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("TIDE");
    }
}
