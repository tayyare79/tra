#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "KordonAssets.generated.h"

// Explicit hard references for the cooker. Keep editor sources and sample maps out.
UCLASS()
class KORDON_API UKordonAssets : public UDataAsset
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere) TArray<TObjectPtr<UObject>> Parts;
};
