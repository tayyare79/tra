#pragma once
#include "Components/SkeletalMeshComponent.h"
#include "SemtTen.generated.h"

// A small additive pose on the existing four compact pedestrian rigs.
// Animated on the component after the base sequence, before the buffer flip.
UCLASS()
class USemtTen : public USkeletalMeshComponent
{
 GENERATED_BODY()
public:
 float Korun=0,Bak=0,Egil=0,Yudum=0,Anlat=0,Pedal=0,Egim=0,Selam=0;
 bool Suruyor=false,Balik=false,Yolcu=false;
 void Gecis(bool Yeni,bool Kaciyor,int Klip,float Dt);
private:
 TArray<FTransform> Onceki;
 float Sure=0,Zaman=0;
 bool Kaciyordu=false;
 int SonKlip=-1;
 virtual void FinalizeBoneTransform() override;
};
