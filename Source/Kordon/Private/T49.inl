// Buildings and public surfaces share the same fixed survey in every game.
// Baking strips the superseded fronts from the streamed scenery only.
namespace Izmir::T49
{
#include "T49Veri.inl"
bool Replaced(int Edge)
{
 for (int I:North) if (Edge==I) return true;
 return false;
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
  C->SetMobility(EComponentMobility::Movable);
  C->SetStaticMesh(M);
  C->SetWorldLocation({Lot.X,Lot.Y,Lot.Z});
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  C->SetCanEverAffectNavigation(false);
  C->SetGenerateOverlapEvents(false);
  if(!Survey)C->SetCullDistance(Lot.Range);
#if PLATFORM_WASM
  C->SetAffectDistanceFieldLighting(false);
  C->SetAffectDynamicIndirectLighting(false);
#endif
  C->RegisterComponent();
  ++Total;
 }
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
