#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "KuryeMotor.generated.h"

class USpringArmComponent;
class UCameraComponent;

UCLASS()
class KORDON_API AKuryeMotor : public APawn
{
	GENERATED_BODY()
public:
	AKuryeMotor();
	virtual void Tick(float DeltaSeconds) override;
	float GetSpeedKmh() const { return FMath::Abs(Speed)*.036f; }
	void ResetToStart();
	void Yerlestir(FVector Konum,float Aci,float Hiz=0);
	float SagYatis() const;
	FName SonTemas;
 int SinirDuzeltme=0;
	UPROPERTY(VisibleAnywhere) TObjectPtr<USkeletalMeshComponent> Surucu;
 UStaticMeshComponent* On=nullptr;
 UStaticMeshComponent* Arka=nullptr;
 float Ayak=0, Teker=0, PozSure=1;
 bool SurusPozu(bool Duruyor) const;
 float IleriHiz() const {return Speed;}
	float Sekme=0;
 UStaticMeshComponent* Gidon=nullptr;
 float Titresim=0,Bordur=0,Binme=0;
 void KazaPozu(float Sure);
 void Korna();
 float KornaDuyulur=0;
 void Sars(float Etki){Sarsinti=FMath::Max(Sarsinti,Etki);}
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Govde;
	UPROPERTY(VisibleAnywhere) TObjectPtr<USpringArmComponent> Kol;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Kamera;
	UPROPERTY(EditAnywhere,Category="Surus") float MaxSpeed=1700, Accel=630, BrakeDecel=1280, Drag=228, ReverseMax=350, TurnRate=100;
protected:
	virtual void BeginPlay() override;
private:
 friend struct FT42;
 struct FT42* Scan=nullptr;
	FVector Supur(FVector Konum,FRotator Donus,FVector Delta);
	FTransform Baslangic;
	bool bKordon=false;
	float Sarsinti=0, Speed=0, Lean=0, Direksiyon=0, Kayma=0, CarpmaBekleme=0, TestZaman=0;
};
