using UnrealBuildTool;

public class RecordShopTarget : TargetRules
{
    public RecordShopTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("RecordShop");
    }
}
