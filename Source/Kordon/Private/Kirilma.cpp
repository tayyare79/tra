#if WITH_EDITOR
#include "GeometryCollection/GeometryCollectionEngineConversion.h"
#include "GeometryCollection/GeometryCollectionObject.h"
#include "GeometryCollection/GeometryCollectionClusteringUtility.h"
#include "GeometryCollection/GeometryCollection.h"
#include "Engine/StaticMesh.h"
#include "UObject/SavePackage.h"
#include "Misc/PackageName.h"

void KirilmaHazirla()
{
	for(FString Ad:{FString("Saksi"),FString("Koli")})
	{
		auto* Model=LoadObject<UStaticMesh>(nullptr,*("/Game/Sokak/"+Ad+"."+Ad));
		const FString Paket="/Game/Sokak/GC_"+Ad;
		auto* P=CreatePackage(*Paket);
		P->FullyLoad();
		auto* GC=NewObject<UGeometryCollection>(P,*("GC_"+Ad),RF_Public|RF_Standalone);
		TArray<UMaterialInterface*> Malzemeler={Model->GetMaterial(0)};
		FGeometryCollectionEngineConversion::AppendStaticMesh(Model,Malzemeler,FTransform::Identity,GC,true,false,true);
		auto G=GC->GetGeometryCollection();
		FGeometryCollectionClusteringUtility::ClusterAllBonesUnderNewRoot(G.Get());
		GC->InitializeMaterials();
		GC->DamageThreshold={5000.f};
		for(auto& S:GC->SizeSpecificData)for(auto& C:S.CollisionShapes)C.ImplicitType=EImplicitTypeEnum::Chaos_Implicit_Box;
		GC->InvalidateCollection();
		GC->CreateSimulationData();
		FSavePackageArgs Args;
		Args.TopLevelFlags=RF_Public|RF_Standalone;
		const FString Dosya=FPackageName::LongPackageNameToFilename(Paket,FPackageName::GetAssetPackageExtension());
		bool Saved=UPackage::SavePackage(P,GC,*Dosya,Args);
		UE_LOG(LogTemp,Display,TEXT("KURYE GC %s parca=%d kayit=%d"),*Ad,G->NumElements(FGeometryCollection::GeometryGroup),int(Saved));
	}
}
#endif
