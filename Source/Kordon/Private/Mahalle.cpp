#include "KuryeSokak.h"
#include "EngineUtils.h"
#include "Engine/DirectionalLight.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/SkyLight.h"
#include "GenisTablo.h"
#include "ProceduralMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"

// The close modules are instanced. Solid footprints, roofs and public surfaces
// are independent of instance visibility, including during teleports.
namespace Izmir
{
#include "Esnaf.inl"
#include "T41Veri.inl"
struct FParsel
{
 TArray<FVector> V,N;
 TArray<FVector2D> UV;
 TArray<int32> T;
 TArray<FColor> C;
 void Yuz(FVector A,FVector B,FVector D,uint32 R,int Etiket=255,const FVector* E=nullptr)
 {
  const FVector Normal=((B-A)^(D-A)).GetSafeNormal();
  if(Normal.IsNearlyZero())return;
  int J=V.Num();
  auto Gir=[&](FVector Q)
  {
   V.Add(Q);N.Add(Normal);
   UV.Add(FMath::Abs(Normal.Z)>.5?FVector2D(Q.X*.01,Q.Y*.01):FVector2D((Q|(B-A).GetSafeNormal())*.01,Q.Z*.01));
   const FLinearColor Ton=FLinearColor::FromSRGBColor(FColor(R>>16,R>>8,R));
   C.Add(FColor(FMath::Max(1,FMath::RoundToInt(Ton.R*255)),FMath::Max(1,FMath::RoundToInt(Ton.G*255)),FMath::Max(1,FMath::RoundToInt(Ton.B*255)),Etiket));
  };
  Gir(A);Gir(B);Gir(D);T.Append({J,J+2,J+1});
  if(E){Gir(*E);T.Append({J,J+3,J+2});}
 }
 void Dort(FVector A,FVector B,FVector D,FVector E,uint32 R,int Etiket=255){Yuz(A,B,D,R,Etiket,&E);}
 void Cita(FVector A,FVector B,double W,double H,uint32 R,int Etiket=255)
 {
  FVector D=Veri::Sag((B-A).GetSafeNormal2D())*W*.5,Z(0,0,H);
  Dort(A-D,B-D,B-D+Z,A-D+Z,R,Etiket);
  Dort(B+D,A+D,A+D+Z,B+D+Z,R,Etiket);
  Dort(A-D+Z,B-D+Z,B+D+Z,A+D+Z,R,Etiket);
  Dort(A+D,A-D,A-D+Z,A+D+Z,R,Etiket);
  Dort(B-D,B+D,B+D+Z,B-D+Z,R,Etiket);
 }
 // t41: atlas dörtgeni. UV açık verilir; renk doğrusal çarpandır (128 = 1).
 void Atlas(FVector A,FVector B,FVector D,FVector E,FVector2D U0,FVector2D U1,FColor Ton)
 {
  const int J=V.Num();
  const FVector Normal=((B-A)^(D-A)).GetSafeNormal();
  V.Append({A,B,D,E});N.Append({Normal,Normal,Normal,Normal});
  UV.Append({U0,FVector2D(U1.X,U0.Y),U1,FVector2D(U0.X,U1.Y)});
  C.Append({Ton,Ton,Ton,Ton});
  T.Append({J,J+2,J+1,J,J+3,J+2});
 }
 void Direk(FVector Q,double W,double H,uint32 R)
 {
  Cita(Q-FVector(W*.5,0,0),Q+FVector(W*.5,0,0),W,H,R);
 }
 void Kur(AActor* Owner,UMaterialInterface* Mat,int Max,bool Golge)
 {
  if(!V.Num())return;
  auto* M=NewObject<UProceduralMeshComponent>(Owner);
  M->SetupAttachment(Owner->GetRootComponent());
  M->SetCanEverAffectNavigation(false);
  M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  M->SetGenerateOverlapEvents(false);M->SetCastShadow(Golge);
  M->SetAffectDistanceFieldLighting(false);
  M->SetAffectDynamicIndirectLighting(false);
  M->SetMaterial(0,Mat);
  if(Max)M->SetCullDistance(Max);
  M->CreateMeshSection(0,V,T,N,UV,C,{},false);
  M->RegisterComponent();
 }
};
}
#include "T49.inl"
#include "Components/SkyAtmosphereComponent.h"

void AKuryeSokak::MahalleKur()
{
 using namespace Izmir::Veri;
 using namespace Izmir;
 // Retain the existing sun and skylight. Keep the midday and the two
 // inspection exposures on the same material and colour response.
 const bool Gece=FParse::Param(FCommandLine::Get(),TEXT("T38Gece"));
 const bool Aksam=FParse::Param(FCommandLine::Get(),TEXT("T38Aksam"));
 for(TActorIterator<ADirectionalLight> I(GetWorld());I;++I)
 {
  auto* L=I->GetComponentByClass<UDirectionalLightComponent>();
  if(!L)continue;
  I->SetActorRotation(FRotator(Gece?-25.:Aksam?-7.:-22.5,Gece||Aksam?147.:141.,0));
  L->SetUseTemperature(true);
  L->SetTemperature(Gece?8700.f:Aksam?4100.f:5110.f);
  L->SetIntensity(Gece?5.f:Aksam?19500.f:62000.f);
 }
 for(TActorIterator<ASkyLight> I(GetWorld());I;++I)
 {
  auto* L=I->GetComponentByClass<USkyLightComponent>();
  if(L)L->SetIntensity(Gece?1.65f:Aksam?.96f:1.28f);
 }
 auto* Renk=NewObject<UPostProcessComponent>(this);
 Renk->SetupAttachment(RootComponent);
 Renk->bUnbound=true;
#if PLATFORM_MAC
 // Normal play previously used no Lumen reflections. Trace the polished
 // facade glass, keeping diffuse plaster and stone on the probe gather.
 if(!FParse::Param(FCommandLine::Get(),TEXT("Sinematik")))
 {
  Renk->Settings.bOverride_LumenMaxRoughnessToTraceReflections=true;
  Renk->Settings.LumenMaxRoughnessToTraceReflections=.15f;
 }
#endif
 Renk->Settings.bOverride_ColorSaturation=true;
 Renk->Settings.ColorSaturation=FVector4(1.,1.,1.,Gece||Aksam?.89:.945);
 if(!Gece && !Aksam)
 {
  for(TActorIterator<ASkyAtmosphere> Sky(GetWorld());Sky;++Sky)
   Sky->GetComponent()->SetSkyLuminanceFactor(FLinearColor(1.21f,1.60f,2.26f));
  auto& P=Renk->Settings;
#if !PLATFORM_WASM
  // Keep the green channel above clipping on saturated fabrics under
  // the warm key light and the blue indirect light in the desktop tonemapper.
  P.ColorSaturation=FVector4(1.,.84,1.,.945);
#endif
  P.bOverride_ColorContrast=true;
  P.ColorContrast=FVector4(1.,1.,1.,1.055);
  P.bOverride_ColorGainShadows=true;
  P.ColorGainShadows=FVector4(.944,.985,1.065,1.);
  P.bOverride_AutoExposureBias=true;P.AutoExposureBias=.19f;
  P.bOverride_BloomIntensity=true;P.BloomIntensity=.105f;
  P.bOverride_VignetteIntensity=true;P.VignetteIntensity=0.f;
 }
 if(Gece)
 {
  Renk->Settings.bOverride_AutoExposureMinBrightness=true;
  Renk->Settings.AutoExposureMinBrightness=.6f;
 }
 Renk->RegisterComponent();
 FRandomStream R(3842);
 const bool Plan=FParse::Param(FCommandLine::Get(),TEXT("T38Ust"));
 auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/Yuzey.Yuzey"));
 if(!ensure(Mat))Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Sokak/Kumas.Kumas"));
 TMap<FString,TArray<FTransform>> Paket;
 TMap<FString,int> Uzak;
 auto Koy=[&](FString Ad,FVector Q,double T,FVector Boy=FVector(1),int Metre=160)
 {
  if((Ad==TEXT("Ilan") || Ad==TEXT("Menu")) && Paket.FindOrAdd(Ad).ContainsByPredicate(
   [Q](const FTransform& V){return FVector::DistSquared2D(Q,V.GetLocation())<1000.*1000.;}))return;
  Paket.FindOrAdd(Ad).Emplace(FRotator(0,T,0),Q,Boy);
  Uzak.Add(Ad,Metre*100);
 };
 FParsel Tabanlar,Kabuk,Ufuk,Isaret;
 TMap<FIntPoint,FParsel> Pencereler;
 TMap<FIntPoint,FParsel> SokakDetay;
 auto Detayli=[&](FVector Q)->FParsel&{return SokakDetay.FindOrAdd(FIntPoint(FMath::FloorToInt(Q.X/12800),FMath::FloorToInt(Q.Y/12800)));};
 const uint32 Boya[]={0x53565a,0xa69e90,0x686867,0xaaa499,0x606943,0x928b79,0xa7a494,0x44778a,0x356273,0x287e9c,0xdfd9ca,0xc3bcb1};
 const double Kotlar[]={14,14,14,18,12.9,8.8,13.58,13.64,-70,14.64,14.81,12.61};
 for(auto& Z:Izmir::Veri::Zemin)
 {
  int K=Z[6];double H=Kotlar[K];
  Tabanlar.Yuz(P(Z,H),P(Z+2,H),P(Z+4,H),Boya[K],K==1?125:K==3 || K==6 || K==11?110:K==0 || K==2?26:255);
 }
 // Distant land continues under the silhouette on the east and at Konak.
 Tabanlar.Dort({-440000,-420000,-79},{140000,-420000,-79},{140000,390000,-79},{-440000,390000,-79},0x4b737a);
 // A distant ridge beyond the south/east backdrop, with a lower second fold.
 for(int I=0;I<96;I++)
 {
  auto Etek=[](int J,double R,double H)
  {
   double T=J*UE_TWO_PI/96;
   // The real opposite shore is in front of the new ridge. Keep the
   // backdrop behind all three rows even when viewed along the shoreline.
   const double Katman=FMath::SmoothStep(-.24,.13,FMath::Cos(T));
   R*=1+1.52*Katman;
   if(H>0)H*=1+.48*Katman;
   return FVector(R*FMath::Cos(T)-12500,R*FMath::Sin(T)-22800,H);
  };
  auto Sirt=[&](int J){return Etek(J,278000.+22000*FMath::Sin(J*.89),
   10500+5900*FMath::Sin(J*.36)+2600*FMath::Cos(J*.79)+1890*FMath::Cos(J*2.32));};
  int J=(I+1)%96;
  Ufuk.Dort(Etek(I,198000,-120),Etek(J,198000,-120),Sirt(J),Sirt(I),I%3?0x758087:0x78858b);
 }
 // Break up the commercial waterfront with long warehouse roof lines.
 int Hol=0;
 for(auto& AmbarSatir:Ambar)
 {
  FVector A=P(AmbarSatir,9),B=P(AmbarSatir+2,9),X=(B-A).GetSafeNormal2D(),Y=Sag(X);
  FVector U=Y*435,Z(0,0,763+173*(Hol%2));
  Ufuk.Cita(A+U,B+U,870,Z.Z,Hol%2?0x979a96:0xb6b4a8);
  Ufuk.Cita(A+U+Z,B+U+Z,934,28,0x6e7477);
  for(int J=0;J<12;J++)
  {
   FVector P0=A+X*(28+J*254)+Y*875+FVector(0,0,510);
   Ufuk.Cita(P0,P0+X*219,8,139,0x476674);
   if(J%3==0)Ufuk.Cita(P0-FVector(0,0,510),P0+X*348-FVector(0,0,510),7,388,0x5e6565);
  }
  for(int J:{-1,1})
  {
   FVector L=J<0?A-X*5:B+X*5;
   Ufuk.Cita(L+Y*33,L+Y*835,8,62,0x655646);
   Ufuk.Cita(L+Y*58+FVector(0,0,504),L+Y*796+FVector(0,0,504),9,123,0x4b5f62);
  }
  ++Hol;
 }
 const uint32 Sandik[]={0x4c6974,0x995740,0xc3baa2,0x6a8178,0x823f34};
 for(auto& F:Yuk)
 {
  FVector X=Yon(F[2]),Y=Sag(X);
  for(int I=0;I<F[3];I++)
  {
   FVector Q=P(F,8+I*252.);
   Ufuk.Cita(Q-X*481,Q+X*481,268,250,Sandik[(I+(F[0]&15))%5]);
   auto& Metal=Detayli(Q);
   for(int J:{-1,1})
   {
    for(int N=-9;N<10;N++)Metal.Direk(Q+Y*(135*J)+X*(49*N),5,250,0x576364);
    for(int N=-1;N<=1;N++)Metal.Direk(Q+X*(483*J)+Y*(N*103),6,250,0xb6ada2);
   }
  }
 }
 // KiyiHat has 18 planters from X=-2048 to 3348. Complete the
 // row up to the buildings and the water without an invisible extension.
 const double Son=Kiyi(-67100);
 auto Saksilar=[&](double A,double B)
 {
  const int N=FMath::CeilToInt((B-A)/300.);
  for(int I=0;I<N;++I)
  {
   const double X=FMath::Lerp(A,B,double(I)/N),U=FMath::Lerp(A,B,double(I+1)/N);
   Kabuk.Cita({X+2,-67100,8},{U-2,-67100,8},74,80,0x979389);
   Kabuk.Cita({X+5,-67100,78},{U-5,-67100,78},62,35,0x536337);
  }
 };
 Saksilar(-2400,-2050);
 Saksilar(3350,Son);
 Engel("Set",(Son-2400)/2,-67100,(Son+2400)/2,37,113);
 // The pier stands 40 cm above the promenade. Cap the exposed edge
 // along the same surveyed segments as the quay collision.
 for(int Y=-11300;Y>-14500;Y-=200)
 {
  FVector A(Kiyi(Y),Y,10),B(Kiyi(Y-200),Y-200,10);
  Kabuk.Cita(A,B,54,70,0x97958d);
  Kabuk.Cita(A+FVector(0,0,70),B+FVector(0,0,70),54,6,0xe2b455);
 }
 Taban(-32000,-17000,32000,45000,9);
 // t41: bordür zincirleri ardışık satırlardır. Köşeler gönyeli örülür; kutu yerine
 // üst yüz ve iki yan yüz. Kıvrımlarda taşlar kendiliğinden kısalır.
 const int SinirAdet=UE_ARRAY_COUNT(Sinir);
 int BordurTas=0;
 for(int SinirNo=0;SinirNo<SinirAdet;SinirNo++)
 {
  const auto& D=Sinir[SinirNo];
  int K=D[4];FVector A=P(D,13),B=P(D+2,13);
  double L=FVector::Dist2D(A,B);
  if(L<2)continue;
  FParsel& Y=Detayli(A);
  if(K==0)
  {
   const FVector U=(B-A)/L,N=Sag(U);
   auto Gonye=[&](int J,bool Bas)->FVector
   {
    if(J<0 || J>=SinirAdet || Sinir[J][4]!=0)return N;
    const auto& Kom=Sinir[J];
    const bool Bagli=Bas?(Kom[2]==D[0] && Kom[3]==D[1]):(Kom[0]==D[2] && Kom[1]==D[3]);
    if(!Bagli)return N;
    FVector M=N+Sag((P(Kom+2)-P(Kom)).GetSafeNormal2D());
    const double Boy=M.Size();
    if(Boy<1.25)return N;
    M/=Boy;
    return M/FMath::Max(.6,M|N);
   };
   const FVector NA=Gonye(SinirNo-1,true),NB=Gonye(SinirNo+1,false);
   const int Adet=FMath::Clamp(FMath::CeilToInt(L/104),1,320);
   for(int I=0;I<Adet;I++,BordurTas++)
   {
    const FVector P0=FMath::Lerp(A,B,double(I)/Adet),P1=FMath::Lerp(A,B,(I+.984)/Adet);
    const FVector N0=(I==0?NA:N)*8,N1=(I==Adet-1?NB:N)*8,Z(0,0,6.1+((BordurTas+3)%5)*.36);
    // Yer yer kırık, çökük ve koyulaşmış bordür taşı.
    const uint32 Karma=uint32(D[0]*73856093)^uint32(D[1]*19349663)^uint32(I*83492791);
    const bool KirikTas=Karma%23==0,Koyu=Karma%9==1;
    const uint32 Ton=KirikTas?0x8a8377:Koyu?0x9d9689:(BordurTas+D[0])%7==0?0x8e877a:BordurTas%4?0xb7afa0:0xaaa69b;
    const FVector Zk=KirikTas?Z*.62:Z;
    const FVector a0=P0-N0,b0=P1-N1,c0=P1+N1,d0=P0+N0;
    Y.Dort(a0+Zk,b0+Zk,c0+Zk,d0+Zk,Ton,Koyu?212:255);
    Y.Dort(a0,b0,b0+Zk,a0+Zk,Ton,Koyu?212:255);
    Y.Dort(c0,d0,d0+Zk,c0+Zk,Ton,Koyu?212:255);
   }
   continue;
  }
  if(K==4){Tabanlar.Cita(A-FVector(0,0,140),B-FVector(0,0,140),48,170,0x8b8984);}
  if(K==1 || K==7)
  {
   Y.Cita(A,B,26,39,0x968c7e);
   Y.Cita(A+FVector(0,0,39),B+FVector(0,0,39),32,41,0x526038);
  }
  if(K==3)
  {
   Kabuk.Cita(A,B,43,388,0xb8b1a0);
   Kabuk.Cita(A+FVector(0,0,388),B+FVector(0,0,388),52,17,0x726d61);
  }
  if(K==9 || K==10)
  {
   bool Liman=K==9;
   double H=Liman?184:128;
   Y.Cita(A,B,21,26,Liman?0x92806e:0x7d8084);
   for(double T:{38.,H})Y.Cita(A+FVector(0,0,T),B+FVector(0,0,T),7,7,0x9a9ea3);
   int N=FMath::CeilToInt(L/21);
   for(int I=0;I<N;I++)
   {
    FVector Q=FMath::Lerp(A,B,double(I)/N);
    if(Liman && I%14==0)
    {
     Y.Direk(Q,44,211,0x9e5f48);
     Y.Direk(Q+FVector(0,0,211),51,9,0xcebaa3);
    }
    else Y.Direk(Q+FVector(0,0,24),I%10==0?7:3,H-11,0x888f93);
   }
  }
  if(K==2 || K==5)
  {
   double H=K==2?177:226;
   Y.Cita(A,B,24,33,0x898680);
   for(double T:{47.,H})Y.Cita(A+FVector(0,0,T),B+FVector(0,0,T),8,7,0x46514b);
   int N=FMath::CeilToInt(L/23);
   for(int I=0;I<N;I++)Y.Direk(FMath::Lerp(A,B,double(I)/N)+FVector(0,0,30),I%10==0?9:3,H-22,0x394345);
  }
  if(K==8)
  {
   int N=FMath::CeilToInt(L/145);
   for(int I=0;I<N;I++)Y.Direk(FMath::Lerp(A,B,double(I)/N),16,83,0x575a58);
  }
  Engel(K==3?"Duvar":"Sinir",(A.X+B.X)*.5,(A.Y+B.Y)*.5,L*.5+3,K==3?23:10,K==3?410:K==5?245:140,(B-A).Rotation().Yaw);
 }
 // No sites or units behind this single closed perimeter.
 auto& D=DuvarKapi[0];
 FVector Door=P(D,11),Axis=-Yon(D[2]*.01);
 Kabuk.Cita(Door-Axis*260,Door+Axis*260,33,390,0x606761);
 Engel("Duvar",Door.X,Door.Y,260,22,405,D[2]*.01);
 Koy("Levha1",Door+Sag(Axis)*24+FVector(0,0,191),D[2]*.01-90);
 // A facade shares its pigment, bay types and balcony depth, while individual
 // households have their own shades, laundry enclosures and air conditioners.
 const uint32 CepheRenk[][4]={
  {0xc6bca6,0xbfb397,0x9c9f91,0xd4c8ae},{0xb8a58b,0xafa695,0xcac3b4,0x99897c},
  {0x71887f,0x929b87,0x9a786a,0xc4ad89},{0xbe9886,0xcab299,0xaf9a86,0xa3a39a},
  {0xd1ae66,0xb58264,0xbf9861,0xb1765f},{0xe0d1ae,0xe5dcc6,0xc4cbbe,0xaebfbc},
  {0xb9a695,0xc2a592,0xb9998e,0x9d9a8d},{0xcac2af,0xada595,0xa6988e,0xb39781}};
 const uint32 Arka[]={0xae9e90,0x98908a,0xc0b5a5,0xb2a998,0x928b79};
 int KatSay=0,No=0,Ev=0,Klima=0,Cumba=0;
 // t41: eski binalar. Seviye Scripts/t41_sehir.py çıktısıdır (0 bakımlı ... 3 terk edilmiş).
 int T41Bina[4]={},T41Kepenk=0,T41Pencere=0,T41KlimaYok=0,T41EskiTabela=0,T41Canak=0,T38Canak=0,T41KirAzalan=0;
 TSet<int> T41Kablo,T38Kablo,T41Catlak,T38Catlak;
 // Kapalı dükkan: paslı kepenk, kasası ve yazısı silinmiş tabela.
 auto Kepenk=[&](FParsel& F,FVector Q,FVector U,FVector N,double Gen,int Tohum,bool Terk)
 {
  static const uint32 Sac[]={0x8b9690,0x7f8a8e,0x9a8f7d,0x6f7f86,0x86806f};
  static const uint32 Pano[]={0xa9a08f,0x9aa09d,0xa89a98,0x9ea090,0x8f959c};
  const double W=Gen*.5-17;
  const FVector Z(0,0,1),O=Q+N*5;
  F.Dort(O-U*W+Z*3,O+U*W+Z*3,O+U*W+Z*286,O-U*W+Z*286,Sac[Tohum%5]);
  for(int I=1;I<12;I++)F.Cita(O-U*W+Z*(3+I*23.5),O+U*W+Z*(3+I*23.5),2.2,1.3,0x4e5658);
  F.Cita(O-U*W+Z*3,O+U*W+Z*3,5,9,0x41484b);
  for(int Yan:{-1,1})F.Cita(O+U*(Yan*W)+Z*3,O+U*(Yan*(W+9))+Z*3,7,286,0x4a5053);
  F.Cita(O-U*(W+9)+N*4+Z*286,O+U*(W+9)+N*4+Z*286,17,27,0x555d60);
  // Pas akıntıları kasadan ve alt kenardan başlar.
  FRandomStream Z0(Tohum*977+13);
  for(int I=0;I<(Terk?4:2);I++)
  {
   const double X0=Z0.FRandRange(-W+6,W-6),G0=Z0.FRandRange(1.5,4.5),B0=Z0.FRandRange(25,120);
   const bool Ust=Z0.FRand()<.6;
   const FVector P0=O+N*.5+U*X0+Z*(Ust?286:3);
   F.Dort(P0-U*G0,P0+U*G0,P0+U*(G0*.3)+Z*(Ust?-B0:B0*.5),P0-U*(G0*.3)+Z*(Ust?-B0:B0*.5),I%2?0x6f5a48:0x7b6650);
  }
  F.Dort(O+N*3-U*(W+12)+Z*318,O+N*3+U*(W+12)+Z*318,O+N*3+U*(W+12)+Z*368,O+N*3-U*(W+12)+Z*368,Pano[(Tohum/5)%5],Terk?84:64);
  F.Cita(O+N*3-U*(W+12)+Z*314,O+N*3+U*(W+12)+Z*314,8,4,0x4b4d4c);
  if(Terk)
  {
   // Çapraz çakılmış iki tahta ve yarısı yırtılmış bir kağıt.
   F.Cita(O+N*3-U*(W-10)+Z*60,O+N*3+U*(W-10)+Z*190,3,15,0x7b6848);
   F.Cita(O+N*3.5-U*(W-10)+Z*205,O+N*3.5+U*(W-10)+Z*96,3,15,0x6f5d41);
   F.Dort(O+N*1.2+U*(W*.2)+Z*130,O+N*1.2+U*(W*.2+34)+Z*128,O+N*1.2+U*(W*.2+31)+Z*171,O+N*1.2+U*(W*.2+2)+Z*176,0xd8d2c0);
  }
  ++T41Kepenk;
 };
 // Kullanılmayan kat: karanlık boşluk, yıpranmış kasa; tahta çakılı, panjuru kapalı ya da camı kırık.
 auto TerkPencere=[&](FParsel& F,FVector Q,FVector U,FVector N,double Gen,double Kat,int Tohum,bool Cumba0)
 {
  const FVector Z(0,0,1);
  FRandomStream Z0(Tohum*613+7);
  auto Pencere=[&](FVector O,double W,double H,int Tur)
  {
   F.Dort(O-U*W,O+U*W,O+U*W+Z*H,O-U*W+Z*H,0x1a1d1f);
   for(int Yan:{-1,1})F.Direk(O+N*.6+U*(Yan*W),6,H,0x77705f);
   F.Cita(O+N*.6-U*(W+4)+Z*H,O+N*.6+U*(W+4)+Z*H,2.4,7,0x77705f);
   F.Cita(O+N*4-U*(W+9)-Z*8,O+N*4+U*(W+9)-Z*8,13,8,0x9b9588,64);
   if(Tur<4)
   {
    for(int I=0;I<3;I++)
    {
     const double H0=H*(.2+I*.27),E0=Z0.FRandRange(-9,9);
     F.Cita(O+N*2.6-U*(W+6)+Z*(H0-E0),O+N*2.6+U*(W+6)+Z*(H0+E0),2.6,Z0.FRandRange(12,16),I%2?0x7b6848:0x6c5a40);
    }
   }
   else if(Tur<6)
   {
    const uint32 Kanat=Tohum%2?0x4f6457:0x6b5b46;
    F.Dort(O+N*2-U*(W-2)+Z*3,O+N*2+U*(W-2)+Z*3,O+N*2+U*(W-2)+Z*(H-3),O+N*2-U*(W-2)+Z*(H-3),Kanat,64);
    for(int I=1;I<8;I++)F.Cita(O+N*2.4-U*(W-5)+Z*(H*I/8.),O+N*2.4+U*(W-5)+Z*(H*I/8.),1.4,1.6,0x33392f);
    F.Direk(O+N*2.6+Z*3,2.4,H-6,0x2e332b);
   }
   else if(Tur<8)
   {
    // Kırık cam: üst köşede kalan parça.
    F.Yuz(O+N*1.2-U*W+Z*H,O+N*1.2+U*(W*.5)+Z*H,O+N*1.2-U*W+Z*(H*.35),0x55636b);
    F.Yuz(O+N*1.2+U*W+Z*H,O+N*1.2+U*W+Z*(H*.55),O+N*1.2+U*(W*.3)+Z*H,0x4c5961);
    F.Direk(O+N*1.4,2.6,H,0x6f685a);
   }
   else
   {
    // Menteşesinden sarkmış tek kanat.
    F.Dort(O+N*3-U*W+Z*6,O+N*26-U*(W-18)+Z*2,O+N*26-U*(W-18)+Z*(H-12),O+N*3-U*W+Z*(H-4),0x5d6a55,64);
   }
   ++T41Pencere;
  };
  const double W=FMath::Min(Gen*.22,62.),H=FMath::Clamp(Kat*.5,110.,165.);
  if(Cumba0)
  {
   // Levanten evin ahşap cumbası: grileşmiş gövde, konsollar, üç dar pencere.
   const FVector O=Q+N*34+Z*24;
   const double Cw=FMath::Min(Gen*.5-14,104.);
   F.Cita(O-U*Cw,O+U*Cw,68,Kat*.9,0x7d7568,84);
   F.Cita(O-U*(Cw+7)+Z*(Kat*.9),O+U*(Cw+7)+Z*(Kat*.9),82,9,0x5f594f);
   F.Cita(O-U*(Cw+5)-Z*7,O+U*(Cw+5)-Z*7,76,7,0x6a6358);
   for(int Yan:{-1,1})F.Cita(Q+U*(Yan*(Cw-12))+N*4-Z*38,Q+U*(Yan*(Cw-12))+N*60+Z*16,9,10,0x645d52);
   for(int I=-1;I<=1;I++)Pencere(Q+N*69+U*(I*Cw*.62)+Z*70,Cw*.22,Kat*.48,(Tohum+I*3+12)%10);
   return;
  }
  Pencere(Q+N*3+Z*88,W,H,Tohum%10);
 };
 for(auto& B:Yapi)
 {
  // The 26-storey tower also uses residential heights in the compact map.
  const bool Kule=B[3]==26,Far=B[5]!=0;
  const double Boy=B[2],Kat=(Boy-395)/(B[3]-1);
  const int Tip=B[4],Kimlik=++Ev;
  FRandomStream Zar(182+Kimlik*314159);
  // Eski hesap yalnız rastgele akışı korumak için sürüyor.
  const int YasEski=Tip==5?159:Tip==6?230:Zar.RandRange(0,4)==0?167:Zar.RandRange(194,234);
  const int Sev=Far?0:Eskilik[Kimlik-1][0];
  // Hiçbir yakın bina t38'den temiz olmaz: kir, çatlak, kablo ve çanak eski yaş ile seviye
  // yaşının büyüğüne bağlıdır. Sıva dökülmesi yalnız E2 ve E3'te, ayrı etiket bandındadır
  // (56-70 eski püskü, 80-88 terk edilmiş); E0 ve E1 sağlam sıva bandında kalır.
  const int SevYas=Sev==0?156+(Kimlik*37)%23:Sev==1?185+(Kimlik*53)%21:240;
  const int YasKir=Far?YasEski:FMath::Max(YasEski,SevYas);
  const int Yas=Far?YasEski:Sev==2?56+(Kimlik*29)%15:Sev==3?80+(Kimlik*17)%9:YasKir;
  if(!Far && Sev<2 && Yas<YasEski)++T41KirAzalan;
  if(!Far)++T41Bina[Sev];
  FRandomStream Zar2(7741+Kimlik*92821);
  bool Santiyeli=false;
  for(auto& Yer:SantiyeYer)Santiyeli|=Yer[4]==Kimlik-1;
  uint32 Ton=Far?Arka[R.RandRange(0,4)]:CepheRenk[Tip][(Kimlik+Kimlik/11)%4];
  FParsel& Katman=Far?Ufuk:Kabuk;
  const uint32 YanTon=Izmir::T49::SideTone(B[0],B[1]);
  for(int J=0;J<B[1];J++)
  {
   auto& E=Cephe[B[0]+J];
   FVector A=P(E,7),V=P(E+2,7),U=(V-A).GetSafeNormal(),N=-Sag(U);
   const double L=FVector::Dist2D(A,V);
   if(L<1)continue;
   FVector M=(A+V)*.5;
   if(!Far)Engel("Bina",M.X,M.Y,L*.5+2,9,Boy,U.Rotation().Yaw);
   if(YanTon || Izmir::T49::SharedBack(B[0]+J))
   {
    // The fitted mesh includes its recessed backing and returns. A wall
    // on the collision plane would cover its glazing and fight the web LOD.
    if(!Izmir::T49::Replaced(B[0]+J))
     Katman.Dort(A,V,P(E+2,Boy),P(E,Boy),YanTon?YanTon:Ton,182);
    // Consume the whole building's shop records without instancing old
    // windows, shutters, downpipes or air conditioners on its bare sides.
    while(No<int(UE_ARRAY_COUNT(Vitrin)) && Vitrin[No][0]==B[0]+J)++No;
    continue;
   }
   FVector Bitis=P(E,Boy);
   Katman.Yuz(A,V,P(E+2,Boy),Ton,Far?255:Yas,&Bitis);
   FParsel& Cam=Pencereler.FindOrAdd(FIntPoint(FMath::FloorToInt(M.X/12800),FMath::FloorToInt(M.Y/12800)));
   if(Far)
   {
    // Horizontal window strips in the second row, before the skyline.
    if(B[5]==2)
    {
     const FVector N0=N*5;
     int Sira=FMath::Max(2,int(L/330));
     for(int K=0;K<B[3];K++)
     {
      FVector Z=N0+FVector(0,0,110+K*Kat);
      Cam.Dort(A+Z+U*56,V+Z-U*56,V+Z-U*56+FVector(0,0,148),A+Z+U*56+FVector(0,0,148),K==0?0x495057:0x65727a);
      for(int I=1;I<Sira;I++)
      {
       FVector W=FMath::Lerp(A,V,double(I)/Sira)+Z+N0;
       Cam.Dort(W-U*39,W+U*39,W+U*39+FVector(0,0,150),W-U*39+FVector(0,0,150),Ton);
      }
      if(K%2==0)
      {
       FVector O=Z-FVector(0,0,49);
       Cam.Cita(A+O+U*29,V+O-U*29,92,25,0xd8cdb7);
      }
     }
    }
    else if(J<4 && M.X>-71000 && M.Y>-74000 && M.Y<23000)
     for(int K=0;K<B[3];K++)
     {
      FVector Z=N*4+FVector(0,0,140+K*Kat);
      Cam.Dort(A+Z+U*128,V+Z-U*128,V+Z-U*128+FVector(0,0,135),A+Z+U*128+FVector(0,0,135),0x6d7272);
     }
    continue;
   }
   FVector Z(0,0,Boy-18);
   Cam.Cita(A+Z,V+Z,26,28,0xccc3ad);
   auto W=[&](double X,double Derin,double H){return A+U*X+N*Derin+FVector(0,0,H-7);};
   auto& Ince=Detayli(M);
   if(Kule)
   {
    for(int K=1;K<=B[3];K++)
    {
     double H=395+Kat*(K-1);
     Cam.Cita(W(0,23,H-23),W(L,23,H-23),123,26,0xbbb6aa);
     if(!E[4])Cam.Dort(W(2,4,H-235),W(L-2,4,H-235),W(L-2,4,H-68),W(2,4,H-68),0x586770);
    }
   }
   if(L>275 && !Kule)
   {
    // Exposed rainwater pipe, couplers, plaster repairs and hairline cracks.
    if(E[4] && (Kimlik+J)%4!=1)
    {
     Ince.Direk(W(8,11,14),12,Boy-14,Kimlik%2?0x66635a:0x99948a);
     for(double H=55;H<Boy;H+=Kat)Ince.Direk(W(8,11,H),16,7,0x544f47);
    }
    // t41: rastgele akış eski yaşa göre tüketilir (klima sayısı ve yerleşim t38 ile aynı kalsın);
    // çatlak ve kablo yeni seviyeye göre çizilir. Yeni yaşlanan binalar ikinci akışı kullanır.
    if(YasKir>177)
    {
     FRandomStream& Zr=YasEski>177?Zar:Zar2;
     const bool Ciz=YasKir>177;
     T41Catlak.Add(Kimlik);if(YasEski>177)T38Catlak.Add(Kimlik);
     for(int I=0;I<FMath::Min(6,int(L/281)+1);I++)
     {
      double X=Zr.FRandRange(58,L-58),H=Zr.FRandRange(195,Boy-81);
      FVector Last=W(X,2,H);
      for(int D0=0;D0<8;D0++)
      {
       H-=Zr.FRandRange(7,21);
       X=FMath::Clamp(X+Zr.FRandRange(-14,19),3.,L-3.);
       FVector Next=W(X,2,H);
       if(Ciz)Ince.Dort(Last,Next,Next+U*1.54,Last+U*1.2,0x6a6054);
       Last=Next;
      }
     }
     if(E[4])
     {
      // Sagged cable along the first floor and up to the nearest drain.
      int Count=FMath::Max(6,int(L/54));
      double Sagma=Zr.FRandRange(21,64);
      T41Kablo.Add(Kimlik);if(YasEski>177)T38Kablo.Add(Kimlik);
      auto Tel=[&](int I){double T=double(I)/Count;return W(T*L,121,454-4*T*(1-T)*Sagma);};
      for(int I=0;I<Count;I++)
       for(int H:{0,5})
       {
        FVector Z0(0,0,H);
        if(Ciz)Ince.Cita(Tel(I)+Z0,Tel(I+1)+Z0,2.1,2.1,0x292829);
       }
      if(Ciz)for(int D0:{0,1})Ince.Cita(W(L*D0,0,454),W(L*D0,123,454),4,4,0x3c3734);
     }
    }
   }
   if(!E[4])
   {
    if(L>400 && L<3500 && !Kule)
     for(int K=1;K<B[3];K++)
     {
      double H=395+Kat*(K-1)+85;
      for(double T=184;T<L-125;T+=317)
      {
       Cam.Dort(W(T-78,4,H),W(T+78,4,H),W(T+78,4,H+149),W(T-78,4,H+149),0x52626a);
       Ince.Cita(W(T-90,11,H-10),W(T+90,11,H-10),22,10,0x948974);
       Ince.Direk(W(T,7,H),6,149,0xb3ab9c);
      }
     }
    continue;
   }
   int Sayi=0;
   for(int I=No;I<int(UE_ARRAY_COUNT(Vitrin)) && Vitrin[I][0]==B[0]+J;I++)Sayi++;
   if(!ensure(Sayi))continue;
   const double Gen=L/Sayi,Yaw=N.Rotation().Yaw;
   // Keep signs, joinery and oriels near their modelled proportions.
   // On wide entrances a pair of piers absorbs the remaining frontage.
   const double Aciklik=FMath::Min(Gen,372.);
   for(int I=0;I<Sayi;I++,No++)
   {
    FVector Q=A+U*(Gen*(I+.5));
    const auto& S=Vitrin[No];
    const int Dukkan=S[2];
    const bool Kapali=Sev==3 || (Sev==2 && (Kimlik*7+I*13+J*5)%4==0);
    if(Gen-Aciklik>3.)
    {
     for(int Yan:{-1,1})
     {
      const FVector Payanda=Q+U*(Yan*Aciklik*.5)+N*24;
      Ince.Cita(Payanda,Payanda+U*(Yan*(Gen-Aciklik)*.5),51,373,Kimlik%2?0x867967:0xafa99d);
     }
    }
    if(Kapali)
    {
     Kepenk(Ince,Q,U,N,Aciklik,Kimlik*31+I*7+J,Sev==3);
     // Tabelalı dükkan tiplerinde kepengin üstünde yazısı silinmiş eski pano kalır.
     if(Dukkan<10 || Dukkan>13)++T41EskiTabela;
    }
    else Koy(FString::Printf(TEXT("Dukkan%d"),Dukkan),Q+FVector(0,0,10),Yaw,{1,Aciklik/320,1},85);
    if(!Kapali && Gece && S[3]>=0 && Q.X<-6000 && Q.X>-15000 && Q.Y>-34000 && Q.Y<7600)
    {
     auto* Aplik=NewObject<UPointLightComponent>(this);
     Aplik->SetupAttachment(RootComponent);
     Aplik->SetRelativeLocation(Q+N*182+FVector(0,0,215));
     Aplik->SetCastShadows(false);
     Aplik->SetLightColor(FLinearColor(1,.61,.3));
     Aplik->SetIntensity(1300);
     Aplik->SetAttenuationRadius(593);
     Aplik->RegisterComponent();
    }
    if(S[3]>=0 && !Kapali)Koy(FString::Printf(TEXT("Aski%d"),S[3]),Q-U*(Aciklik*.436)+N*52+FVector(0,0,336),Yaw,FVector(1),66);
    if(Dukkan==13 && (I+J)%2==0 && !Kapali)Koy("Ilan",Q+N*18+FVector(0,0,149),Yaw,FVector(1),34);
    if(I==0 && Kimlik%3==0 && YasKir>176)
    {
     const double Sapma=(YasEski>176?Zar:Zar2).FRandRange(-41,41);
     if(YasEski>176)++T38Canak;
     if(Sev<3)++T41Canak;
     if(Sev<3)Koy("Canak",Q-N*39+FVector(0,0,Boy-12),Yaw+Sapma,FVector(1),126);
    }
    for(int K=1;K<B[3];K++)
    {
     const int Sec=Zar.RandRange(0,9);
     int Model=Tip;
     if(Tip<4)
     {
      const int Diziler[][5]={{0,8,12,9,0},{1,3,1,8,10},{2,7,2,12,2},{0,12,11,10,8}};
      Model=Kule?11:Diziler[Tip][Sec/2];
     }
     else if(Tip==4 || Tip==5)Model=(K==1 && I==Sayi/2)?Tip:13;
     else if(Tip==6)Model=I==Sayi/2?6:13;
     if(Model==4 || Model==5)++Cumba;
     const double H=388+Kat*(K-1);
     // t41: terk edilmiş binada kat modülü yok; eski püskü binada bazı gözler kapatılmış.
     const bool Bos=Sev==3 || (Sev==2 && (Kimlik*11+I*17+K*29+J*3)%6==0);
     if(Bos)TerkPencere(Cam,Q+FVector(0,0,H),U,N,Aciklik,Kat,Kimlik*13+I*5+K*3+J,Sev==3 && Tip>=4 && Tip<=6 && K==1 && I==Sayi/2);
     else Koy(FString::Printf(TEXT("Kat%d%s"),Model,Sev==2?TEXT("@"):TEXT("")),Q+FVector(0,0,H),Yaw,{1,Aciklik/320,Kat/300},113);
     if(!Kule && (Tip<4 || Tip==7) && Gen>256 && Zar.RandRange(0,9)<3)
     {
      const double Avans=(Model==2 || Model==7)?54:131;
      FVector P0=Q+N*Avans+U*(Aciklik*(Sec%2?.28:-.28))+FVector(0,0,H+Kat*(Model==10?.48:.62));
      // Sayaç planlanan yuvaları sayar; kapatılmış gözde yalnız sökülmüş klimanın izi kalır.
      ++Klima;
      if(Bos || Santiyeli)
      {
       ++T41KlimaYok;
       const FVector Iz=P0-N*(Avans-2.5);
       Cam.Dort(Iz-U*36-FVector(0,0,26),Iz+U*36-FVector(0,0,26),Iz+U*33+FVector(0,0,20),Iz-U*34+FVector(0,0,22),0x6e675c,84);
      }
      else
      {
       Koy("Klima",P0,Yaw,FVector(.93),67);
       // Anchor both brackets to the structure behind the unit.
       for(int Yan:{-1,1})Ince.Cita(P0+U*(Yan*29)-N*Avans-FVector(0,0,30),P0+U*(Yan*29)-FVector(0,0,30),4,4,0x4e4a44);
      }
     }
     ++KatSay;
    }
   }
  }
 }
 ensure(No==UE_ARRAY_COUNT(Vitrin));
 UE_LOG(LogTemp,Display,TEXT("F3 vitrin=%d klima=%d cumba=%d esya=%d tamir=%d"),No,Klima,Cumba,int(UE_ARRAY_COUNT(Esya)),int(UE_ARRAY_COUNT(Tamir)));
 UE_LOG(LogTemp,Display,TEXT("T41 bina E0=%d E1=%d E2=%d E3=%d kepenk=%d silikTabela=%d kapaliPencere=%d sokulenKlima=%d"),T41Bina[0],T41Bina[1],T41Bina[2],T41Bina[3],T41Kepenk,T41EskiTabela,T41Pencere,T41KlimaYok);
 UE_LOG(LogTemp,Display,TEXT("T41 bina kabloluBina=%d (t38 %d) catlakliBina=%d (t38 %d) canak=%d (t38 %d) kirAzalan=%d"),T41Kablo.Num(),T38Kablo.Num(),T41Catlak.Num(),T38Catlak.Num(),T41Canak,T38Canak,T41KirAzalan);
 for(auto& T:Cati)
 {
  static const uint32 CatiTonu[]={0x948f85,0x9c8778,0x976558,0xb5aea0,0x8e7c70};
  double CatiKotu=T[6];
  Kabuk.Yuz(P(T,CatiKotu),P(T+2,CatiKotu),P(T+4,CatiKotu),T[6]<1100?0x996956:CatiTonu[T[6]%5]);
 }
 int Dal=0;
 for(auto& T:Agac)
 {
  int Olcek=T[2];
  if(Dal<int(UE_ARRAY_COUNT(Budama)) && Budama[Dal][0]==&T-Agac)Olcek=Budama[Dal++][1];
  if(!Olcek)continue;
  bool Palm=T[3]!=0;
  Koy(Palm?"Sokak/Palmiye":"Cinar",P(T,12),R.FRandRange(-180,180),FVector(Olcek*.01*(Palm?.92:1),Olcek*.01*(Palm?.92:1),T[2]*.01*(Palm?.92:1)),Palm?240:145);
  if(Izmir::Iceride(P(T)))Engel("Agac",T[0],T[1],13,13,420);
 }
 for(auto& D0:Saksilik)
 {
  FVector Q=P(D0,17),X=Yon(D0[2]*.01),Y=Sag(X);
  auto& Kutu=Detayli(Q);
  Kutu.Cita(Q-X*122,Q+X*122,98,57,0x805c46);
  for(int I=0;I<14;I++)
   Kutu.Cita(Q-X*(114-17*I)-Y*50,Q-X*(114-17*I)+Y*50,2,56,0x4d3e30);
  Kutu.Cita(Q-X*127+FVector(0,0,56),Q+X*127+FVector(0,0,56),107,9,0xa3805a);
  Kutu.Cita(Q-X*117+FVector(0,0,65),Q+X*117+FVector(0,0,65),87,15,0x4f6238);
  Koy("Sokak/Palmiye",Q+FVector(0,0,64),D0[2]*.01,FVector(.53),240);
  Engel("Saksi",D0[0],D0[1],123,49,82,D0[2]*.01);
 }
 TArray<FVector> Direkler;
 for(auto& D0:Fener)
 {
  FVector A=P(D0,15);
  if(Direkler.ContainsByPredicate([&](FVector P0){return FVector::DistSquared2D(A,P0)<375*375;}))continue;
  Direkler.Add(A);
  FParsel& Y=Detayli(A);
  const FVector X=Yon(D0[2]*.01),V=Sag(X);
  const int Stil=FMath::Abs(D0[0]/117+D0[1]/221)%3;
  Y.Direk(A,11,520,Stil?0x485054:0x777871);
  Y.Direk(A,19,48,0x3c4040);
  FVector O=A+FVector(0,0,520);
  if(Stil==0)
  {
   Y.Cita(O,O+V*92+FVector(0,0,23),7,7,0x575855);
   O+=V*92+FVector(0,0,20);
  }
  if(Stil==1)
  {
   Y.Cita(O-X*26,O+X*26,51,6,0x484641);
   Y.Direk(O+FVector(0,0,6),32,38,0xded8c8);
   Y.Cita(O-X*27+FVector(0,0,44),O+X*27+FVector(0,0,44),54,8,0x384149);
  }
  else
  {
   Y.Cita(O-X*36,O+X*36,32,9,0xd6d2be);
   Y.Cita(O-X*38+FVector(0,0,8),O+X*38+FVector(0,0,8),34,6,0x474945);
  }
  Engel("Direk",A.X,A.Y,7,7,542);
 }
 // The station, clock and three independent gate profiles are built in Blender.
 const FVector Gar(-29570,-13000,13);
 Koy("Gar",Gar,-10,FVector(1),650);
 // Detached F2 letters used to project a second readable line on the facade.
 Koy("GarYazi",Gar,-10,FVector(1),650);
 for(int I=0;I<3;I++)
 {
  auto& K=Kapi[I];
  double Rot=180+K[2]*.01;
  Koy(I==0?"Lozan":I==1?"Montro":"Eylul",P(K,13),Rot,FVector(1),500);
 }
 Koy("Parasut",{-40915,-46732,13},0,FVector(1),1050);
 for(auto& T:Goz)
 {
  FVector X=Yon(T[2]),Y=Sag(X);
  for(int S:{-1,1})Isaret.Cita(P(T,15.5)+Y*(S*124)-X*237,P(T,15.5)+Y*(S*124)+X*237,6,1,0xdad6bd,254-FMath::Abs(T[0]*7+T[1]*13+S)%10);
 }
 const TCHAR* Modeller[]={TEXT("Sokak/OtoInci"),TEXT("Sokak/OtoDenim"),TEXT("Sokak/OtoVisne"),TEXT("Sokak/OtoTaksi")};
 for(auto& T:Araba)
 {
  Koy(Modeller[T[3]],P(T,14),T[2],FVector(.94),210);
  Engel("Park",T[0],T[1],206,86,133,T[2]);
 }
 int GirisNo=0;
 for(auto& T:Giris)
 {
  const FVector Q=P(T,15),X=-Yon(T[2]*.01),Y=Sag(X);
  const FVector V=Q+Y*238;
  const double Rot=T[2]*.01;
  if(GirisNo!=1)Koy("Levha0",V+FVector(0,0,260),Rot,FVector(1.08));
  if(GirisNo!=1)Koy("Levha0",V+FVector(0,0,260),Rot+180,FVector(1.08));
  if(GirisNo!=1)Isaret.Direk(V,11,231,0x4b5256);
  Isaret.Direk(Q-Y*218,32,114,0xe7e2cb);
  for(int J=0;J<11;J++)Isaret.Direk(Q-Y*218+FVector(0,0,112+J*24),10,24,J%2?0xf2ebce:0xc1352a);
  if(GirisNo<4)
  {
   FVector S=Q+X*55-Y*391;
   Koy("Kulube",S,Rot);
   Engel("Kulube",S.X,S.Y,108,113,270,Rot);
   if(GirisNo==1)
   {
    Koy("Levha0",S+Y*642-X*233+FVector(0,0,384),Rot,FVector(1.6));
    Isaret.Cita(S-Y*110+FVector(0,0,376),S+Y*712+FVector(0,0,376),448,24,0x505354);
    for(int F:{0,1})Isaret.Direk(S+Y*(F*680),18,376,0x424447);
   }
  }
  for(int J:{-1,1})
  {
   FVector A=Q+Y*(107*J)+FVector(0,0,2),U=X*J;
   Isaret.Cita(A-U*84,A+U*84,14,1,0xe2e0d5);
   for(int S:{-1,1})Isaret.Cita(A+U*84,A+U*25+Y*(40*S),14,1,0xe2e0d5);
  }
  GirisNo++;
 }
 // Direction signs are mounted beside, never in, the travel lane.
 auto Levha=[&](FVector Q,int Id,double Rot)
 {
  Isaret.Direk(Q,8,278,0x515254);
  Koy(FString::Printf(TEXT("Levha%d"),Id),Q+FVector(0,0,289),Rot);
 };
 Levha({-8930,-1500,14},3,84);Levha({-9970,-11100,14},3,-96);
 Levha({-31710,351,14},2,-43);Levha({-28860,-15200,14},4,102);
 // t41: kesik şerit çizgisi yuvarlatılmış ekseni izler (Serit tablosu). Etiket 241-254
 // boyanın aşınmasını taşır; malzeme çizgiyi gürültüyle siler.
 for(auto& E:Serit)
  Isaret.Cita(P(E,15),P(E+2,15),11,.65,0xdbd7bf,254-E[4]);
 #include "T41.inl"
 #include "Doku.inl"
 Tabanlar.Kur(this,Mat,0,false);Kabuk.Kur(this,Mat,0,true);Ufuk.Kur(this,Mat,0,false);
 Isaret.Kur(this,Mat,0,false);
 // t41: şantiyeler gölge verir; hasar atlası ayrı maskeli malzemeyle ve yakında çizilir.
 Santiyeler.Kur(this,Mat,Plan?0:24000,true);
 auto* HasarMat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/ZeminHasar.ZeminHasar"));
 if(ensure(HasarMat))for(auto& Tile:HasarKaro)Tile.Value.Kur(this,HasarMat,Plan?0:12500,false);
 for(auto& Tile:SokakDetay)Tile.Value.Kur(this,Mat,Plan?0:17500,false);
 for(auto& Tile:Pencereler)Tile.Value.Kur(this,Mat,Plan?0:29700,false);
 // Audit physical signs at their final world transforms. The reverse side
 // of a single sign and the two lines on one fascia are not extra signs.
 const bool TabelaTest=FParse::Param(FCommandLine::Get(),TEXT("T38Test")) || FParse::Param(FCommandLine::Get(),TEXT("T38Foto"));
 int TabelaSay=0,TabelaHata=0;
 double EnYakin=1.e9;
 auto Kontrol=[&](const FString& Ad,const FVector Ofset,int Beklenen=-1)
 {
  auto* Liste=Paket.Find(Ad);
  int Adet=Liste?Liste->Num():0;
  if(Beklenen>=0 && Adet!=Beklenen)++TabelaHata;
  TabelaSay+=Adet;
  for(int I=0;I<Adet;++I)
  {
   const FVector A=(*Liste)[I].TransformPosition(Ofset);
   for(int J=0;J<I;++J)
   {
    double Mesafe=FVector::Dist2D(A,(*Liste)[J].TransformPosition(Ofset));
    EnYakin=FMath::Min(EnYakin,Mesafe);
    if(Mesafe<1000.)
    {
     UE_LOG(LogTemp,Error,TEXT("F3 TABELA cift=%s cm=%.2f"),*Ad,Mesafe);
     ++TabelaHata;
    }
   }
  }
 };
 if(TabelaTest)
 {
  for(const TCHAR* Ad:{TEXT("GarYazi"),TEXT("Lozan"),TEXT("Montro"),TEXT("Eylul"),TEXT("Levha1"),TEXT("Levha2"),TEXT("Levha4")})
   Kontrol(Ad,FVector::ZeroVector,1);
  Kontrol(TEXT("Levha3"),FVector::ZeroVector,2);
  for(int J=0;J<20;++J)if(J<10 || J>13)Kontrol(FString::Printf(TEXT("Dukkan%d"),J),FVector(65.6,0,0));
  for(int J=0;J<5;++J)Kontrol(FString::Printf(TEXT("Aski%d"),J),FVector(74.7,0,0));
  Kontrol(TEXT("Ilan"),FVector::ZeroVector);
  Kontrol(TEXT("Menu"),FVector::ZeroVector);
  // t41: kepenkli dükkanların silik panoları da fiziksel tabeladır; okunur ad taşımaz.
  TabelaSay+=T41EskiTabela;
 }
 for(auto& It:Paket)
 {
  FString Ad=It.Key;
  // t41: "@" ile biten grup aynı örgüyü eskimiş doğrama malzemesiyle çizer.
  const bool Yasli=Ad.RemoveFromEnd(TEXT("@"));
  FString Asset=Ad.Contains(TEXT("/"))?Ad:TEXT("Genis/")+Ad;
  auto* Mesh=LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/")+Asset+TEXT(".")+FPaths::GetCleanFilename(Asset)));
  if(!ensure(Mesh)){++TabelaHata;continue;}
  UInstancedStaticMeshComponent* G=It.Value.Num()>60?
   NewObject<UHierarchicalInstancedStaticMeshComponent>(this):NewObject<UInstancedStaticMeshComponent>(this);
  G->SetupAttachment(RootComponent);G->SetStaticMesh(Mesh);
  G->SetGenerateOverlapEvents(false);G->SetCanEverAffectNavigation(false);
  G->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  G->SetAffectDistanceFieldLighting(false);G->SetAffectDynamicIndirectLighting(false);
  if(!Plan)G->SetCullDistances(Uzak[It.Key]-1800,Uzak[It.Key]);
  if(Yasli)
  {
   auto* EskiMat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/DogramaEski.DogramaEski"));
   if(ensure(EskiMat))G->SetMaterial(0,EskiMat);
  }
  if(Ad!=TEXT("Gar") && !Ad.Contains(TEXT("Oto")) && !Ad.Contains(TEXT("Palmiye")) && Ad!=TEXT("Cinar") && Ad!=TEXT("Lozan") && Ad!=TEXT("Eylul") && Ad!=TEXT("Montro") && Ad!=TEXT("Parasut") && Ad!=TEXT("Kulube"))G->SetCastShadow(false);
  if(TabelaTest && Ad=="GarYazi" && G->CastShadow)++TabelaHata;
  G->InstancingRandomSeed=38881;
  G->AddInstances(It.Value,false,false,false);
  G->RegisterComponent();
 }
 if(TabelaTest)UE_LOG(LogTemp,Display,TEXT("F3 TABELA %s adet=%d enYakinCm=%.2f hata=%d"),TabelaHata?TEXT("FAIL"):TEXT("PASS"),TabelaSay,EnYakin,TabelaHata);
 UE_LOG(LogTemp,Display,TEXT("T38 bina=%d katModul=%d arac=%d yaya=%d karo=%d"),int(UE_ARRAY_COUNT(Yapi)),KatSay,int(UE_ARRAY_COUNT(Araba)),int(UE_ARRAY_COUNT(Yuruyus)),SokakDetay.Num());
}
