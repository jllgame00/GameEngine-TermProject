using UnrealBuildTool;

public class RecordShop : ModuleRules
{
    public RecordShop(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "HTTP" });
        PrivateDependencyModuleNames.Add("Json");
    }
}
