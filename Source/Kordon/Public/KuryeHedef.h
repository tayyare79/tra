// Alis / teslim noktasi isareti: yerde halka, uzaktan gorunen isik sutunu, donen paket.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "KuryeHedef.generated.h"

class UStaticMeshComponent;
class UMaterialInterface;

UCLASS()
class KORDON_API AKuryeHedef : public AActor
{
	GENERATED_BODY()

public:
	AKuryeHedef();
	virtual void Tick(float DeltaSeconds) override;
	void SetRenk(const FLinearColor& Renk);

	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Kok;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Halka;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Sutun;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Paket;

private:
	UPROPERTY() TObjectPtr<UMaterialInterface> TemelMalzeme;
	float Zaman = 0.f;
};
