#include "KuryeSokak.h"
#include "KuryeGameMode.h"
#include "KuryeMotor.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace Gecit
{
 // OSM way 762695316, nodes 8074813928 and 8097874680 (Scripts/map.py).
 // Remaining stations follow the compressed OSM landmarks and paint in v6city.py.
 struct FDurak { double Y, Ofset; };
 constexpr FDurak Duraklar[]={{-4728,0},{-12605,10},{-26200,18},{-31500,10},
                              {-38200,1},{-43800,19},{-49200,11},{-56500,0}};
 constexpr double Cizgi=310, Kirmizi=17, Dongu=26;
 constexpr int Git=2, Hazir=1, Dur=0;
 double Sag(double Y){return Y<-23500?535:782;}
 bool Yolda(FVector P)
 {
  const double X=P.X-AKuryeSokak::Yol(P.Y);
  return X>=-260 && X<=Sag(P.Y);
 }
}

void AKuryeSokak::GecitKur()
{
 // Reuse the cooked goal primitives. One batch per material for fixed details,
 // one small lamp batch per phase and station, with no collision or light actors.
 auto* Kup=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
 auto* Silindir=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
 auto* Temel=LoadObject<UMaterialInterface>(nullptr,TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
 auto GrupKur=[&](UStaticMesh* Sekil,FLinearColor Ton)
 {
  auto* C=NewObject<UInstancedStaticMeshComponent>(this);
  C->SetupAttachment(RootComponent);
  C->SetStaticMesh(Sekil);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  C->SetGenerateOverlapEvents(false);
  C->SetCanEverAffectNavigation(false);
  C->SetCastShadow(false);
  C->SetAffectDistanceFieldLighting(false);
  C->SetAffectDynamicIndirectLighting(false);
  C->SetCullDistances(9000,11000);
  C->CreateDynamicMaterialInstance(0,Temel)->SetVectorParameterValue("Color",Ton);
  C->RegisterComponent();
  return C;
 };
 auto* Boya=GrupKur(Kup,FLinearColor(.94,.94,.88));
 auto* Kutu=GrupKur(Kup,FLinearColor(.009,.016,.022));
 auto* Direk=GrupKur(Silindir,FLinearColor(.09,.12,.14));
 auto* Lens=GrupKur(Silindir,FLinearColor(.038,.045,.045));
 const FLinearColor Tonlar[]={{12,.005,.002},{9,3,.002},{.002,8,.15}};
 for(const auto& Nokta:Gecit::Duraklar)
 {
  const double Y=Nokta.Y,X=Yol(Y),Sag=Gecit::Sag(Y);
  auto& G=Gecitler.AddDefaulted_GetRef();
  G.Y=Y;
  G.Faz=Nokta.Ofset;
  for(int J=0;J<3;++J)G.Lamba[J]=GrupKur(Silindir,Tonlar[J]);
  if(Y>-23500)
   for(int J=0;J<17;++J)
    Boya->AddInstance(FTransform(FQuat::Identity,{X-223+J*60,Y,2.3},{.34,3.7,.012}));
  for(int Yon:{-1,1})
  {
   const double B=Y+Yon*Gecit::Cizgi;
   Boya->AddInstance(FTransform(FQuat::Identity,{Yol(B)+(Sag-260)/2,B,2.6},{(Sag+232)/100,.32,.018}));
   const double A=X+(Yon>0?Sag+46:-318);
   const double Ofs=Yon<0 && Y>=-26200?-620.:0.;
   Direk->AddInstance(FTransform(FQuat::Identity,{A,Y+Ofs,148},{.135,.135,2.86}));
   Kutu->AddInstance(FTransform(FQuat::Identity,{A,Y+Ofs,324},{.57,.32,1.48}));
   for(int J=0;J<3;++J)
   {
    const double Z=369-45*J;
    Kutu->AddInstance(FTransform(FQuat::Identity,{A,Y+Ofs,Z+21},{.54,.62,.04}));
    Lens->AddInstance(FTransform(FRotator(0,0,90),{A,Y+Ofs,Z},{.405,.405,.36}));
    G.Lamba[J]->AddInstance(FTransform(FRotator(0,0,90),{A,Y+Ofs,Z},{.36,.36,.39}));
   }
  }
  // One stable pedestrian per crossing, using the same pose, capsule and recovery
  // pool as other walkers. Never take a Mass entity away from its ZoneGraph lane.
  G.Id=Yayalar.Num();
  auto& Yaya=Yayalar.Add_GetRef(FYaya{FVector(X+Sag+62,Y+86,10),FVector::ZeroVector,-1,180,.2f,1,-1,G.Id%4});
  Yaya.GecitNo=Gecitler.Num()-1;
  Yaya.Aci=180;
  Yaya.Tur=1;
 }
 IsikGuncelle(0);
}

void AKuryeSokak::IsikGuncelle(float Dt)
{
 for(auto& G:Gecitler)
 {
  G.Faz=FMath::Fmod(G.Faz+Dt,Gecit::Dongu);
  const int Renk=G.Faz>=Gecit::Kirmizi?Gecit::Dur:G.Faz>=14?Gecit::Hazir:Gecit::Git;
  if(G.Renk==Renk)continue;
  G.Renk=Renk;
  for(int J=0;J<3;++J)G.Lamba[J]->SetVisibility(Renk==J);
 }
}

double AKuryeSokak::IsikMesafesi(double Y,double Hiz) const
{
 for(const auto& G:Gecitler)
 {
  const double On=Y-G.Y-Gecit::Cizgi-226;
  if(On<0 || On>2400)continue;
  // Finish an already committed approach on amber. Leave room for the
  // front bumper and the suspension under both Chaos and kinematic braking.
  if(G.Renk==Gecit::Dur || G.Yuruyor ||
     (G.Renk==Gecit::Hazir && On>Hiz*Hiz/680+35))return On-100;
 }
 return 4000;
}

void AKuryeSokak::CizgiKontrol(FVector A,FVector B,AKuryeGameMode* GM)
{
 // Called only on swept motion, never on respawn or waypoint teleports.
 YeniCizgi(A,B,GM);
 if(A.Y==B.Y)return;
 const int Yon=A.Y>B.Y?1:-1;
 for(auto& G:Gecitler)
 {
  const double Stop=G.Y+Yon*Gecit::Cizgi;
  const double Once=(A.Y-Stop)*Yon,Son=(B.Y-Stop)*Yon;
  if(Son>160 && Son<1500 && Gecit::Yolda(B))G.Yaklasti=true;
  if(Once<=0 || Son>0 || !Gecit::Yolda(FMath::Lerp(A,B,Once/(Once-Son))))continue;
  G.Yaklasti=false;
  if(G.Renk==Gecit::Dur)GM->Kural(-AKuryeGameMode::KirmiziCezasi);
 }
}

bool AKuryeSokak::IsiktaBekliyor() const
{
 if(YeniBekleme())return true;
 for(const auto& G:Gecitler)
  if(G.Renk==Gecit::Dur && G.Bekleme>0 && G.Bekleme<=9)return true;
 return false;
}

void AKuryeSokak::GecitteYuru(FYaya& Y,float Dt,FVector P,AKuryeMotor* M)
{
 auto& G=Gecitler[Y.GecitNo];
 const double D=FMath::Abs(P.Y-G.Y);
 if(D>1800)G.Yaklasti=false;
 const bool Durdu=G.Yaklasti && D>=Gecit::Cizgi && D<=875 && Gecit::Yolda(P)
  && M->GetSpeedKmh()<1 && (P.Y-G.Y)*M->GetActorForwardVector().Y<0;
 G.Bekleme=Durdu?G.Bekleme+Dt:0;
 if(G.Renk!=Gecit::Dur && G.Bekleme>9)G.Yaklasti=false;
 if(!G.Yuruyor)
 {
  Y.Aci=FMath::FixedTurn(Y.Aci,Y.Yon<0?180.f:0.f,Dt*160);
  if(G.Renk!=Gecit::Dur || G.Faz>Gecit::Dongu-7 || D<Gecit::Cizgi ||
     (D<1500 && Gecit::Yolda(P) && G.Bekleme<.65f))return;
  for(const auto& V:Araclar)
  {
   if(V.Park)continue;
   const double Kalan=V.Kutu->GetComponentLocation().Y-G.Y;
   if(Kalan>-365 && Kalan<385+FMath::Max(0.,V.Hiz)*1.3)return;
  }
  G.Yuruyor=true;
  Y.Tur=0;
  if(G.Bekleme>=.65f && !G.Odendi)
  {
   G.Odendi=true;
   GetWorld()->GetAuthGameMode<AKuryeGameMode>()->Kural(AKuryeGameMode::YolBonusu);
  }
 }
 const FVector Hedef(Yol(G.Y)+(Y.Yon<0?-360:Gecit::Sag(G.Y)+62),G.Y+86,10);
 const FVector Eski=Y.P;
 Y.P=FMath::VInterpConstantTo(Y.P,Hedef,Dt,Y.Hiz);
 Y.P.Z=Zemin(Y.P);
 Y.Evre=FMath::Frac(Y.Evre+FVector::Dist2D(Eski,Y.P)/128);
 if(FVector::DistSquared2D(Y.P,Hedef)<4)
 {
  G.Yuruyor=false;
  Y.Yon=-Y.Yon;
  Y.Tur=1;
 }
}
