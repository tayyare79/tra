// -T42Test -T38Ust. Run the production sweeps against one frozen scene.
// Capture visible instances independently of collision. Cooked buffers have
// no CPU copy, so the analyser joins them to the editor's local LOD0 export.
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/LevelStreamingDynamic.h"
#include "EngineUtils.h"
#include "Misc/ScopeExit.h"
#if WITH_EDITOR
#include "StaticMeshResources.h"
#include "ProceduralMeshComponent.h"
#include "MeshDescription.h"
#include "Misc/PackageName.h"
#endif
#if PLATFORM_WASM
#include <emscripten/emscripten.h>
#endif

struct FT42
{
 FString Buffer;
 TMap<UPrimitiveComponent*,int> Boxes;
 TArray<UPrimitiveComponent*> Passed;
 int Line=0,Step=0,Hits=0;
 FVector Start;
 void Flush()
 {
#if PLATFORM_WASM
  MAIN_THREAD_EM_ASM({console.log("T42DATA "+UTF8ToString($0));},TCHAR_TO_UTF8(*Buffer));
#else
  UE_LOG(LogTemp,Display,TEXT("T42DATA %s"),*Buffer);
#endif
  Buffer.Reset();
 }
 void Write(const FString& Row)
 {
  Buffer+=Row;Buffer+=TEXT("|");
#if PLATFORM_WASM
  if(Buffer.Len()>24000)Flush();
#else
  if(Buffer.Len()>750)Flush();
#endif
 }
 void Contact(const FHitResult& H,float Before,float After,int Pass)
 {
  const FVector V=H.ImpactPoint;
  const double R=Start.X-AKuryeSokak::Yol(Start.Y),K=AKuryeSokak::Kiyi(Start.Y)-Start.X;
  // KordonZemin and KiyiHat grass strips, excluding the cycle lane.
  const bool Grass=Start.Y>=-23500 ?
   R>=1005 && (K>=1200 || (K>=562 && K<895)) && !(Start.X>6400 && Start.Y<-11450 && Start.Y>-14350) :
   AKuryeSokak::Cayir(Start.Y) && R>=1500 && K>=1400;
  Write(FString::Printf(TEXT("H,%d,%d,%d,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%d"),
   Line,Step,Pass,Boxes.FindRef(H.GetComponent()),V.X,V.Y,V.Z,Start.X,Start.Y,Before,After,int(H.bStartPenetrating),int(Grass)));
  Passed.AddUnique(H.GetComponent());
  ++Hits;
 }
#if WITH_EDITOR
 static void Save(const TArray<FVector3f>& Data,const FString& Name)
 {
  const FString File=FPaths::ProjectSavedDir()/TEXT("T42")/(Name+TEXT(".bin"));
  check(FFileHelper::SaveArrayToFile(TArrayView<const uint8>(reinterpret_cast<const uint8*>(Data.GetData()),Data.Num()*sizeof(FVector3f)),*File));
 }
 static void Export(UStaticMesh* M,const FString& Name,bool Source)
 {
  TArray<FVector3f> Data;
  if(Source && M->GetNaniteSettings().bEnabled)
  {
   if(auto* Mesh=M->GetMeshDescription(0))
    for(FTriangleID Id:Mesh->Triangles().GetElementIDs())
     for(FVertexID V:Mesh->GetTriangleVertices(Id))Data.Add(Mesh->GetVertexPosition(V));
  }
  if(Data.IsEmpty())
  {
   const auto& L=M->GetRenderData()->LODResources[0];
   const auto& P=L.VertexBuffers.PositionVertexBuffer;
   auto Indices=L.IndexBuffer.GetArrayView();
   Data.Reserve(Indices.Num());
   for(int J=0;J<Indices.Num();++J)Data.Add(P.VertexPosition(Indices[J]));
  }
  Save(Data,Name);
 }
 static void Extra(AKuryeSokak* Street)
 {
  TArray<FVector3f> Data;
  TInlineComponentArray<UProceduralMeshComponent*> Parts(Street);
  for(auto* C:Parts)
   if(C->IsRegistered() && C->IsVisible() && !C->bHiddenInGame)
    for(int I=0;I<C->GetNumSections();I++)
     if(auto* S=C->GetProcMeshSection(I);S && S->bSectionVisible)
      for(auto J:S->ProcIndexBuffer)
       Data.Add(FVector3f(C->GetComponentTransform().TransformPosition(S->ProcVertexBuffer[J].Position)));
  Save(Data,TEXT("Procedural"));
  for(const TCHAR* Key:{TEXT("OtoDenim"),TEXT("OtoTaksi"),TEXT("OtoVisne"),TEXT("OtoInci")})
   if(auto* M=LoadObject<UStaticMesh>(nullptr,*(FString(TEXT("/Game/Sokak/"))+Key)))Export(M,Key,false);
  FString Root;
  if(!FParse::Value(FCommandLine::Get(),TEXT("T42Web="),Root))return;
  FPackageName::RegisterMountPoint(TEXT("/T42Web/"),Root/TEXT("Content/"));
  // T49 web meshes are independent cooked low-poly assets, not the
  // fallback resources of Mac Nanite. Always export the actual web LOD.
  {
   #include "T49Veri.inl"
   (void)North;
   for(const auto& Row:Lots)
   {
    const FString Id=FString(TEXT("SM_"))+Row.Id;
    if(auto* M=LoadObject<UStaticMesh>(nullptr,*(FString(TEXT("/T42Web/Genis/T49Web/"))+Id)))
     Export(M,FString(TEXT("Web_"))+Id,false);
   }
  }
  for(const TCHAR* Key:{TEXT("BlokGundogdu"),TEXT("BlokCumhuriyet"),TEXT("BlokBulvar"),TEXT("BlokKonak"),TEXT("AtliAnit"),TEXT("CumhuriyetAgaci")})
   if(auto* M=LoadObject<UStaticMesh>(nullptr,*(FString(TEXT("/T42Web/V6/"))+Key)))
    Export(M,FString(TEXT("Web_"))+Key,false);
 }
#endif
 void Scene(UWorld* World,AKuryeSokak* Street)
 {
  TInlineComponentArray<UPrimitiveComponent*> Parts(Street);
  for(auto* C:Parts)
  {
   if(C->GetCollisionResponseToChannel(ECC_GameTraceChannel1)!=ECR_Block || !C->IsQueryCollisionEnabled())continue;
   auto* Box=Cast<UBoxComponent>(C);
   if(!Box || C->ComponentTags.IsEmpty())
   {
    // Moving people are not part of the street fixture test.
    C->SetCollisionResponseToChannel(ECC_GameTraceChannel1,ECR_Ignore);
    continue;
   }
   const FVector V=C->GetComponentLocation(),R=Box->GetScaledBoxExtent();
   const int Id=Boxes.Num()+1;
   Boxes.Add(C,Id);
   Write(FString::Printf(TEXT("B,%d,%s,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f"),Id,
    *C->ComponentTags[0].ToString(),V.X,V.Y,V.Z,R.X,R.Y,R.Z,C->GetComponentRotation().Yaw));
  }
  TSet<UStaticMesh*> Saved;
  for(TActorIterator<AActor> It(World);It;++It)
  {
   if(It->IsHidden() || It->IsA<AKuryeMotor>())continue;
   TInlineComponentArray<UStaticMeshComponent*> Meshes(*It);
   for(auto* C:Meshes)
   {
    UStaticMesh* M=C->GetStaticMesh();
    if(!M || !C->IsRegistered() || !C->IsVisible() || C->bHiddenInGame)continue;
    // Individual grass blades do not block the bike.
    if(M->GetName()==TEXT("Ot0") || M->GetName()==TEXT("Ot1") || M->GetName()==TEXT("Ot2"))continue;
    auto* Group=Cast<UInstancedStaticMeshComponent>(C);
    for(int I=0;I<(Group?Group->GetInstanceCount():1);++I)
    {
     FTransform T=C->GetComponentTransform();
     if(Group && !Group->GetInstanceTransform(I,T,true))continue;
     FBox B=M->GetBoundingBox().TransformBy(T);
     if(B.Max.X<-2200 || B.Min.X>9400 || B.Min.Y>6700 || B.Max.Y<-67400 || B.Min.Z>200 || B.Max.Z<14)continue;
     const FVector V=T.GetLocation(),S=T.GetScale3D();
     const FQuat Q=T.GetRotation();
     const FString Name=M->GetName();
     Write(FString::Printf(TEXT("M,%s,%.3f,%.3f,%.3f,%.7f,%.7f,%.7f,%.7f,%.6f,%.6f,%.6f"),
      *Name,V.X,V.Y,V.Z,Q.X,Q.Y,Q.Z,Q.W,S.X,S.Y,S.Z));
#if WITH_EDITOR
     if(!Saved.Contains(M) && M->GetRenderData() && M->GetRenderData()->LODResources.Num())
     {
      Saved.Add(M);
      Export(M,Name,true);
      // Wasm renders the fallback, even where Metal renders Nanite.
      // Districts and the monument have web-specific settings (Extra).
      if(M->GetNaniteSettings().bEnabled && !M->GetPathName().StartsWith(TEXT("/Game/Genis/T49/")) && !Name.StartsWith(TEXT("Blok")) &&
         Name!=TEXT("AtliAnit") && Name!=TEXT("CumhuriyetAgaci"))
       Export(M,FString(TEXT("Web_"))+Name,false);
     }
#endif
    }
   }
  }
 }
 void Run(AKuryeMotor& M,AKuryeSokak* Street)
 {
  Scene(M.GetWorld(),Street);
#if WITH_EDITOR
  Extra(Street);
  if(FParse::Param(FCommandLine::Get(),TEXT("T42MeshesOnly")))
  {
   FPlatformMisc::RequestExit(false);
   return;
  }
#endif
  M.Scan=this;
  M.CarpmaBekleme=10; // no damage, sound or impulses in the frozen snapshot
  auto Drive=[&](FVector P,FVector End)
  {
   if(!Izmir::Iceride(P) || P.X>AKuryeSokak::Kiyi(P.Y)-64)return;
   P.Z=AKuryeSokak::Zemin(P);
   Start=P;
   M.Speed=1000;
   const FVector D(End.X-P.X,End.Y-P.Y,0);
   ++Step;
   const FVector Result=M.Supur(P,D.Rotation(),D);
   if(Result.X>AKuryeSokak::Kiyi(Result.Y)-63.9 || !Izmir::Iceride(Result))
    Write(FString::Printf(TEXT("OUT,%d,%d"),Line,Step));
  };
  // Continue the nominal line behind a struck fixture. Don't start another
  // sweep inside the same object or count its exit face a second time.
  for(int I=0;I<100;++I)
  {
   ++Line;Passed.Reset();
   auto Point=[I](double Y)
   {
    double X=I<40?AKuryeSokak::Yol(Y)-960+I*50:
     I<80?1050+(I-40)*100:AKuryeSokak::Kiyi(Y)-100-(I-80)*80;
    return FVector(X,Y,0);
   };
   for(int Y=6375;Y>-67000;Y-=25)Drive(Point(Y),Point(Y-25));
  }
  for(int Y=6300;Y>=-66900;Y-=200)
  {
   ++Line;Passed.Reset();
   const double Edge=AKuryeSokak::Kiyi(Y);
   Write(FString::Printf(TEXT("R,%d,%.2f,%.2f,%d"),Y,AKuryeSokak::Yol(Y),Edge,int(AKuryeSokak::Cayir(Y))));
   // Begin on the road and drive outwards. Starting at -1100 would
   // spawn the capsule inside cafe tables or even a solid building.
   int Origin=FMath::RoundToInt(AKuryeSokak::Yol(Y))-120;
   for(int X=Origin;X<Edge;X+=25)Drive(FVector(X,Y,0),FVector(X+25,Y,0));
   for(int X=Origin;X>-1100;X-=25)Drive(FVector(X,Y,0),FVector(X-25,Y,0));
  }
  M.Scan=nullptr;
  Write(FString::Printf(TEXT("END,%d,%d,%d,%d"),Line,Step,Hits,Boxes.Num()));
  Flush();
#if !PLATFORM_WASM
  FPlatformMisc::RequestExit(false);
#endif
 }
 static void Tick(AKuryeMotor& M)
 {
  static bool Done=false;
  if(Done)return;
  for(TActorIterator<AKuryeSokak> It(M.GetWorld());It;++It)
  {
   if(It->Seviyeler.Num()!=4)return;
   for(auto& L:It->Seviyeler)if(!L || !L->IsLevelVisible())return;
   Done=true;
   FT42 Test;
   Test.Run(M,*It);
   return;
  }
 }
};
