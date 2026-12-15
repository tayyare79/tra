#include "KuryeHedef.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

AKuryeHedef::AKuryeHedef()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval=1.f/30;
	Kok = CreateDefaultSubobject<USceneComponent>(TEXT("Kok"));
	RootComponent = Kok;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Kup(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Silindir(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Malzeme(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	TemelMalzeme = Malzeme.Object;

	auto Kur = [this](UStaticMeshComponent* C, UStaticMesh* M, const FVector& L, const FVector& S)
	{
		C->SetupAttachment(Kok);
		C->SetStaticMesh(M);
		C->SetRelativeLocation(L);
		C->SetRelativeScale3D(S);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		if (TemelMalzeme) C->SetMaterial(0, TemelMalzeme);
	};
	Halka = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Halka"));
	Kur(Halka, Silindir.Object, FVector(0, 0, 3), FVector(1.4f, 1.4f, 0.02f));
	Sutun = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Sutun"));
	Kur(Sutun, Silindir.Object, FVector(0, 0, 110), FVector(0.045f, 0.045f, 2.12f));
	Paket = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Paket"));
	Kur(Paket, Kup.Object, FVector(0, 0, 260), FVector(0.43f, 0.43f, 0.43f));
}

void AKuryeHedef::SetRenk(const FLinearColor& Renk)
{
	for (UStaticMeshComponent* C : {Halka.Get(), Sutun.Get(), Paket.Get()})
	{
		UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(C->GetMaterial(0));
		if (!D) D = C->CreateDynamicMaterialInstance(0);
		if (D) D->SetVectorParameterValue(TEXT("Color"), Renk);
	}
}

void AKuryeHedef::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Zaman += DeltaSeconds;
	Paket->SetRelativeLocation(FVector(0, 0, 226.f + FMath::Sin(Zaman * 2.5f) * 10.f));
	Paket->SetRelativeRotation(FRotator(0.f, Zaman * 90.f, 0.f));
}
