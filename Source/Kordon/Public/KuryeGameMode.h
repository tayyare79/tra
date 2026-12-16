// Kordon Kurye oyun kurallari: siparis al, restorandan paketi al, adrese sureyle yetistir.
// Kordon haritasinda siparis akisi calisir; diger haritalarda (Saat) yalniz serbest surus.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "KuryeGameMode.generated.h"

class AKuryeHedef;

UCLASS()
class KORDON_API AKuryeGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AKuryeGameMode();
	virtual void StartPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void RestartPlayer(AController* NewPlayer) override;

	void Carpma(float Hiz);
 static constexpr int KirmiziCezasi=90,YayaCezasi=600,YolBonusu=10,TeslimBonusu=30;
 void Kural(int Tutar);
 void SurusAdimi(FVector A,FVector B);
 bool Ihlal=false;
 FString KuralMesaji;
 float KuralSuresi=0;
 int SonTutar=0;
 void Hasar(float Miktar);
 void Yavaslat(float Sure,float Oran);
 void CanGuncelle(float Dt,class AKuryeMotor* Motor);
 UPROPERTY() TObjectPtr<class AKuryeSes> Ses;
 float Can=100,HasarIz=0,Kaza=-1,Koruma=0,Yavas=0,Yenile=0;
 int Ceza=0,Dogum=0;
 FVector SonTeslim=FVector::ZeroVector;
 void SehirVideo(AKuryeMotor* Motor);
 bool bSehirVideo=false;
 bool bVideo=false,bRota=false,bRotaVideo=false,bOlcum=false;
 int DurakSirasi=0;
 void BaslangicHazirla();
 void SonrakiDurak(class AKuryeMotor* M);
 void RotaPilot(class AKuryeMotor* M,float Dt);
 void AnitKare(AKuryeMotor* M,float Dt);
 void AnitTest(AKuryeMotor* M);
 void MarkaKare(AKuryeMotor* M,float Dt);
 void GenisPilot(class AKuryeMotor* M,float Dt);
 void AltiKare(class AKuryeMotor* M,float Dt);
 float Gecen=0,Mesafe=0,YavasSure=0;
 int Kusur=0,SonDurak=-1;
 FVector Onceki=FVector::ZeroVector;
 bool Basladi=false,Sonuc=false;
 void BesKare(class AKuryeMotor* M,float Dt);
 void Video(class AKuryeMotor* M,float Dt);
	void Kalite(bool Sinematik);
	bool bSinema=false, bDogrula=false, bIsiniyor=true, bCekim=false;
	float TestGaz=0, TestYon=0;
	float AlisHizi=0, TeslimHizi=0;
	int Cekim=0;

	// HUD'un okudugu durum
	bool bSiparisModu = false;
	bool bSiparisVar = false;
	bool bPaketAlindi = false;
	FString Restoran;
	FString Adres;
	FVector HedefKonum = FVector::ZeroVector;
	float KalanSure = 0.f;
	float PaketSagligi = 100.f;
	int32 Para = 0;
	int32 Teslimat = 0;
	FString Mesaj;
	float MesajSuresi = 0.f;
	FLinearColor MesajRengi = FLinearColor::White;

	float HedefeMesafeMetre() const;

private:
	UPROPERTY() TObjectPtr<class AKuryeSokak> Sokak;
	UPROPERTY() TObjectPtr<class ACameraActor> Fotograf;
	void Dogrula(class AKuryeMotor* Motor,float Dt);
	void Kare(class AKuryeMotor* Motor,float Dt);
	void YeniKare(class AKuryeMotor* Motor,float Dt);
	float Sayac=0;
	int Adim=0, Hata=0, IsinmaKare=0;
	double Acilis=0;
	bool bFoto=false,bRadyoPilot=false;
 int RadyoKare=0;
	struct FNokta
	{
		FString Ad;
		FVector2D XY;
	};
	TArray<FNokta> Restoranlar;
	TArray<FNokta> Adresler;

	UPROPERTY() TObjectPtr<AKuryeHedef> Isaret;

	int32 SonRestoran = INDEX_NONE;
	FVector RestoranKonum = FVector::ZeroVector;
	FVector AdresKonum = FVector::ZeroVector;
	float Odul = 0.f;
	float YeniSiparisBekleme = 0.f;

	void YeniSiparis();
 void SiparisiKur(int R,int A,bool Ilk);
	void SiparisBitti(float Bekleme);
	void Goster(const FString& Metin, const FLinearColor& Renk, float Sure = 3.f);
	FVector ZemineOtur(const FVector2D& XY) const;
	FTransform BaslangicBul() const;
};
