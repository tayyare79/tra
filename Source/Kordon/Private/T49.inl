#include "Components/DecalComponent.h"

// Buildings and public surfaces share the same fixed survey in every game.
// Baking strips the superseded fronts from the streamed scenery only.
namespace Izmir::T49
{
#include "T49Veri.inl"
bool Replaced(int Edge)
{
 for (const auto& Face:North) if (Edge==Face.Edge) return true;
 return false;
}
uint32 SideTone(int First,int Count)
{
 // K00/N02 and N03/N04 each share a footprint. Match by edge range,
 // including the faces that precede the first replacement in the loop.
 for (const auto& Face:North)
  if (Face.Edge>=First && Face.Edge<First+Count) return Face.Side;
 return 0;
}
bool SharedBack(int Edge)
{
 // Opposite faces of the low street row, 4-19 cm from N05 and N06.
 // Its generic window frames otherwise pass through the shared walls.
 return Edge==3070 || Edge==3082 || Edge==3075 || Edge==3095;
}
}

void AKuryeSokak::KordonCepheleri(const double (*Wall)[4],int Count)
{
 using namespace Izmir::T49;
#if PLATFORM_WASM
 const FString Folder=TEXT("/Game/Genis/T49Web");
#else
 const FString Folder=TEXT("/Game/Genis/T49");
#endif
 const bool Survey=FParse::Param(FCommandLine::Get(),TEXT("T38Ust"));
 int Total=0;
 for(const auto& Lot:Lots)
 {
  const FString Id=FString(TEXT("SM_"))+Lot.Id;
  auto* M=LoadObject<UStaticMesh>(nullptr,*(Folder/(Id+TEXT(".")+Id)));
  if(!ensureAlwaysMsgf(M,TEXT("Missing Kordon mesh %s"),*Id))continue;
  auto* C=NewObject<UStaticMeshComponent>(this);
  // Neither the survey transform nor the vertices ever move.
  C->SetMobility(EComponentMobility::Static);
  C->SetStaticMesh(M);
  C->SetWorldLocation({Lot.X,Lot.Y,Lot.Z});
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  C->SetCanEverAffectNavigation(false);
  C->SetGenerateOverlapEvents(false);
  if(!Survey)C->SetCullDistance(Lot.Range);
  if(Id.StartsWith(TEXT("SM_Kafe")) || Id==TEXT("SM_C09") ||
     Id==TEXT("SM_C10") || Id==TEXT("SM_KIS"))
  {
   C->SetCastShadow(false);
   C->SetAffectDistanceFieldLighting(false);
   C->SetAffectDynamicIndirectLighting(false);
  }
#if PLATFORM_WASM
  C->SetAffectDistanceFieldLighting(false);
  C->SetAffectDynamicIndirectLighting(false);
#endif
  C->RegisterComponent();
  ++Total;
 }
 // The decal projects only onto the two paved bands of KiyiHat. Its shader
 // follows the V6 shoreline in world metres and excludes the cycleway.
 auto* Wave=LoadObject<UMaterialInterface>(nullptr,*(Folder/TEXT("M_Dalga.M_Dalga")));
 if(ensure(Wave))
 {
  auto* Decal=NewObject<UDecalComponent>(this);
  Decal->SetDecalMaterial(Wave);
  Decal->DecalSize=FVector(4.,6150.,1250.);
  Decal->SetWorldLocationAndRotation(FVector(4100,-50350,10),FRotator(-90,0,0));
  Decal->SetFadeScreenSize(0.003f);
  Decal->RegisterComponent();
 }
 // The pier approach has an open central walk. Collider extents come
 // directly from each visible post, with no box under an overhead beam.
 Izmir::FParsel Pier;
 constexpr uint32 Timber=0x864533,Steel=0x4f5152;
 auto Post=[&](double X,double Y,double W,double H,uint32 Paint)
 {
  Pier.Direk({X,Y,9},W,H,Paint);
  Engel("Direk",X,Y,W*.5,W*.5,H+9);
 };
 for(int J=0;J<9;++J)
 {
  const double X=4650.+146*J;
  for(double Y:{-13830.,-13460.})
  {
   Post(X,Y,31,291,Timber);
   Pier.Direk({X,Y,9},31,19,Steel);
  }
  Pier.Cita({X,-13847,282},{X,-13443,282},45,32,Timber);
 }
 for(int J=0;J<5;++J)
 {
  const double Y=-13830.+92.5*J;
  Pier.Cita({4610,Y,314},{5860,Y,314},12,16,0x9b5a3e);
 }
 Pier.Dort({4600,-13880,11},{5880,-13880,11},{5880,-13410,11},{4600,-13410,11},0xbfbab1);
 for(double Y:{-14050.,-12180.})
 {
  Post(4450,Y,9,1100,Steel);
  FVector A(4450,Y,1090),Drop(0,0,149);
  for(int J=1;J<=12;++J)
  {
   const FVector B(4450+17*FMath::Sin(J*1.24),Y+14.5*J,1090-1.8*J);
   const uint32 Red=J%4<2?0xb51e2e:0xc12330;
   Pier.Dort(A,B,B-Drop,A-Drop,Red);
   Pier.Dort(B,A,A-Drop,B-Drop,Red);
   A=B;
  }
 }
 Pier.Kur(this,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/Yuzey.Yuzey")),Survey?0:22000,false);
 // Exactly the edges passed to the offline builder. All recessed windows
 // sit above the plinth. Keep the 1cm overlap where walls meet.
 for(int J=0;J<Count;++J)
 {
  const auto& E=Wall[J];
  FVector A(E[2],E[3],0),B(E[0],E[1],0),Mid=(A+B)*.5;
  double H=J>=77?959.:(J<4 || J>=70)?2489.:2550.;
  Engel("Bina",Mid.X,Mid.Y,(A-B).Size()*.5+1,10,H,(B-A).Rotation().Yaw);
 }
 UE_LOG(LogTemp,Display,TEXT("T49 Kordon meshes=%d walls=%d path=%s"),Total,Count,*Folder);
}
