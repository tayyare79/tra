using UnrealBuildTool;

public class Kordon : ModuleRules
{
	public Kordon(ReadOnlyTargetRules Target) : base(Target)
	{
		if (Target.bBuildEditor) PrivateDependencyModuleNames.Add("MeshDescription");
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "AudioMixer", "Core", "CoreUObject", "Engine", "InputCore", "RenderCore", "RHI", "PhysicsCore", "Chaos", "ChaosVehicles", "ChaosVehiclesCore", "PhysicsControl", "GeometryCollectionEngine", "MassEntity", "MassCrowd", "MassNavigation", "MassCommon", "MassZoneGraphNavigation", "ZoneGraphAnnotations", "ZoneGraph", "ChaosCloth", "ProceduralMeshComponent" });
	}
}
