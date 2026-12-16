#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SuspensionSystem.h"
#include "Mass/EntityHandle.h"
#include "KuryeSokak.generated.h"

class UBoxComponent;
class UInstancedStaticMeshComponent;
class AKuryeMotor;

UCLASS()
class KORDON_API AKuryeSokak : public AActor
{
	GENERATED_BODY()
public:
	AKuryeSokak();
	void Kur(bool Kordon);
	void Ilerle(float Dt, AKuryeMotor* Motor);
	static float Yol(double Y);
	static float Kiyi(double Y);
	static float Zemin(FVector P);
	int32 Dusen=0, Kalkan=0;
	int FizikGordu=0, GecisGordu=0;
 int Sicrayan=0, Kosan=0;
 float Tepe=0, Yanal=0;
 bool ElKaldirdi=false;
 bool PiknikKontrol() const;
 FVector KacisHedef() const;
 FVector CimHedef() const {return Toplar.IsEmpty()?FVector::ZeroVector:Toplar[0]-FVector(0,391,0);}
	void HatKur();
 bool IsiktaBekliyor() const;
 void CizgiKontrol(FVector A,FVector B,class AKuryeGameMode* GM);
 static float KesitV6(double Y,int I);
 static bool Cayir(double Y);
 void Meydanlar();
 void MahalleKur();
 void KordonCepheleri(const double (*Kenarlar)[4],int Adet,const double (*Kafeler)[2],int KafeAdet);
 void MahalleAkimKur();
 void MahalleAkim(float Dt,FVector Konum);
 double DurMesafe(FVector A,FVector Yon,double Hiz,bool Pilot=false) const;
 void YeniCizgi(FVector A,FVector B,class AKuryeGameMode* GM);
 bool YeniBekleme() const;
 bool GecisTest(class AKuryeGameMode* GM);
 bool YeniIsikTest(class AKuryeGameMode* GM);
 int KiyiSon=0;
 bool AnitYayaTest(AKuryeMotor* M);
 void Akis(double Y);
 UPROPERTY() TArray<TObjectPtr<class ULevelStreamingDynamic>> Seviyeler;
 int Gorulen=0;
 FVector CocukMerkez() const {return Toplar[0];}
 int MalzemeKontrol() const;
 class AKuryeSes* Ses=nullptr;
 bool YayaTemas(UPrimitiveComponent* C,FVector P,FVector Eksen,FVector N,float Hiz,float& Itki);
 float EnDerin=0,Aralik=999,Azalma=0;
 int Temas=0,OturanDustu=0,Toparlandi=0,Yaklasti=0,Vurdu=0,KopekAdim=0,Savrulan=0;
 FVector PiknikHedef() const;
 FVector DostHedef() const;
 FVector DostKamera(FVector& Hedef) const;
 FVector TepkiHedef() const;
 bool OtKontrol() const;
 bool CocukKontrol() const;
 void Yesillendir();
 void Kuslar(float Dt);
	FVector IlkYaya() const;
private:
 friend class AKuryeGameMode;
	struct FYaya
	{
		FVector P, V = FVector::ZeroVector;
		float Yon, Hiz, Evre, Boy, Dusus=-1;
		int Tip;
		int Tur=0; // 0 walk, 1 pause, 2 phone, 3 seat, 4 dog, 5 service
		float Aci=0;
		FMassEntityHandle Kisi={};
		USkeletalMeshComponent* Ten=nullptr;
		class UPhysicsControlComponent* Kontrol=nullptr;
		TArray<FName> Parcalar={};
		UStaticMeshComponent* Esya=nullptr;
		FVector Merkez=FVector::ZeroVector;
		float Saat=0;
		bool bDusme=false;
		float Ofset=0,Kayma=0,Sohbet=0;
		int Es=-1,Renk=0;
		float Ton[5]={};
  float Kacis=-1, Dinlen=0;
  FVector Kalkis=FVector::ZeroVector, KacYon=FVector::ZeroVector;
  int SesNo=0;
  class UCapsuleComponent* Kapsul=nullptr;
  USkeletalMeshComponent* Dost=nullptr;
  int DostKlip=-1;
  FVector DonusYeri=FVector::ZeroVector;
  float DonusAci=0,Sinir=-1,Yumruk=-1,Havla=0;
  bool Eve=false,ArkaUstu=false;
  int GecitNo=-1;
  int SokakNo=-1,Kavsak=-1;
  int Etkinlik=0; // 1 sandwich, 2 tea, 3 coffee, 4 water, 5 sun, 6 ball, 7 dog
  
	};
	struct FGecis
 {
  // 0: outside, positive: passed the end of this arm's line, -1: entered.
  static constexpr double YariBoy=310,Kaldirim=300,Cikis=100;
  int Kol=0;
  bool Giris(int Id,double A,double B,double YanA,double YanB,double En);
 };
 struct FGecit
 {
  FGecis Gecis;
  double Y=0,Faz=0;
  int Id=-1,Renk=-1;
  UInstancedStaticMeshComponent* Isaret[2]={};
  int YayaRenk=-1;
  bool Yuruyor=false,Yaklasti=false,Odendi=false;
  float Bekleme=0;
  UInstancedStaticMeshComponent* Lamba[3]={};
 };
 TArray<FGecit> Gecitler;
 struct FKol
 {
  FVector Merkez,Yon;
  int Gen,No,Faz,Renk;
  double Bekle=0,Durus=0;
  bool Yaya=false,Odendi=false,Yaklasti=false;
  UInstancedStaticMeshComponent* Lamba[3]={};
 };
 struct FServis
 {
  UBoxComponent* Kutu;
  UInstancedStaticMeshComponent* Grup;
  int Hat,No;
  double S,V;
 };
 bool bAkimDenetle=false;
 int KirmizidaArac=0;
 TArray<FKol> Kollar;
 TArray<FServis> Servisler;
 double IsikSaat=0;
 FGecis KavsakGecisi[7];
 FVector SonSurusKonumu=FVector::ZeroVector;
 void SokaktaYuru(FYaya& Y,float Dt,FVector Konum,AKuryeMotor* Motor);

 void GecitKur();
 void IsikGuncelle(float Dt);
 double IsikMesafesi(double Y,double Hiz) const;
 void GecitteYuru(FYaya& Y,float Dt,FVector P,AKuryeMotor* M);
 struct FArac
	{
		UBoxComponent* Kutu;
		int Model;
		float Olcek;
		float Kutle;
		TArray<Chaos::FSimpleSuspensionSim> Yaylar;
		bool Park=false;
  float Korna=0,Gecis=0;
		float Yukseklik=75;
		UStaticMeshComponent* Parca[7]={};
		UMaterialInstanceDynamic* Far=nullptr;
		int Cam=-1;
		double Hiz=0,Tur=0;
		bool Yakin=false,Hasar=false,Fren=false;
	};
	UPROPERTY() TObjectPtr<class UKordonAssets> Filo;
	void Kaporta(FArac& V);
	void Detay(FArac& V,bool Yakin);
public:
	void Darbe(UPrimitiveComponent* C,float Hiz);
	int Cizik=0,Donen=0,DetayGecis=0;
	int Fizikli=0;
	bool FiloTam() const;
private:
	UPROPERTY() TObjectPtr<UMaterialInterface> Renkli;
	UPROPERTY() TObjectPtr<UMaterialInterface> UzakRenk;
	UStaticMeshComponent* Yuz=nullptr;
	float Nefes=0;
	void Musteri();
 void ParkKur();
 void Canlilar(FYaya& Y,FVector P,float Dt,AKuryeMotor* Motor);
 void KapsulGuncelle(FYaya& Y,int Id,AKuryeMotor* M);
 bool Tepki(FYaya& Y,int Id,float Dt,FVector P,AKuryeMotor* Motor);
 void Savur(FVector P,FVector V);
 void PiknikFizik(float Dt);
 struct FParca {UInstancedStaticMeshComponent* Grup;int No;FTransform Yer;FVector V=FVector::ZeroVector;float Sure=-1;};
 TArray<FParca> ParcaListesi;
 TMap<UPrimitiveComponent*,int> Temaslar;
 UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> DostModel;
 UPROPERTY() TArray<TObjectPtr<class UAnimSequence>> DostPoz;
 UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Kanat;
 TArray<UStaticMeshComponent*> Suru;
 TArray<class UHierarchicalInstancedStaticMeshComponent*> Otlar;
 float SohbetSaati=0;
 int SonId=-1;
 void TopOyna(float Dt);
 float ParkSaat=0;
 TArray<FVector> Toplar;
 int Kume=0;
 UInstancedStaticMeshComponent* V4Grup(const FString& Ad,int Mesafe=6500);
 bool Kacin(FYaya& Y,int Id,float Dt,FVector P,AKuryeMotor* Motor);
	void Dagit();
public:
	bool FreyVar() const {return Yuz!=nullptr;}
	bool Cesitlilik() const;
	bool Karsilikli() const;
private:
	UPROPERTY() TObjectPtr<class AZoneGraphData> Hatlar;
	UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> Tenler;
	UPROPERTY() TArray<TObjectPtr<class UAnimSequence>> Hareket;
	TArray<USkeletalMeshComponent*> BosTen[4];
	void Yuru(FYaya& Y,int Id,float Dt,FVector P,AKuryeMotor* Motor);
	bool Yakinda(FYaya& Y,FVector P,float Dt);
	void Otur(FVector P,float Yon,int Tip,float Evre);
	bool bKordon=false;
 UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> KorfezSuyu;
 float SuKarisim=-1;
	TArray<FYaya> Yayalar;
	TArray<FArac> Araclar;
	Chaos::FSimpleSuspensionConfig Amortisor;
	void Trafik(float Dt, FVector P,AKuryeMotor* Motor);
	void Taban(double X,double Y,double W,double D,double Z);
	void Dinamik(UBoxComponent* C,float Kg,bool EngelMi);
public:
	double ParkOteleme() const;
	FVector TrafikKonumu() const;
	float Donme() const;
	float TrafikHizi() const;
	float EnBuyukEgilme=0;
	int Devrilen=0,Kirilan=0,Karton=0;
	float Dalga=0;
	void Teras();
	void Ruzgar(float Dt,FVector P);
	TArray<TSharedPtr<struct FKuryeBez>> Bezler;
	void EsyalariGuncelle(float Dt,AKuryeMotor* M);
	struct FEsya
	{
		FString Ad;
		FTransform T;
		FVector Boyut;
		float Kg;
		UInstancedStaticMeshComponent* G;
		int Index;
		int Cicek=-1;
  int Servis=-1;
		UBoxComponent* C=nullptr;
		class UGeometryCollectionComponent* GC=nullptr;
		float Sure=-1;
		bool bSayildi=false;
	};
	TArray<FEsya> Esyalar;
	UPROPERTY() TMap<FString,TObjectPtr<class UGeometryCollection>> Kirik;
private:
	UPROPERTY() TMap<FString,TObjectPtr<UInstancedStaticMeshComponent>> Gruplar;
	UInstancedStaticMeshComponent* Pozlar[4][12]={};
 // Static seated groups only change when people enter or leave the near pool.
#if WITH_EDITOR
 TArray<int> PozKisi[4][12];
#endif
 TArray<const FYaya*> Oturanlar[4][3];
	UInstancedStaticMeshComponent* Grup(const FString& Ad, int Mesafe=15000);
	UBoxComponent* Engel(FName Ad, double X,double Y,double RX,double RY,double H=220,double Aci=0);
	float Biriken=0;
 // Decision state is separate from the render/physics pool and its Wasm layout.
 enum class EGun : uint8 { Normal, Masa, Bank, Vitrin, Dukkan, Bufeci, Gevrek, Kosu, Bisiklet, Olta, Bavul, Araba, Grup };
 struct FKarar
 {
  FVector Bak=FVector::ZeroVector,SonYon=FVector::ZeroVector;
  float TanikSon=-1,BakBasla=0,BakSon=-1,SesAni=-1,Hatirla=-1,SonUyari=-20,SonTemas=-60;
  float Sonraki=0,Oturma=0,Birikim=0,KalkSure=2.72f,OfkeSure=0,Durdu=0;
  EGun Rol=EGun::Normal;
  FVector SonYer=FVector::ZeroVector;
  FVector Bas=FVector::ZeroVector,Son=FVector::ZeroVector,Eksen=FVector::ForwardVector;
  float Sure=0,Durak=0,Donus=0,Oran=1,Yuz=0,Dikey=0,Hareket=0,Ayak=0,Engelli=0,AdimHizi=0;
  int Parca=0,Asama=0;
  bool Disarda=true,Izinli=true,Serbest=false;
  UStaticMeshComponent* Nesne[2]={};
  int Mizac=0,Arkadas=-1,TepkiNo=0;
  float Gecikme=0,DonusMesafesi=1.e6f;
  bool KalabalikKorna=false;
  float YavasSure=0,GorunenAci=0;
  bool YonHazir=false;
#if WITH_EDITOR
  int Klip=-1;
#endif
  bool Saldir=false;
  int Sira=-1;
  float VapurSon=0;
 };
 struct FYasak {double X,Y,C,S,RX,RY;};
 UPROPERTY() TObjectPtr<UMaterialInterface> EsikRenk;
 UPROPERTY() TMap<FString,TObjectPtr<UStaticMesh>> GunEsya;
 void GunKur();
 bool GunAdimi(FYaya& Y,int Id,float Dt,FVector P);
 void GunPoz(FYaya& Y,FKarar& A,int Id,float Dt);
 void GunNesne(FYaya& Y,FKarar& A,FVector P);
 void AdimSonu(FYaya& Y,FKarar& A,FVector Once,float Dt);
 bool GecitBos(FVector P,int Id) const;
 FVector MotorOn=FVector::ZeroVector,MotorArka=FVector::ZeroVector;
 void HavuzBirak(FYaya& Y);

 int Vakit=0;
 TArray<FKarar> Zihin;
 TArray<FYasak> Yasak;
 TArray<TArray<int32>> EngelDizini,Komsu;
 float SokakSaat=0,SonAdim=0;
 int Dilim=0;
 struct FSurucu {float SonKorna=-30,Bekledi=0;};
 TArray<FSurucu> Suruculer;
 int Kuyruk[4]={-1,-1,-1,-1};
 float KameraBekle=0;
 FVector OncekiYon=FVector::ZeroVector;
 double DonusHizi=0;
 void KararKur();
 void Algila(float Dt,AKuryeMotor* M);
 void YayaEngeli(FName Ad,double X,double Y,double RX,double RY,double Aci);
 bool Acik(const FVector& Q,bool Sahil) const;
 double Alan(int Id,const FVector& Q,double Sure) const;
 FVector AdimAt(int Id,FVector Hedef,float Dt,float Hiz,bool Kaciyor);
 void Taniklar(int Id,FVector Olay);

	
};
