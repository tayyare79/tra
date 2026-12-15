#include "KuryeSes.h"
#include "SehirAyar.h"
#include "KuryeSokak.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Sound/SoundWave.h"

namespace
{
FTransform Sefer(double T)
{
 using namespace SehirAyar;
 const double A=3.25+2*UE_DOUBLE_PI*T/Devir;
 const double S=FMath::Sin(A), C=FMath::Cos(A);
 // The bow in the detached IskeleYeni hull faces local +Y.
 const double Yaw=FMath::RadiansToDegrees(FMath::Atan2(-Boy*C,-En*S))-90;
 return FTransform(FRotator(0,Yaw,0),FVector(Acik+En*C,-30000-Boy*S,-19+5*FMath::Sin(T*.88)));
}

struct FTakvim
{
 static float Sonraki(int I,float T,FRandomStream& Zar)
 {
  const auto& O=SehirAyar::Olaylar[I];
  return T+Zar.FRandRange(O.Min,O.Max-O.Pay);
 }
 static int Sirada(const TArray<float>& Plan,float T)
 {
  for(int I=0;I<Plan.Num();++I)if(T>=Plan[I])return I;
  return INDEX_NONE;
 }
};
}

void AKuryeSes::SehirKur(UInstancedStaticMeshComponent* Iskele)
{
 using namespace SehirAyar;
 if(Solo || !Sahil)return;
 SehirAcik=!Banka.IsEmpty() && !FParse::Param(FCommandLine::Get(),TEXT("SehirKapali"));
 SehirTest=FParse::Param(FCommandLine::Get(),TEXT("SehirTest"));
 int32 Tohum;
 if(FParse::Value(FCommandLine::Get(),TEXT("SehirTohum="),Tohum))SehirZar.Initialize(Tohum);
 else SehirZar.Initialize(int32(FPlatformTime::Cycles()));
 auto* Model=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/V6/KorfezVapuru.KorfezVapuru"));
 auto Tekne=[&](const FTransform& KonumIlk)
 {
  auto* C=NewObject<UStaticMeshComponent>(this);
  C->SetStaticMesh(Model);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  C->SetGenerateOverlapEvents(false);
  C->SetCanEverAffectNavigation(false);
  C->SetCastShadow(false);
  C->SetAffectDynamicIndirectLighting(false);
  C->SetAffectDistanceFieldLighting(false);
  C->SetWorldTransform(KonumIlk);
  C->RegisterComponent();
  return C;
 };
 if(ensure(Model))
 {
  Bagli=Tekne(FTransform(FRotator(0,90,0),FVector(9100,-60050,-19)));
  Seyreden=Tekne(Sefer(0));
 }
 if(!SehirAcik)return;
 // The Alsancak hull is part of the pier mesh. Its pivot is the map origin.
 if(Iskele && Iskele->GetStaticMesh())
  AlsancakMotor=Cal("vapur_motor",{11000,-15400,155},Rolanti,IskeleMenzil,true,Iskele);
 if(Bagli)Cal("vapur_motor",{0,0,155},Rolanti,IskeleMenzil,true,Bagli,6.2f);
 if(Seyreden)Cal("vapur_seyir",{0,0,155},Seyir,SeyirMenzil,true,Seyreden);
 Cal("liman_uzak",{9900,30300,600},Liman,LimanMenzil,true);
 int I=0;
 for(float Y:HatY)
 {
  const FVector P(AKuryeSokak::Yol(Y)-Derinlik,Y,480);
  Yatak.Add(Cal("sehir_ugultu",P,.001f,110000,true,nullptr,I*5.21f,Genislik));
  Yatak.Add(Cal("sehir_trafik_uzak",P,.001f,110000,true,nullptr,I*4.63f,Genislik));
  ++I;
 }
 for(int J=0;J<UE_ARRAY_COUNT(Olaylar);++J)OlaySaat.Add(FTakvim::Sonraki(J,0,SehirZar));
 if(SehirTest && Banka.Num()==131)SehirKontrol();
}

void AKuryeSes::VapurDuduk(bool Iskele)
{
 using namespace SehirAyar;
 auto* Kaynak=Iskele?Bagli.Get():Seyreden.Get();
 if(!Kaynak || !Kaynak->IsVisible() || !Kaynak->GetStaticMesh())return;
 Cal("vapur_duduk",{0,0,610},Iskele?KonakDuduk:Duduk,Iskele?KonakMenzil:DudukMenzil,false,Kaynak);
}

void AKuryeSes::SehirOlay()
{
 using namespace SehirAyar;
 if(Saat<OlaySon || (OlayKanal.IsValid() && OlayKanal->IsPlaying()))return;
 const int I=FTakvim::Sirada(OlaySaat,Saat);
 if(I==INDEX_NONE)return;
 const auto& O=Olaylar[I];
 OlaySaat[I]=FTakvim::Sonraki(I,Saat,SehirZar);
 // One fixed source on the land side. The pass-by is already in the recording.
 const bool Gecis=I==1 || I==2;
 const double X=Gecis?FMath::Clamp(Konum.X-AKuryeSokak::Yol(Konum.Y)+SehirZar.FRandRange(3700,5400),3300.,7850.):
  I==0?SehirZar.FRandRange(9600,14300):SehirZar.FRandRange(27500,36900);
 const double Sapma=Gecis?FMath::Min(3600.,FMath::Sqrt(7950.*7950.-X*X)):X*.55;
 const FVector P(Konum.X-X,Konum.Y+SehirZar.FRandRange(-Sapma,Sapma),220);
 auto* C=Cal(O.Ad,P,O.Ses,O.Menzil);
 if(!C)return;
 OlayKanal=C;
 OlaySon=Saat+Banka[O.Ad]->Duration+Ara;
 UE_LOG(LogTemp,Display,TEXT("KURYE SEHIR olay=%s t=%.3f son=%.3f metre=%.2f play=%d"),O.Ad,Saat,OlaySon-Ara,FVector::Dist(Konum,P)*.01,C->IsPlaying());
}

void AKuryeSes::SehirGuncelle(float Dt,float Hiz)
{
 using namespace SehirAyar;
 if(Seyreden)Seyreden->SetWorldTransform(Sefer(Saat));
 if(!SehirAcik)return;
 SehirOlay();
 const float S=-Konum.Y;
 const float AcikCim=(1-FMath::SmoothStep(19500.f,27100.f,S))*FMath::SmoothStep(500.f,2700.f,float(Konum.X-AKuryeSokak::Yol(Konum.Y)));
 const float Kent=FMath::SmoothStep(20700.f,28000.f,S);
 const float Denge=FMath::Lerp(1.f,Meydan,Kent)*FMath::Lerp(1.f,Cim,AcikCim);
 Yogunluk=FMath::FInterpTo(Yogunluk,Denge,Dt,2.f);
 Deniz=FMath::FInterpTo(Deniz,FMath::Lerp(1.f,AcikDeniz,AcikCim),Dt,2.f);
 if(auto* C=Dongu.FindRef("deniz_dalga").Get())
  if(FMath::Abs(C->VolumeMultiplier-Dalga*Deniz)>.0001f)C->SetVolumeMultiplier(Dalga*Deniz);
 const bool Replik=Konusuluyor();
 const float Alt=FMath::Pow(10.f,ReplikDb/20);
 SehirKisma=FMath::FInterpConstantTo(SehirKisma,Replik?Alt:1.f,Dt,(1-Alt)/(Replik?KisSure:AcSure));
 const float Hz=FMath::Lerp(20000.f,RuzgarHz,Hiz*Hiz);
 const bool Filtre=FMath::Abs(Hz-SonFiltre)>45;
 if(Filtre)SonFiltre=Hz;

 // Independent start offsets and normalised power avoid level steps at
 // crossovers. Smooth weights even when the rider jumps between districts.
 float W[UE_ARRAY_COUNT(HatY)],Guc=0;
 for(int I=0;I<UE_ARRAY_COUNT(HatY);++I)
 {
  const float D=(Konum.Y-HatY[I])/Yayilim;
  W[I]=1.f/(1+D*D);
  Guc+=W[I]*W[I];
 }
 const float Olcek=SehirKisma*FMath::InvSqrt(Guc);
 for(int I=0;I<Yatak.Num();++I)
 {
  auto* C=Yatak[I].Get();
  if(!C)continue;
  const float Hedef=Olcek*W[I/2]*(I%2?Trafik*Yogunluk:Ugultu);
  const float Yeni=FMath::FInterpTo(C->VolumeMultiplier,Hedef,Dt,8.f);
  if(FMath::Abs(Yeni-C->VolumeMultiplier)>.00001f)C->SetVolumeMultiplier(Yeni);
  if(Filtre && I%2)
  {
   if(!C->bEnableLowPassFilter){C->bEnableLowPassFilter=true;C->SetLowPassFilterEnabled(true);}
   C->LowPassFilterFrequency=Hz;
   C->SetLowPassFilterFrequency(Hz);
  }
 }
 if(SehirTest && Seyreden && Bagli)
 {
  int Aktif=0;
  float G[2]={};
  for(int I=0;I<Yatak.Num();++I)
  {
   auto* C=Yatak[I].Get();
   if(C && C->IsPlaying() && C->GetSound()->IsLooping() && C->AttenuationOverrides.bSpatialize)
   {
    ++Aktif;
    G[I%2]+=FMath::Square(C->VolumeMultiplier);
   }
  }
  auto* Kanal=Dongu.FindRef("vapur_seyir").Get();
  const bool Bag=Kanal && Kanal->IsPlaying() && Kanal->GetAttachParent()==Seyreden &&
   FVector::Dist2D(Kanal->GetComponentLocation(),Seyreden->GetComponentLocation())<1;
  UE_LOG(LogTemp,Display,TEXT("KURYE SEHIR s=%.1f aktif=%d bas=%.5f trafik=%.5f replik=%d kis=%.5f hz=%.0f bag=%d y=%.1f"),
   S,Aktif,FMath::Sqrt(G[0]),FMath::Sqrt(G[1]),Replik,SehirKisma,SonFiltre,Bag,Seyreden->GetComponentLocation().Y);
 }
}

// Run the same scheduler against the imported clip lengths, including the
// rare siren, without accelerating the mixer or waiting hours in real time.
void AKuryeSes::SehirKontrol() const
{
 using namespace SehirAyar;
 FRandomStream R(517);
 bool Tam=true;
 int Say=0;
 for(int Tur=0;Tur<100;++Tur)
 {
  TArray<float> Plan,Son;
  Son.SetNumZeroed(UE_ARRAY_COUNT(Olaylar));
  for(int I=0;I<UE_ARRAY_COUNT(Olaylar);++I)Plan.Add(FTakvim::Sonraki(I,0,R));
  float Bos=0;
  for(int N=0;N<1000;++N)
  {
   float Ilk=Plan[0];
   for(float T:Plan)Ilk=FMath::Min(Ilk,T);
   const float Simdi=FMath::CeilToDouble(double(FMath::Max(Ilk,Bos))*30.)/30.;
   const int I=FTakvim::Sirada(Plan,Simdi);
   if(I<0){Tam=false;break;}
   const auto& O=Olaylar[I];
   const float Aralik=Simdi-Son[I];
   Tam&=Simdi>=Bos-.001f && Aralik>=O.Min-.001f && Aralik<=O.Max;
   Son[I]=Simdi;
   Plan[I]=FTakvim::Sonraki(I,Simdi,R);
   Bos=Simdi+Banka.FindChecked(O.Ad)->Duration+Ara;
   ++Say;
  }
 }
 UE_LOG(LogTemp,Display,TEXT("KURYE SEHIR takvim=%d olay=%d"),Tam,Say);
 for(auto* C:{AlsancakMotor.Get(),Dongu.FindRef("vapur_motor").Get()})
 {
  if(!C || !C->GetAttachParent())continue;
  const auto T=C->GetComponentTransform();
  const auto& A=C->AttenuationOverrides;
  UE_LOG(LogTemp,Display,TEXT("KURYE SEHIR iskele=%s m30=%.3f m90=%.3f m160=%.3f"),
   *C->GetAttachParent()->GetName(),A.Evaluate(T,T.GetLocation()+FVector(3000,0,0)),
   A.Evaluate(T,T.GetLocation()+FVector(9000,0,0)),A.Evaluate(T,T.GetLocation()+FVector(16000,0,0)));
 }
}

FVector AKuryeSes::VapurKonum(bool Iskele) const
{
 const auto* C=Iskele?Bagli.Get():Seyreden.Get();
 return C?C->GetComponentLocation():FVector::ZeroVector;
}
