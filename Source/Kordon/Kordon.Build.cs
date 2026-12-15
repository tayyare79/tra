using UnrealBuildTool;

public class Kordon : ModuleRules
{
	public Kordon(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "AudioMixer", "Core", "CoreUObject", "Engine", "InputCore", "RenderCore", "RHI", "PhysicsCore", "Chaos", "ChaosVehicles", "ChaosVehiclesCore", "PhysicsControl", "GeometryCollectionEngine", "MassEntity", "MassCrowd", "MassNavigation", "MassCommon", "MassZoneGraphNavigation", "ZoneGraphAnnotations", "ZoneGraph", "ChaosCloth", "ProceduralMeshComponent" });
	}
}
