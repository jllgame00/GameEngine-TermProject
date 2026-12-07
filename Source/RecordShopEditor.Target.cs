using UnrealBuildTool;

public class RecordShopEditorTarget : TargetRules
{
    public RecordShopEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("RecordShop");
    }
}
