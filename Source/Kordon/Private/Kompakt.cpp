#include "Anit.h"
#include "KuryeMotor.h"
#include "GameFramework/PlayerController.h"
#include "KuryeSokak.h"
#include "Engine/LevelStreamingDynamic.h"
#include "Engine/World.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/BoxComponent.h"

namespace
{
#include "Uzanti.inl"
#include "Blok.inl"
constexpr int BolgeSiniri[]={235,359,481,571,680};
}
float AKuryeSokak::KesitV6(double Y,int I)
{
 const double T=FMath::Clamp(-Y*.01-235.,0.,444.99999);
 const int K=int(T);
 return FMath::Lerp(Uzanti[K][I],Uzanti[K+1][I],T-K);
}
bool AKuryeSokak::Cayir(double Y)
{
 for(auto B:Bahce)if(-Y>=B[0] && -Y<B[1])return true;
 return false;
}

void AKuryeSokak::Akis(double Y)
{
 // Ground, collision and landmarks stay resident. Stream the heavy streetscape
 // ahead of the rider, with 50 metres of hysteresis on the return trip.
 const TCHAR* Blok[]={TEXT("BlokGundogdu"),TEXT("BlokCumhuriyet"),TEXT("BlokBulvar"),TEXT("BlokKonak")};
 for(int I=0;I<4;++I)
 {
  auto& L=Seviyeler[I];
  const double D=FParse::Param(FCommandLine::Get(),TEXT("T38Ust"))?0:FMath::Max(BolgeSiniri[I]+Y*.01,-Y*.01-BolgeSiniri[I+1]);
  if(D>275 && L && L->ShouldBeLoaded())
  {
   L->SetShouldBeVisible(false);L->SetShouldBeLoaded(false);
  }
  if(D>225)continue;
  if(!L)
  {
   bool Ok=false;
   L=ULevelStreamingDynamic::LoadLevelInstance(this,FString(TEXT("/Game/Maps/"))+Blok[I],FVector::ZeroVector,FRotator::ZeroRotator,Ok);
   ensure(Ok && L);
  }
  if(!L)continue;
  if(!L->ShouldBeLoaded()){L->SetShouldBeLoaded(true);L->SetShouldBeVisible(true);}
  if(D<=0 && L->IsLevelVisible())Gorulen|=1<<I;
 }
}

void AKuryeSokak::Meydanlar()
{
 Seviyeler.SetNum(4);Akis(0);
 Taban(500,-45800,6250,22300,0);
 Taban(3470,-45800,2690,22300,9);
 Taban(-2850,-45800,2340,22300,11);
 constexpr double H49[]={1120,2490,2520,5870,3140,3200,3600,2800,2240,2680,1240};
 int N49=0;
 for(const auto& B:Cepheler)
 {
  const int Block=N49++;
  const double Height=Block<int(UE_ARRAY_COUNT(H49))?H49[Block]+11:2200;
  const double Y=(B[1]+B[2])*.5, RY=(B[1]-B[2])*.5;
  Engel("Bina",B[0]-(B[1]==-34000?300:1000),Y,B[1]==-34000?300:1000,RY,Height);
  if(Block<int(UE_ARRAY_COUNT(H49)))continue;
  // v6city.py: 1.73 m cornice, extended to 2.88 m at cafes and markets.
  // Shorten the spring arm under the overhang without blocking the pavement.
  const bool Tente=Y>-35900 || Y<-57100;
  const double RX=Tente?144.:86.5;
  auto* Sacak=NewObject<UBoxComponent>(this);
  Sacak->SetupAttachment(RootComponent);
  Sacak->SetRelativeLocation(FVector(B[0]+RX,Y,Tente?292.:317.));
  Sacak->InitBoxExtent(FVector(RX,RY,Tente?32.:6.));
  Sacak->SetGenerateOverlapEvents(false);
  Sacak->SetCanEverAffectNavigation(false);
  Sacak->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
  Sacak->SetCollisionResponseToAllChannels(ECR_Ignore);
  Sacak->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
  Sacak->RegisterComponent();
 }
 Engel("Bina",-4800,-40100,500,800,10180);
 Engel("Bina",-4700,-61050,104,540,1400);
 for(int S:{-1,1})Engel("Bina",-3500,-61050+440*S,1200,25,500);
 for(int Y=-23500;Y>-67100;Y-=100)
 {
  const double A=Kiyi(Y),B=Kiyi(Y-100);
  Engel("Rihtim",(A+B)/2,Y-50,28,54,155,FMath::RadiansToDegrees(FMath::Atan2(B-A,100.)));
 }
 // Follow the visible plinths with connected faces. A circumscribed
 // rectangle blocks the open corners by up to two metres.
 auto Cevre=[this](FName Ad,double X,double Y,int N,double R,double H)
 {
  const double Adim=360./N;
  const double YariEn=R*FMath::Tan(FMath::DegreesToRadians(Adim*.5));
  for(int I=0;I<N;++I)
  {
   const double A=Adim*I;
   const FVector P=FVector(X,Y,0)+FRotator(0,A,0).Vector()*(R-7);
   Engel(Ad,P.X,P.Y,7,YariEn+1,H,A);
  }
 };
 // The lowest 31 cm step is below the capsule on the 9 cm paving.
 Cevre("AgacAniti",1700,-29200,16,490,48);
 Engel("Sutun",1700,-29200,122,122,1320);
 Engel("Bayrak",2700,-28200,73,73,2700);

 // The clock tower steps form a cross, rotated with the static mesh.
 Engel("Kule",650,-61000,505,235,2500,30.4);
 Engel("Kule",650,-61000,235,505,2500,30.4);
 Cevre("Cami",-1500,-60150,8,540,1850);
 for(int Y:{-39300,-42500})Engel("Cit",2200,Y,800,84,121);
 FRandomStream R(628);
 auto Palm=[&](double X,double Y)
 {
  Grup(TEXT("Palmiye"),32000)->AddInstance(FTransform(FRotator(0,R.FRandRange(-180,180),0),FVector(X,Y,10),FVector(R.FRandRange(.82,1.43))));
  Engel("Palmiye",X,Y,21,21,830);
 };
 for(int Y=-24000;Y>-67000;Y-=1420)
 {
  Palm(Kiyi(Y)-1540,Y);
  if(!Cayir(Y) && FMath::Abs(Y+61000)>4300 && FMath::Abs(Y+40900)>1760 && FMath::Abs(Y+29200)>1960)
   Palm(Yol(Y)+1570,Y);
 }
 for(int Y:{-57700,-59100,-62200,-63500})Palm(3030,Y);
 for(int Y:{-57800,-62500,-63800})Palm(-1150,Y);
 for(int I=0;I<4;++I)
  for(int S=BolgeSiniri[I]+6;S<BolgeSiniri[I+1];S+=17)
  {
   const int Y=-100*S;
   if(S==258 || S==309)continue;
   Engel("Direk",Yol(Y)-353,Y,10,10,710);
   Engel("Agac",S<570?Yol(Y)-620:-1900,Y,16,16,390);
   Engel("Bank",Kiyi(Y)-1155,Y,29,98,83);
  }
 for(int Y=-44300;Y>-56200;Y-=100)
  if(FMath::Abs(Y+49200)>=400 && FMath::Abs(Y+52600)>=400)
   Engel("Korkuluk",Yol(Y)+570,Y,6,51,108);
 // Keep v5's first 96 walkers and their test fixtures in the same order.
 for(int I=0;I<120;++I)
 {
  const float Y=-23600-I*355;
  auto& A=Yayalar.Add_GetRef(FYaya{FVector(0,Y,9),FVector::ZeroVector,1,R.FRandRange(83,166),R.FRand(),R.FRandRange(.89,1.08),-1,R.RandRange(0,3)});
  A.Tur=I%14==3?4:I%16==0?2:0;
 }
}

#include "Materials/Material.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"

int AKuryeSokak::MalzemeKontrol() const
{
 int Bozuk=0,Cocuk=0,Adet=0;
 auto Gecerli=[](UMaterialInterface* M,EMaterialUsage Tip)
 {
  return M && M!=UMaterial::GetDefaultMaterial(MD_Surface) &&
   M->GetMaterial()!=UMaterial::GetDefaultMaterial(MD_Surface) &&
   !M->GetName().Contains("WorldGrid") && M->CheckMaterialUsage_Concurrent(Tip);
 };
 for(auto& Y:Yayalar)
 {
  if(Y.Etkinlik==6)++Cocuk;
  auto* C=Y.Etkinlik==6?Y.Dost:Y.Ten;
  if(!C)continue;
  ++Adet;
  bool Ok=C->GetNumMaterials()>0;
  for(int I=0;I<C->GetNumMaterials();I++)Ok&=Gecerli(C->GetMaterial(I),MATUSAGE_SkeletalMesh);
  if(Y.Etkinlik==6)Ok&=C->GetMaterial(0) && C->GetMaterial(0)->GetName()==TEXT("CocukKumas");
  if(!Ok)++Bozuk;
 }
 for(auto& Model:Tenler)if(!Model || Model->GetMaterials().IsEmpty() || !Gecerli(Model->GetMaterials()[0].MaterialInterface.Get(),MATUSAGE_SkeletalMesh))++Bozuk;
 for(int I:{4,5})
 {
  auto* M=DostModel[I] && !DostModel[I]->GetMaterials().IsEmpty()?DostModel[I]->GetMaterials()[0].MaterialInterface.Get():nullptr;
  if(!Gecerli(M,MATUSAGE_SkeletalMesh) || M->GetName()!=TEXT("CocukKumas"))++Bozuk;
 }
 for(const auto& GrupPoz:Pozlar)for(auto* G:GrupPoz)
  if(!G || !Gecerli(G->GetMaterial(0),MATUSAGE_InstancedStaticMeshes))++Bozuk;
 if(auto* M=Cast<AKuryeMotor>(GetWorld()->GetFirstPlayerController()->GetPawn()))
  if(!Gecerli(M->Surucu->GetMaterial(0),MATUSAGE_SkeletalMesh))++Bozuk;
 UE_LOG(LogTemp,Display,TEXT("KURYE Malzeme canli=%d cocuk=%d gri=%d"),Adet,Cocuk,Bozuk);
 return Bozuk;
}
