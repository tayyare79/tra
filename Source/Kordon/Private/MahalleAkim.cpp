#include "KuryeSokak.h"
#include "KuryeGameMode.h"
#include "KuryeMotor.h"
#include "GenisTablo.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/PlayerController.h"

namespace Izmir
{
static const FYol& Tur(int Id)
{
 static const TArray<FYol> Liste=[]()
 {
  TArray<FYol> Yollar;
  for(auto& R:Veri::Cevrim)
  {
   auto& Hat=Yollar.AddDefaulted_GetRef();
   for(int J=0;J<R[1];J++)Hat.Ekle(Veri::P(Veri::AkisNokta[R[0]+J]));
  }
  return Yollar;
 }();
 return Liste[Id];
}
static FTransform Otomobil(int I,double S)
{
 auto& Hat=Tur(I);
 auto K=[&](double D){return Hat.Konum(FMath::Fmod(D+Hat.Uzunluk(),Hat.Uzunluk()));};
 FVector A=K(S-210),B=K(S+210);
 FVector X=(B-A).GetSafeNormal();
 FVector Orta=K(S)*.5+(A+B)*.25;
 double Yan=119;
 if(Orta.X<-30300 && Orta.Y>-1700 && X.X>.45 && X.Y<-.38)Yan=-22;
 return FTransform(X.Rotation(),Orta+Veri::Sag(X)*Yan+FVector(0,0,14),FVector(.9));
}
static double Faz(double Saat,int No){return FMath::Fmod(Saat+No*7+3,26.);}
static bool Cift(int No){return No==4 || No==5;}
static int Sinyal(double Saat,int No,int Kol)
{
 const double S=Faz(Saat,No);
 if(!Cift(No))return S>=17?0:S>=14?1:2;
 // Opposite directions on the same road share the second interval.
 const double T=S-(Kol==0?0:10);
 return T<0 || T>=10?0:T>=7?1:2;
}
}
void AKuryeSokak::MahalleAkimKur()
{
 using namespace Izmir::Veri;
 FRandomStream R(802);
 bAkimDenetle=FParse::Param(FCommandLine::Get(),TEXT("T38Test"));
 for(int I=0;I<int(UE_ARRAY_COUNT(Yuruyus));I++)
 {
  auto& K=Yuruyus[I];
  FVector A=P(K,18),B=P(K+2,18);
  const int Yon0=R.RandRange(0,1)?1:-1;
  auto& Y=Yayalar.Add_GetRef(FYaya{FMath::Lerp(A,B,R.FRand()),FVector::ZeroVector,float(Yon0),R.FRandRange(89,151),R.FRand(),R.FRandRange(.9,1.06),-1,R.RandRange(0,3)});
  Y.SokakNo=I;Y.Aci=((B-A)*Yon0).Rotation().Yaw;Y.Merkez=Y.P;
 }
 auto* Mesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
 auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
 auto GrupYap=[&](FLinearColor Ton)
 {
  auto* C=NewObject<UInstancedStaticMeshComponent>(this);
  C->SetupAttachment(RootComponent);C->SetStaticMesh(Mesh);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetGenerateOverlapEvents(false);C->SetCanEverAffectNavigation(false);
  C->SetCastShadow(false);C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);
  C->SetCullDistances(10500,13000);
  C->CreateDynamicMaterialInstance(0,Mat)->SetVectorParameterValue("Color",Ton);
  C->RegisterComponent();return C;
 };
 auto* Beyaz=GrupYap({.86,.85,.75});auto* Gri=GrupYap({.063,.067,.073});
 auto* Kasa=GrupYap({.006,.012,.018});
 const FLinearColor Tonlar[]={{12,.005,.002},{9,3,.002},{.002,8,.15}};
 for(auto& Satir:Isik)
 {
  FVector A=P(Satir,14),X=-Yon(Satir[2]*.01),V=Sag(X);
  auto& K=Kollar.AddDefaulted_GetRef();
  K.Merkez=A;K.Yon=X;K.Gen=Satir[3];K.No=Satir[4];K.Faz=Satir[5];K.Renk=-1;
  // Both planar coordinates change sign between the metric survey and UE.
  FRotator Rot=X.Rotation();
  if(!Satir[6])for(int J=-K.Gen+30;J<K.Gen;J+=59)Beyaz->AddInstance(FTransform(Rot,A+V*J+FVector(0,0,3.1),{3.4,.32,.012}));
  Beyaz->AddInstance(FTransform(Rot,A-X*310+FVector(0,0,3.2),{.31,K.Gen*.019,.014}));
  FVector Pole=A+V*(K.Gen+41)-X*238;
  Gri->AddInstance(FTransform(Rot,Pole+FVector(0,0,156),{.12,.12,3.12}));
  Kasa->AddInstance(FTransform(Rot,Pole+FVector(0,0,337),{.37,.58,1.44}));
  for(int J=0;J<3;J++)
  {
   FVector U=Pole+FVector(0,0,382-45*J)-X*21;
   K.Lamba[J]=GrupYap(Tonlar[J]);
   K.Lamba[J]->AddInstance(FTransform(Rot,U,{.09,.355,.355}));
   Kasa->AddInstance(FTransform(Rot,U+FVector(0,0,21),{.49,.51,.046}));
  }
  if(Satir[6])continue;
  auto& Y=Yayalar.Add_GetRef(FYaya{A+V*(K.Gen+65),FVector::ZeroVector,-1,178,.2,1,-1,R.RandRange(0,3)});
  Y.Kavsak=Kollar.Num()-1;Y.Tur=1;Y.Merkez=Y.P;Y.Aci=(-V).Rotation().Yaw;
 }
 const TCHAR* Model[]={TEXT("OtoInci"),TEXT("OtoDenim"),TEXT("OtoVisne"),TEXT("OtoTaksi")};
 for(int I=0;I<int(UE_ARRAY_COUNT(Cevrim));I++)
 {
  const double L=Izmir::Tur(I).Uzunluk();
  for(int J=0;J<Cevrim[I][2];J++)
  {
   double S=L*(J+.23)/Cevrim[I][2];
   auto T=Izmir::Otomobil(I,S);FVector Q=T.GetLocation();
   if(Servisler.ContainsByPredicate([&](const auto& O){return FVector::DistSquared2D(O.Kutu->GetComponentLocation(),Q)<650.*650;}))continue;
   auto* C=Engel("Trafik",Q.X,Q.Y,195,83,138,T.Rotator().Yaw);
   auto* G=Grup(Model[(I+J)%4],16000);
   Servisler.Add({C,G,I,G->AddInstance(T),S,0});
  }
 }
 MahalleAkim(0,{0,0,0});
 UE_LOG(LogTemp,Display,TEXT("T38 akis sinyal=7 kol=%d cevrim=%d arac=%d"),Kollar.Num(),int(UE_ARRAY_COUNT(Cevrim)),Servisler.Num());
}
void AKuryeSokak::MahalleAkim(float Dt,FVector Konum)
{
 IsikSaat+=Dt;
 for(auto& K:Kollar)
 {
  int C=Izmir::Sinyal(IsikSaat,K.No,K.Faz);
  for(auto& D:Kollar)if(D.No==K.No && D.Yaya)C=0;
  if(C!=K.Renk)
  {
   for(int J=0;J<3;J++)K.Lamba[J]->SetVisibility(J==C);
   K.Renk=C;
  }
 }
 for(auto& A:Servisler)
 {
  FVector Q=A.Kutu->GetComponentLocation(),X=A.Kutu->GetForwardVector();
  double D=DurMesafe(Q,X,A.V);
  int EngelNo=-3;
  // Project the next 13 m along the lane, including the far side of a bend.
  // A queue on the same circuit is measured by arc length, never by yaw.
  for(auto& B:Servisler)if(&A!=&B && A.Hat==B.Hat)
  {
   double Mesafe=B.S-A.S;
   if(Mesafe<=0)Mesafe+=Izmir::Tur(A.Hat).Uzunluk();
   if(Mesafe-580<D){D=Mesafe-580;EngelNo=int(&B-Servisler.GetData());}
  }
  double Hedef=460.;
  for(int J=1;J<=7;J++)
  {
   auto T0=Izmir::Otomobil(A.Hat,A.S+J*168);
   FVector Q0=T0.GetLocation(),U=T0.GetRotation().GetForwardVector();
   if((U|X)<.8)Hedef=FMath::Min(Hedef,178.+J*26.);
   if(J*168-540>D)break;
   auto Bekle=[&](FVector B,double En,double Pay,int Id)
   {
    if(((B-Q)|X)<-30 || FVector::DistSquared2D(B,Q0)>En*En)return;
    if(FVector::DistSquared2D(B,Q0)>FVector::DistSquared2D(B,Q))return;
    D=FMath::Min(D,J*168.-Pay);EngelNo=Id;
   };
   Bekle(Konum,162,279,-2);
   for(auto& B:Servisler)if(A.Hat!=B.Hat)
   {
    FVector V=B.Kutu->GetForwardVector();
    if((V|U)>.68 || ((V|U)>-.6 && &A>&B))
     Bekle(B.Kutu->GetComponentLocation(),226,389,int(&B-Servisler.GetData()));
   }
  }
  if(D<6 && FMath::Fmod(IsikSaat,40)<Dt && FParse::Param(FCommandLine::Get(),TEXT("T38Test")))
   UE_LOG(LogTemp,Display,TEXT("T38 KUYRUK t=%.0f id=%d hat=%d s=%.1f x=%.1f y=%.1f engel=%d"),IsikSaat,int(&A-Servisler.GetData()),A.Hat,A.S*.01,Q.X*.01,Q.Y*.01,EngelNo);
  Hedef=FMath::Clamp(D*1.62,0.,Hedef);
  A.V=FMath::FInterpConstantTo(A.V,Hedef,Dt,Hedef>A.V?160.:520.);
  A.S=FMath::Fmod(A.S+FMath::Min(A.V*Dt,FMath::Max(0.,D)),Izmir::Tur(A.Hat).Uzunluk());
  const auto T=Izmir::Otomobil(A.Hat,A.S);
  if(Dt>0 && bAkimDenetle)
  {
   for(auto& K:Kollar)if(K.Renk==0 && (X|K.Yon)>.916)
   {
    const FVector Stop=K.Merkez-K.Yon*310;
    if(FMath::Abs((Q-Stop)|Izmir::Veri::Sag(K.Yon))>K.Gen)continue;
    double On=(Stop-Q)|K.Yon;
    if(On>0 && On<510 && A.V<4)K.Durus+=Dt;
    if(On>0 && ((Stop-T.GetLocation())|K.Yon)<=0)
    {
     ++KirmizidaArac;
     UE_LOG(LogTemp,Warning,TEXT("T38 AKIM ihlal=%d hat=%d s=%.1f"),K.No+1,A.Hat,A.S*.01);
    }
   }
  }
  A.Kutu->SetWorldLocationAndRotation(T.GetLocation()+FVector(0,0,69),T.GetRotation());
  A.Grup->UpdateInstanceTransform(A.No,T,false,true);
 }
}
double AKuryeSokak::DurMesafe(FVector A,FVector X,double Hiz,bool Pilot) const
{
 double D=4000;
 for(const auto& K:Kollar)
 {
  double On=((K.Merkez-A)|K.Yon)-310;
  if((X|K.Yon)<.916 || On<0 || On>2200 || FMath::Abs((A-K.Merkez)|Izmir::Veri::Sag(K.Yon))>K.Gen+30)continue;
  if(!K.Renk || K.Yaya || (K.Renk==1 && On>Hiz*Hiz/850+160))D=FMath::Min(D,On-(Pilot?158:289));
 }
 if(Pilot && A.X>-820 && FMath::Abs(X.Y)>.65)
 {
  for(const auto& G:Gecitler)
  {
   const double On=(G.Y-A.Y)*FMath::Sign(X.Y)-310;
   if(On>=0 && (!G.Renk || G.Yuruyor || (G.Renk==1 && On>Hiz*Hiz/1200+130)))D=FMath::Min(D,On-154);
  }
 }
 return D;
}
void AKuryeSokak::YeniCizgi(FVector A,FVector B,AKuryeGameMode* GM)
{
 // Keep the entry colour decision across turns and stops. Re-arm only
 // after leaving all arms of that junction, with 1 m of edge hysteresis.
 for(int No=0;No<int(UE_ARRAY_COUNT(KavsakGecisi));++No)
 {
  if(KavsakGecisi[No].Kol>=0)continue;
  bool Iceride=false;
  for(const auto& K:Kollar)if(K.No==No)
  {
   const FVector P=A-K.Merkez;
   if(FMath::Abs(P|K.Yon)<=FGecis::YariBoy+FGecis::Cikis &&
      FMath::Abs(P|Izmir::Veri::Sag(K.Yon))<=K.Gen+FGecis::Kaldirim+FGecis::Cikis){Iceride=true;break;}
  }
  if(!Iceride)KavsakGecisi[No]={};
 }
 for(int I=0;I<Kollar.Num();++I)
 {
  auto& K=Kollar[I];
  auto& Durum=KavsakGecisi[K.No];
  if(Durum.Kol<0)continue;
  const double Once=FGecis::YariBoy+((A-K.Merkez)|K.Yon),Son=FGecis::YariBoy+((B-K.Merkez)|K.Yon);
  if(Durum.Kol!=I+1 && (Once>0 || Son<=-1400 || Son<=Once))continue;
  const FVector V=Izmir::Veri::Sag(K.Yon);
  const double YanA=(A-K.Merkez)|V,YanB=(B-K.Merkez)|V;
  if(Son< -100 && FMath::Abs(YanB)<=K.Gen && ((B-A).GetSafeNormal2D()|K.Yon)>.91)K.Yaklasti=true;
  if(Durum.Giris(I+1,Once,Son,YanA,YanB,K.Gen))
  {
   K.Yaklasti=false;
   if(K.Renk==0)GM->Kural(-AKuryeGameMode::KirmiziCezasi);
  }
 }
}
bool AKuryeSokak::YeniBekleme() const
{
 for(const auto& K:Kollar)if(!K.Renk && K.Bekle>0 && K.Bekle<=9)return true;
 return false;
}
void AKuryeSokak::SokaktaYuru(FYaya& Y,float Dt,FVector Q,AKuryeMotor* Motor)
{
 FVector H;
 if(Y.Kavsak>=0)
 {
  auto& K=Kollar[Y.Kavsak];
  FVector V=Izmir::Veri::Sag(K.Yon);
  double On=(K.Merkez-Q)|K.Yon;
  if(FVector::DistSquared2D(Q,K.Merkez)>1800.*1800)K.Yaklasti=false;
  bool Durdu=K.Yaklasti && On>310 && On<875 && FMath::Abs((Q-K.Merkez)|V)<K.Gen &&
   Motor->GetSpeedKmh()<1 && (Motor->GetActorForwardVector()|K.Yon)>.55;
  for(auto& D:Kollar)if(&D!=&K && D.No==K.No && D.Faz==K.Faz && D.Yaklasti)
   Durdu|=On< -310 && On> -875 && FMath::Abs((Q-K.Merkez)|V)<K.Gen &&
    Motor->GetSpeedKmh()<1 && (Motor->GetActorForwardVector()|K.Yon)<-.55;
  K.Bekle=Durdu?K.Bekle+Dt:0;
  if(!K.Yaya)
  {
   const double Faz=Izmir::Faz(IsikSaat,K.No);
   if(Faz<(Izmir::Cift(K.No)?20:17) || Faz>21)return;
   if(FMath::Abs(On)<1400 && FMath::Abs((Q-K.Merkez)|V)<K.Gen &&
     (FMath::Abs(On)<310 || Motor->GetSpeedKmh()>=1))return;
   for(auto& A:Servisler)if(FVector::DistSquared2D(A.Kutu->GetComponentLocation(),K.Merkez)<430.*430)return;
   if(FMath::Abs(On)<875 && FMath::Abs((Q-K.Merkez)|V)<K.Gen && K.Bekle<.65)return;
   K.Yaya=true;Y.Tur=0;
   if(K.Bekle>=.65 && !K.Odendi)
   {
    K.Odendi=true;
    GetWorld()->GetAuthGameMode<AKuryeGameMode>()->Kural(AKuryeGameMode::YolBonusu);
   }
  }
  H=K.Merkez+V*(Y.Yon*(K.Gen+65));
 }
 else
 {
  auto& W=Izmir::Veri::Yuruyus[Y.SokakNo];
  const int Id=int(&Y-Yayalar.GetData());
  auto& A=Zihin[Id];
  A.Sure-=Dt;
  if(Y.Saat>0)
  {
   Y.Saat-=Dt;
   Y.Aci=FMath::FixedTurn(Y.Aci,A.Donus,Dt*123);
   return;
  }
  const FVector U=(Izmir::Veri::P(W+2)-Izmir::Veri::P(W)).GetSafeNormal2D();
  H=Izmir::Veri::P(W+(Y.Yon>0?2:0),A.Serbest?14:18);
  const double D=FVector::Dist2D(Y.P,H);
  if(A.Serbest)
  {
   // Change sides independently of block seams, realign at the landing.
   H+=Izmir::Veri::Sag(U)*(91*FMath::Sin(Id*2.17+SokakSaat*.43)*FMath::SmoothStep(52.,264.,D));
  }
  if(D<42 || A.Sure<0 || A.Engelli>1.2f)
  {
   A.Sure=7+Id%17;
   if(D<42 || A.Engelli>1.2f)Y.Yon*=-1;
   A.Donus=Y.Aci+((Id%2)?1:-1)*(31+Id%66);
   Y.Saat=D<42?.25+.12*(Id%6):1.54+.21*(Id%12);
   A.Engelli=0;Y.Tur=1;return;
  }
  if(FVector::DistSquared2D(Q,Y.P)<185.*185 && FVector::DotProduct(H-Y.P,Q-Y.P)>0)
  {
   Y.Tur=1;Y.Aci=FMath::FixedTurn(Y.Aci,(Q-Y.P).Rotation().Yaw,Dt*156);
   return;
  }
  Y.Tur=0;
  Y.P=AdimAt(Id,H,Dt,Y.Hiz*(1+.084*FMath::Sin(SokakSaat*1.17+Id)),false);
  Y.P.Z=A.Serbest?14:18;
  return;
 }
 const FVector Eski=Y.P;
 Y.Aci=FMath::FixedTurn(Y.Aci,(H-Y.P).Rotation().Yaw,Dt*236);
 Y.P=FMath::VInterpConstantTo(Y.P,H,Dt,Y.Hiz);
 Y.Evre=FMath::Frac(Y.Evre+FVector::Dist2D(Eski,Y.P)/128);
 if(FVector::DistSquared2D(Y.P,H)<4)
 {
  Y.Yon=-Y.Yon;
  if(Y.Kavsak>=0){Kollar[Y.Kavsak].Yaya=false;Y.Tur=1;}
  else Y.Saat=.67;
 }
}
