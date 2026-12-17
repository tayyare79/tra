#include "KuryeSes.h"
#include "SehirAyar.h"
#include "ProceduralMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Engine/StaticMesh.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkeletalMeshComponent.h"

namespace Korfez
{
constexpr double Su=-69.5,Tur=154.,Bekle=44.;
constexpr int Donanim=3;
struct FSeyir
{
 FVector Yer;
 double Bas;
 double Bag=0,Kopru=0,Faz=0;
};
static FSeyir Sefer(int I,double T)
{
 using namespace SehirAyar;
 // Retain v9's open-water ellipse and phase. Both new hulls face local +X.
 if(I==2)
 {
  double A=3.25+2*UE_DOUBLE_PI*T/Devir;
  return {{Acik+En*FMath::Cos(A),-30000-Boy*FMath::Sin(A),Su},
   FMath::RadiansToDegrees(FMath::Atan2(-Boy*FMath::Cos(A),-En*FMath::Sin(A)))};
 }
 const double P=FMath::Fmod(T+Tur*4+(I==0?3.:1.),Tur);
 const double U=FMath::Clamp((P-Bekle)/(Tur-Bekle),0.,1.);
 // Ease in and out only over the first and last 18 percent of the circuit.
 constexpr double Rampa=.18;
 const double K=U<Rampa?U*U/(2*Rampa):U>1-Rampa?1-Rampa-FMath::Square(1-U)/(2*Rampa):U-Rampa*.5;
 const double A=2*UE_DOUBLE_PI*K/(1-Rampa),C=FMath::Cos(A),S=FMath::Sin(A);
 const double H=FMath::SmoothStep(.2,2.1,P)*(1-FMath::SmoothStep(41.9,43.8,P));
 const double G=FMath::SmoothStep(2.4,5.6,P)*(1-FMath::SmoothStep(38.5,41.6,P));
 if(I==0)
 {
  // Konak: stern first into the landing, bow out into open water.
  return {{9180+7270*(1-C),-60045+1010*(1-C)+176*S*(1-C),Su},8.2*(1-C),H,G,P};
 }
 // Alongside Alsancak. Hold the bow parallel for the final metres.
 const double Heading=90.-FMath::RadiansToDegrees(FMath::Atan2(6190*S,8210*C))*FMath::SmoothStep(0.,.131,1-C);
 return {{9745+6190*(1-C),-14275+8210*S,Su},Heading,H,G,P};
}
static double Dalga(FVector Q,double T)
{
 return 6.1*FMath::Sin(Q.X*.00205+Q.Y*.00128-1.66*T)
       +3.3*FMath::Cos(Q.X*.00093-Q.Y*.00227-1.24*T);
}
static FTransform Denge(const FSeyir& D,double T)
{
 FVector X=FRotator(0,D.Bas,0).Vector(),Y(-X.Y,X.X,0);
 double A=Dalga(D.Yer+X*1620,T),B=Dalga(D.Yer-X*1620,T);
 double L=Dalga(D.Yer-Y*457,T),R=Dalga(D.Yer+Y*457,T);
 double S=1-.69*D.Bag;
 return FTransform(FRotator(S*(A-B)*.01768,D.Bas,S*(L-R)*.06269),
  D.Yer+FVector(0,0,(A+B+L+R)*.25*S));
}
static FVector Baba(int I,int J)
{
 if(I==1)return {8867.,J==0?-13645.:J==1?-14215.:-12350.,J==0?54.:88.};
 return {J==0?8980.:J==1?7590.:10720.,-60812.,J==0?85.:116.};
}
static FVector Borda(int I,int J)
{
 if(I==1)return {J==0?630.:J==1?-365.:1370.,J==0?588.:594.,J==0?181.:225.};
 return {J==0?-200.:J==1?-1240.:1190.,J==0?-469.:-458.,J==0?171.:201.};
}
static FTransform Uzat(FVector A,FVector B,double K)
{
 return FTransform((B-A).Rotation(),A,FVector(FVector::Distance(A,B)*.01*K,1,1));
}
static double Hiz(int I,double T)
{
 return FVector::Distance(Sefer(I,T-.08).Yer,Sefer(I,T+.08).Yer)/.16;
}
// The foam follows the hull's past track, including the turn. The overlapping
// crest strips and flecks drift outwards and sink before the boat comes to rest.
static void IzYap(UProceduralMeshComponent* M,int I,double T)
{
 const double V=Hiz(I,T),S=FMath::SmoothStep(24.,423.,V);
 if(S<.006)
 {
  if(M->IsVisible())M->SetVisibility(false);
  return;
 }
 if(!M->IsVisible())M->SetVisibility(true);
 TArray<FVector> Vtx;
 TArray<FVector> N;
 TArray<FVector2D> UV;
 TArray<FColor> Ton;
 TArray<int32> Ind;
 auto Dort=[&](FVector A,FVector B,FVector C,FVector D,double W)
 {
  int J=Vtx.Num();
  Vtx.Append({A,B,C,D});
  auto Ucgen=[&](int X,int Y,int Z)
  {
   const bool Yukari=(((Vtx[Y]-Vtx[X])^(Vtx[Z]-Vtx[X])).Z>0);
   Ind.Append({X,Yukari?Z:Y,Yukari?Y:Z});
  };
  Ucgen(J,J+1,J+2);Ucgen(J,J+2,J+3);
  for(int K=0;K<4;K++)
  {
   N.Add(FVector::UpVector);
   const FVector P=Vtx[J+K];
   UV.Emplace(P.X*.01+T*.24,P.Y*.01-T*.11);
   Ton.Emplace(FMath::Clamp(FMath::RoundToInt(255.*W),0,255),K<2?0:255,214,255);
  }
 };
 const bool Geri=I==0 && Sefer(I,T).Faz>(Tur+Bekle)*.5;
 constexpr int Adet=55;
 FVector Y0[Adet+1],O[Adet+1];
 for(int K=0;K<=Adet;K++)
 {
  double U=double(K)/Adet;
  FSeyir D=Sefer(I,T-U*6.91);
  FVector X=FRotator(0,D.Bas,0).Vector()*(Geri?-1:1);
  Y0[K]=FVector(-X.Y,X.X,0);
  O[K]=D.Yer-X*(I==0?1890:1870)+FVector(0,0,4.6+2*FMath::Sin(5*T+K*.69));
 }
 for(int Yan:{-1,1})
 {
  for(int Iz=0;Iz<4;Iz++)
  {
   const double Start=Iz<2?(I?419.:116.):(I?552:410);
   auto Pt=[&](int K,int Kol)
   {
    double U=double(K)/Adet;
    double A=K*.762-T*3.53+Iz+Yan;
    double Nokta=Start+U*(Iz<2?191:1061)+FMath::Sin(A)*31+FMath::Sin(A*3.33)*27;
    const double Gen=(Iz%2?74.:183.)*(1.-.79*U)*(.88+.39*FMath::Sin(A*1.8))*S;
    return O[K]+Y0[K]*(Yan*(Nokta+Kol*Gen))+FVector(0,0,Iz*1.04);
   };
   for(int K=0;K<Adet;K++)
   {
    double U=double(K)/Adet;

    Dort(Pt(K,-1),Pt(K+1,-1),Pt(K+1,1),Pt(K,1),S*(1-U)*(Iz%2?.85:.421));
   }
  }
  // A shorter diverging bow wave breaks alongside the flared waterline.
  auto D=Sefer(I,T);
  FVector X=FRotator(0,D.Bas,0).Vector()*(Geri?-1:1),Y=Y0[0]*Yan;
  for(int J=0;J<135;J++)
  {
   double U=FMath::Frac(J*.618034+T*.187);
   double H=FMath::Sin(7.7*J+T*2),W=(.52+.39*FMath::Cos(J*31.43))*S;
   FVector A=D.Yer+X*(1790-3880*U)+Y*((I?456.:233.)+FMath::Sqrt(U)*(I?311.:494.)+H*48.);
   A.Z+=5.+W*(31+H*18)*(1.-U);
   Dort(A,A-X*(97*W)-Y*38,A-X*119-Y*6,A-X*73+Y*34,W);
  }
 }
 M->CreateMeshSection(0,Vtx,Ind,N,UV,Ton,{},false);
}
}
void AKuryeSes::DenizKur()
{
 auto Tekne=[&](FString Ad)
 {
  auto* Model=LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/Genis/")+Ad+TEXT(".")+Ad));
  auto* C=NewObject<UStaticMeshComponent>(this);
  if(ensure(Model))C->SetStaticMesh(Model);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  C->SetGenerateOverlapEvents(false);C->SetCanEverAffectNavigation(false);
  C->SetCastShadow(false);C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);
  C->RegisterComponent();return C;
 };
 Bagli=Tekne("Klasik");Katamaran=Tekne("Katamaran");Seyreden=Tekne("Katamaran");
 for(int I=0;I<3;I++)
 {
  if(I<2)
  {
   for(const TCHAR* Ad:{TEXT("Kopru"),TEXT("Halat"),TEXT("Halat")})IskeleTakimi.Add(Tekne(Ad));
   // Share the walk cycle already used in the streets. Only tick the visible
   // crossings, with no collision, navigation, reactions or crowd membership.
   for(int J=0;J<3;J++)
   {
    FString N=FString::Printf(TEXT("Yaya%d"),(I+J)%4);
    auto* YolcuModeli=NewObject<USkeletalMeshComponent>(this);
    YolcuModeli->SetSkeletalMeshAsset(LoadObject<USkeletalMesh>(nullptr,*("/Game/Fab/V5/"+N+"."+N)));
    auto* Anim=LoadObject<UAnimSequence>(nullptr,*("/Game/Fab/V5/"+N+"_Anim."+N+"_Anim"));
    YolcuModeli->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    YolcuModeli->SetGenerateOverlapEvents(false);YolcuModeli->SetCanEverAffectNavigation(false);
    YolcuModeli->SetAffectDistanceFieldLighting(false);YolcuModeli->SetAffectDynamicIndirectLighting(false);
    YolcuModeli->SetCastShadow(false);YolcuModeli->RegisterComponent();
    if(Anim){YolcuModeli->PlayAnimation(Anim,false);YolcuModeli->SetPlayRate(0);}
    Adimlar.Add(Anim);Yolcular.Add(YolcuModeli);
   }
  }
  auto* C=NewObject<UProceduralMeshComponent>(this);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetCanEverAffectNavigation(false);
  C->SetCastShadow(false);C->SetGenerateOverlapEvents(false);
  C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);
  C->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/Pruva.Pruva")));
  C->RegisterComponent();
  Kopuk.Add(C);
 }
 DenizIlerle(0);
 if(FParse::Param(FCommandLine::Get(),TEXT("T38VapurTest")))DenizKontrol();
}
void AKuryeSes::DenizIlerle(double T)
{
 using namespace Korfez;
 if(Kopuk.Num()!=3)return;
 for(int I=0;I<3;I++)
 {
  FSeyir D=Sefer(I,T);
  FTransform M=Denge(D,T);
  auto* C=I==0?Bagli.Get():I==1?Katamaran.Get():Seyreden.Get();
  C->SetWorldTransform(M);
  IzYap(Kopuk[I],I,T);
  if(I==2)continue;
  for(int J=0;J<Donanim;J++)
  {
   auto* B=IskeleTakimi[I*Donanim+J].Get();
   double U=J==0?D.Kopru:D.Bag;
   B->SetVisibility(U>.001);
   if(U>.001)B->SetWorldTransform(Uzat(Baba(I,J),M.TransformPosition(Borda(I,J)),U));
  }
  for(int J=0;J<3;J++)
  {
    int No=I*3+J;
    auto* B=Yolcular[No].Get();
    double P=D.Faz-6.-J*3.64;
    const bool Gidis=P>=16;
    if(Gidis)P-=16;
    bool Acik=P>=0 && P<4.8 && D.Kopru>.999 && Adimlar[No];
    if(Acik!=B->IsVisible()){B->SetVisibility(Acik);B->SetComponentTickEnabled(Acik);}
    if(!Acik)continue;
    FVector Kiyi=Baba(I,0),Kapak=M.TransformPosition(Borda(I,0));
    FVector Yon=(Kapak-Kiyi).GetSafeNormal2D();
    double Mesafe=FVector::Distance(Kiyi,Kapak);
    double Yol=(Gidis?1-P/4.8:P/4.8)*(Mesafe+167.)-103.;
    FVector Yer=FMath::Lerp(Kiyi,Kapak,FMath::Clamp(Yol/Mesafe,0.,1.));
    Yer+=Yon*(FMath::Min(0.,Yol)+FMath::Max(0.,Yol-Mesafe));
    Yer.Z+=3;
    B->SetWorldTransform(FTransform(FRotator(0,Yon.Rotation().Yaw+(Gidis?180:0),0),Yer,FVector(.936+.028*J)));
    B->SetPosition(Adimlar[No]->GetPlayLength()*30.f*FMath::Frac(P*(Mesafe+167.)/(4.8*128.))/588.f,false);
  }
 }
}
#if WITH_EDITOR
FVector AKuryeSes::IskeleKonum(int I)const
{
 return (I==0?Bagli.Get():I==1?Katamaran.Get():Seyreden.Get())->GetComponentLocation();
}
#endif
void AKuryeSes::DenizKontrol()
{
 using namespace Korfez;
 int Hata=0;
 for(int I=0;I<2;I++)
 {
  const auto* Gemi=I?Katamaran.Get():Bagli.Get();
  int BagliKare=0,Hareket=0;
  double Min=1e6,Max=0,Yalpa=0,Egilim=0;
  for(int J=0;J<=9240;J++)
  {
   double T=J/60.;
   auto D=Sefer(I,T);
   const FTransform M=Denge(D,T);
   const double V=Hiz(I,T);
   Max=FMath::Max(Max,V);
   Yalpa=FMath::Max(Yalpa,FMath::Abs(M.Rotator().Roll));
   Egilim=FMath::Max(Egilim,FMath::Abs(M.Rotator().Pitch));
   if(D.Bag>.01 && V>.01)++Hata;
   if(D.Kopru>.01 && D.Bag<.999)++Hata;
   if(D.Kopru>.999)++BagliKare;
   if(V>210)++Hareket;
   for(int S:{-1,1})for(int K:{-1,1})
   {
    FVector Q=M.TransformPosition(FVector(S*(I?1977.:2180.),K*(I?608.:493.),222));
    Min=FMath::Min(Min,I?Q.X-8961.:Q.Y+60790.);
    if(!I && Q.X<6150)Hata++;
   }
   if(FVector::Dist2D(D.Yer,Sefer(2,T).Yer)<4800)Hata++;
  }
  if(!Gemi->GetStaticMesh() || Min<1 || Yalpa<.1 || Yalpa>1.5 || Egilim<.05 || Egilim>.5 || !BagliKare || !Hareket)Hata++;
  UE_LOG(LogTemp,Display,TEXT("F3 YANASMA iskele=%s ornek=9241 gecis=%d seyir=%d hiz=%.2f aciklik=%.2f yalpa=%.3f bas=%.3f"),
    I?TEXT("Alsancak"):TEXT("Konak"),BagliKare,Hareket,Max,Min,Yalpa,Egilim);
 }
 for(double T:{-34.,-4.,.3,7.,21.,39.,74.,113.})
 {
  DenizIlerle(T);
  for(int I=0;I<2;I++)
  {
   auto* B=IskeleTakimi[I*Donanim].Get();
   const auto D=Sefer(I,T);
   auto* M=I?Katamaran.Get():Bagli.Get();
   if(B->IsVisible()!=(D.Kopru>.001) || Kopuk[I]->IsVisible()!=(FMath::SmoothStep(24.,423.,Hiz(I,T))>=.006))Hata++;
   if(B->IsVisible() && D.Kopru==1 && FVector::Dist(B->GetComponentTransform().TransformPosition({100,0,0}),M->GetComponentTransform().TransformPosition(Borda(I,0)))>.1)Hata++;
   if(T==7. && (!IskeleTakimi[I*Donanim+1]->IsVisible() || !Yolcular[I*3]->IsVisible() || Kopuk[I]->IsVisible()))Hata++;
  }
 }
 if(FVector::Dist2D(Sefer(2,0).Yer,Sefer(2,SehirAyar::Devir).Yer)>.01)Hata++;
 UE_LOG(LogTemp,Display,TEXT("F3 DENIZ devir=%.0f hata=%d"),SehirAyar::Devir,Hata);
 DenizIlerle(0);
}
