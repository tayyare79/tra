// Ekran gostergeleri: para, teslimat, aktif siparis, sure, hiz, hedef yon isareti, kontroller.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "KuryeHUD.generated.h"

UCLASS()
class KORDON_API AKuryeHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;

private:
	void Yaz(const FString& Metin, float X, float Y, const FLinearColor& Renk, UFont* Font, float Olcek, bool bOrtala = false);
	float S = 1.f;
};
