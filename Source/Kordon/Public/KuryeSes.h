#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "KuryeSes.generated.h"

class UAudioComponent;
class USoundWave;

UCLASS()
class KORDON_API AKuryeSes : public AActor
{
 GENERATED_BODY()
public:
 void Kur(bool Kordon);
 void SehirKur(class UInstancedStaticMeshComponent* Iskele);

 FVector VapurKonum(bool Iskele) const;
#if WITH_EDITOR
 void DenizCekim(double T){DenizIlerle(T);}
 FVector IskeleKonum(int I) const;
#endif
 void Ilerle(float Dt,class AKuryeMotor* Motor,bool Kaza);
 void RadyoDegistir(AKuryeMotor* Motor,bool Sonraki=false);
 bool CokParca() const {return Parcalar.Num()>1;}
 FString RadyoBaslik() const {return Parcalar.IsValidIndex(Sira)?Parcalar[Sira].Baslik:FString();}
 void SertCarpma() { DarbeSonu=Saat+.65f; }
 bool RadyoYazisi() const { return Saat<YaziSonu; }
 void Efekt(FName Ad,FVector P,float Gain=.62f,float Bekle=.32f,float Uzak=1900);
 bool Konus(int Id,int Ses,const FString& Durum,FVector P);
 void MotorSesi(float Hiz,float Gaz,bool Fren);
 void Araba(FVector P,float Hiz);
 bool Dogrula() const;
 TSet<FName> Calan,Tetik;
 int Tepe=0,WebLines=0,WebReactions=0;
 float WebVolume=1;
 bool WebRadio=false;
private:
 UPROPERTY() TMap<FName,TObjectPtr<USoundWave>> Banka;
 UPROPERTY() TMap<FName,TObjectPtr<UAudioComponent>> Dongu;
 UPROPERTY() TObjectPtr<UAudioComponent> Radyo;
 float DarbeSonu=0,YaziSonu=0;
 bool Boguk=false;
 struct FParca {FString Ad,Baslik;};
 TArray<FParca> Parcalar;
 int Sira=0;
 bool Takip=false,Solo=false,EqBildirildi=false,HizBildirildi=false;
 float Kisma=1;
 UPROPERTY() TObjectPtr<class URadyoEfektPreset> Preset;
 void RadyoMesafe(bool Suruste);
 void RadyoGuncelle(float Dt,AKuryeMotor* Motor,bool Kaza);
 TMap<FName,float> Bekleme;
 struct FSoz {int Id;float Son;TWeakObjectPtr<UAudioComponent> Kanal;bool Fon;};
 TArray<FSoz> Sozler;
 TMap<int,float> Kisi;
 TMap<int,FName> SonKlip;
 UAudioComponent* Cal(FName Ad,FVector P,float Gain,float Uzak,bool Loop=false,
                      USceneComponent* Ana=nullptr,float Ofset=0,float Genislik=0);
 UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Yatak;
 UPROPERTY() TObjectPtr<class UStaticMeshComponent> Seyreden;
 UPROPERTY() TObjectPtr<UStaticMeshComponent> Bagli;
 UPROPERTY() TObjectPtr<UAudioComponent> AlsancakMotor;
 UPROPERTY() TObjectPtr<UStaticMeshComponent> Katamaran;
 UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> IskeleTakimi;
 UPROPERTY() TArray<TObjectPtr<class USkeletalMeshComponent>> Yolcular;
 UPROPERTY() TArray<TObjectPtr<class UAnimSequence>> Adimlar;
 UPROPERTY() TArray<TObjectPtr<class UProceduralMeshComponent>> Kopuk;
 void DenizKur();
 void DenizIlerle(double T);
 void DenizKontrol();
 TWeakObjectPtr<UAudioComponent> OlayKanal;
 FRandomStream SehirZar;
 TArray<float> OlaySaat;
 float OlaySon=0,SehirKisma=1,Yogunluk=1,Deniz=1,SonFiltre=0;
 bool SehirAcik=false,SehirTest=false;
 void SehirGuncelle(float Dt,float Hiz);
 void SehirOlay();
 void SehirKontrol() const;
 void VapurDuduk(bool Iskele);
 bool Konusuluyor() const;
 float Saat=0,SonSoz=-1,Marti=4,Vapur=12;
 bool Konak=false,Sahil=false,Gazda=false,Frende=false;
 FVector Konum=FVector::ZeroVector;
 FName SonKayit;
 TMap<FName,float> KlipSaati;
};
