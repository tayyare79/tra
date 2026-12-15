#pragma once
#include "CoreMinimal.h"
#include "Sound/SoundEffectSource.h"
#include <atomic>
#include "RadyoEfekt.generated.h"

// Mixer instances can outlive their components. Share scalars, never the actor.
struct FRadyoKontrol
{
 std::atomic<float> Kazanc{1.f};
 std::atomic<bool> SesIslendi{false};
};

namespace RadyoAyar
{
 constexpr float AltHz=250, UstHz=5500, Q=.70710678f;
 constexpr float OrtaHz=1000, OrtaQ=1, OrtaDb=2;
 constexpr float VurguHz=2800, VurguQ=1.4f, VurguDb=4;
 constexpr float EsikDb=-22, Oran=4, AtakMs=8, BirakMs=120, TelafiDb=3, SurusDb=3;
 constexpr float CikisDb=-4.6f;
 constexpr float KisikDb=-8, KisSure=.09f, AcSure=.45f;
 constexpr float RuzgarDb=-3, RuzgarHz=9500, KazaHz=950;
 inline float Genlik(float Db){return FMath::Pow(10.f,Db/20.f);}
}

UCLASS(Transient)
class URadyoEfektPreset final : public USoundEffectSourcePreset
{
 GENERATED_BODY()
public:
 TSharedRef<FRadyoKontrol,ESPMode::ThreadSafe> Kontrol=MakeShared<FRadyoKontrol,ESPMode::ThreadSafe>();
 virtual FSoundEffectBase* CreateNewEffect() const override;
 virtual FText GetAssetActionName() const override {return FText::FromString(TEXT("Motor radyosu"));}
 virtual UClass* GetSupportedClass() const override {return StaticClass();}
 virtual USoundEffectPreset* CreateNewPreset(UObject* Parent,FName Ad,EObjectFlags Flags) const override
 {return NewObject<URadyoEfektPreset>(Parent,Ad,Flags);}
 virtual void Init() override {}
};
