// Local offline -game replay. No package, saved actors, physics or navigation.
#include "CoreMinimal.h"
#if WITH_EDITOR
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/DirectionalLight.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "ProceduralMeshComponent.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshCompiler.h"

namespace
{
struct FPanel48
{
    FVector3f V[4];
    uint8 R, G, B, Surface;
};
static_assert(sizeof(FPanel48) == 52);

// Per-corner colour encodes authored paint. UV0 selects paint, glass, metal
// or masonry. No photos, external textures, collision or imported scene.
UStaticMesh *Build48(const FString &Path, UMaterialInterface *Material)
{
    TArray<uint8> Data;
    if (!FFileHelper::LoadFileToArray(Data, *Path) || !Data.Num() || Data.Num() % sizeof(FPanel48))
        return nullptr;
    const int32 Count = Data.Num() / sizeof(FPanel48);
    FMeshDescription Description;
    FStaticMeshAttributes Attr(Description);
    Attr.Register();
    Description.ReserveNewVertices(Count * 4);
    Description.ReserveNewVertexInstances(Count * 4);
    Description.ReserveNewEdges(Count * 5);
    Description.ReserveNewTriangles(Count * 2);
    Description.ReserveNewPolygons(Count * 2);
    auto Positions = Attr.GetVertexPositions();
    auto Colors = Attr.GetVertexInstanceColors();
    auto UV = Attr.GetVertexInstanceUVs();
    UV.SetNumChannels(1);
    auto Normals = Attr.GetVertexInstanceNormals();
    auto Tangents = Attr.GetVertexInstanceTangents();
    auto Signs = Attr.GetVertexInstanceBinormalSigns();
    const auto Group = Description.CreatePolygonGroup();
    Attr.GetPolygonGroupMaterialSlotNames()[Group] = TEXT("Video");
    for (int32 I = 0; I < Count; ++I)
    {
        FPanel48 P;
        FMemory::Memcpy(&P, Data.GetData() + I * sizeof(P), sizeof(P));
        FVector3f X = P.V[1] - P.V[0];
        FVector3f Z = (X ^ (P.V[2] - P.V[0])).GetSafeNormal(1.e-19f);
        if (Z.IsZero())
            continue;
        X.Normalize(1.e-19f);
        const FLinearColor C = FLinearColor::FromSRGBColor(FColor(P.R, P.G, P.B));
        FVertexInstanceID VI[4];
        const int32 N = P.V[3] == P.V[2] ? 3 : 4;
        for (int32 J = 0; J < N; ++J)
        {
            const auto V = Description.CreateVertex();
            Positions[V] = P.V[J] * 100.f;
            VI[J] = Description.CreateVertexInstance(V);
            UV.Set(VI[J], 0, FVector2f(float(P.Surface) + ((J == 1 || J == 2) ? .012f : 0.f), J >= 2 ? .01f : 0.f));
            Colors[VI[J]] = FVector4f(C.R, C.G, C.B, 1);
            Normals[VI[J]] = Z;
            Tangents[VI[J]] = X;
            Signs[VI[J]] = 1.f;
        }
        FVertexInstanceID A[] = {VI[0], VI[2], VI[1]};
        Description.CreateTriangle(Group, A);
        if (N == 4)
        {
            FVertexInstanceID B[] = {VI[0], VI[3], VI[2]};
            Description.CreateTriangle(Group, B);
        }
    }
    auto *Mesh = NewObject<UStaticMesh>(GetTransientPackage(), NAME_None, RF_Transient);
    Mesh->GetStaticMaterials().Add(FStaticMaterial(Material, TEXT("Video"), TEXT("Video")));
    Mesh->bSupportRayTracing = false;
    Mesh->GetNaniteSettings().bEnabled = true;
    Mesh->GetNaniteSettings().KeepPercentTriangles = 1.f;
    // A quick reversal can expose an entire new block within a few frames.
    // Keep the current shot resident, including off-axis windows.
    Mesh->GetNaniteSettings().TargetMinimumResidencyInKB = MAX_uint32;
    auto &Settings = Mesh->AddSourceModel().BuildSettings;
    Settings.bRecomputeNormals = false;
    Settings.bRecomputeTangents = false;
    Settings.bGenerateLightmapUVs = false;
    Settings.DistanceFieldResolutionScale = 0;
    UStaticMesh::FBuildMeshDescriptionsParams Params;
    Params.bUseHashAsGuid = true;
    Params.bMarkPackageDirty = false;
    Params.bBuildSimpleCollision = false;
    if (!Mesh->BuildFromMeshDescriptions({&Description}, Params))
        return nullptr;
    FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
    Mesh->ClearMeshDescriptions();
    if (!Mesh->HasValidNaniteData())
        return nullptr;
    return Mesh;
}

// GecitKur and MahalleAkim build separate batches for posts, housings, lenses
// and pedestrians' signals. Their road paint shares the cull distances but
// sits at ground level. Keep it, and leave the phase/visibility updates alone.
bool Signal48(UStaticMeshComponent *Component, const FString &Name)
{
    auto *Batch = Cast<UInstancedStaticMeshComponent>(Component);
    if (!Batch || (Name != TEXT("Cube") && Name != TEXT("Cylinder")))
        return false;
    int32 Start, End;
    Batch->GetCullDistances(Start, End);
    if (!((Start == 9000 && End == 11000) || (Start == 10500 && End == 13000)))
        return false;
    FTransform First;
    return Batch->GetInstanceCount() && Batch->GetInstanceTransform(0, First) && First.GetLocation().Z > 100.;
}

void Mask48(UWorld *World, AActor *Street, int32 Shot, bool Cut)
{
    // Streamed blocks arrive during the warm-up. Change only their draw state.
    for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
    {
        auto *C = It->GetStaticMeshComponent();
        const FString S = GetNameSafe(C->GetStaticMesh());
        if (S.StartsWith(TEXT("Blok")) || S == TEXT("CumhuriyetAgaci"))
            C->SetHiddenInGame(Shot != 2);
        else if (S == TEXT("Yali") || S == TEXT("SaatKulesi"))
            C->SetHiddenInGame(Shot >= 8);
    }
    // Ruzgar creates the cloth separately from the poles in the streamed
    // blocks. It can register after the cut. Leave the filmed flags on the
    // transient facades and pier alone.
    TInlineComponentArray<UProceduralMeshComponent *> Cloth(Street);
    for (auto *P : Cloth)
        if (auto *M = P->GetMaterial(0); M && M->GetFName() == TEXT("Bayrak"))
            P->SetHiddenInGame(Shot != 2);
    if (!Cut)
        return;
    // Street detail tiles include storefronts running across the four filmed
    // lanes. Those openings have their own pavement and receding returns.
    const bool SideStreet = Shot == 1 || (Shot >= 3 && Shot <= 6);
    TInlineComponentArray<UPrimitiveComponent *> Parts(Street);
    for (auto *P : Parts)
    {
        if (auto *C = Cast<UStaticMeshComponent>(P))
        {
            const FString Name = GetNameSafe(C->GetStaticMesh());
            if (Signal48(C, Name))
                C->SetHiddenInGame(Shot >= 3 && Shot <= 8);
            if (Name.StartsWith(TEXT("Masa")) || Name == TEXT("Servis"))
                C->SetHiddenInGame(true);
            if (Name == TEXT("Palmiye"))
                C->SetHiddenInGame(Shot >= 3);
            if (Name == TEXT("IskeleYeni"))
                C->SetHiddenInGame(Shot >= 3 && Shot <= 5);
            if (Name == TEXT("Cinar"))
                C->SetHiddenInGame(Shot == 1 || Shot == 5);
            // These traffic lanes cross the square's temporary lawn.
            if (Name.StartsWith(TEXT("Oto")) || Name.StartsWith(TEXT("SM_veh")))
                C->SetHiddenInGame(Shot == 8 || Shot == 9);
            if (Name.StartsWith(TEXT("Dukkan")) || Name.StartsWith(TEXT("Kat")) || Name.StartsWith(TEXT("Aski")) ||
                Name == TEXT("Canak") || Name == TEXT("Klima") || Name == TEXT("Ilan"))
                C->SetHiddenInGame(SideStreet);
        }
        if (auto *Proc = Cast<UProceduralMeshComponent>(P))
        {
            const float D = Proc->LDMaxDrawDistance;
            if (D == 15500 ||
                (D == 0 && Proc->CastShadow && Proc->Bounds.BoxExtent.Z > 400 && Proc->Bounds.BoxExtent.Y < 9000))
                Proc->SetHiddenInGame(true);
            else if (D == 17500 || D == 29700 || (D == 0 && Proc->CastShadow && Proc->Bounds.BoxExtent.Z > 400))
                Proc->SetHiddenInGame(SideStreet);
        }
    }
    // The square was recorded at sunset in 08 and in daylight in 09.
    // Reset the t47 exposure on other cuts. No persistent post process changes.
    auto *Player = World->GetFirstPlayerController();
    if (auto *Replay = Player ? Cast<ACameraActor>(Player->GetViewTarget()) : nullptr)
    {
        auto &PP = Replay->GetCameraComponent()->PostProcessSettings;
        const bool Square = Shot == 8 || Shot == 9;
        PP.bOverride_AutoExposureBias = true;
        PP.AutoExposureBias = -.22f;
        if (Square)
            PP.AutoExposureBias = Shot == 8 ? -.18f : .45f;
        else if (Shot == 2 || Shot == 7)
            PP.AutoExposureBias = Shot == 2 ? -.31f : .11f;
        else if (Shot == 10)
            PP.AutoExposureBias = -.54f;
        PP.bOverride_WhiteTemp = Square;
        PP.WhiteTemp = Shot == 8 ? 7350.f : 6500.f;
    }
    // The recorded sunset still has blue skylight in the shaded glazing.
    for (TActorIterator<ASkyAtmosphere> It(World); It; ++It)
    {
        FLinearColor Sky = FLinearColor::White;
        if (Shot == 8)
            Sky = FLinearColor(3.36f, 5.15f, 7.34f);
        else if (Shot == 9)
            Sky = FLinearColor(2.05f, 2.25f, 2.25f);
        else if (Shot == 1)
            Sky = FLinearColor(1.4f, 1.9f, 2.6f);
        It->GetComponent()->SetSkyLuminanceFactor(Sky);
    }
    for (TActorIterator<ADirectionalLight> It(World); It; ++It)
    {
        const bool Sunset = Shot == 8;
        // The light vector points away from the sun. The first street looks
        // into the light. At the square use one fixed direction over the pier for the
        // two main camera headings (76 and 213 degrees) across the pan.
        FRotator Rays(-58., 19., 0.);
        if (Shot == 1)
            Rays = FRotator(-19., 23., 0.);
        else if (Shot == 4)
            Rays = FRotator(-39., 42., 0.);
        else if (Shot == 6)
            Rays = FRotator(-44., 56., 0.);
        else if (Sunset)
            Rays = FRotator(-9.8, 129., 0.);
        else if (Shot == 9)
            Rays = FRotator(-46., 132., 0.);
        It->SetActorRotation(Rays);
        if (auto *Light = It->GetComponentByClass<UDirectionalLightComponent>())
        {
            Light->SetUseTemperature(true);
            Light->SetTemperature(Sunset ? 5050.f : (Shot == 1 ? 5650.f : 6200.f));
            Light->SetIntensity(Sunset ? 44500.f : (Shot == 1 ? 95000.f : 73500.f));
        }
    }
}
} // namespace

// Only called inside the editor T47 capture branch. Instances are owned by
// this one replay world. A cut discards the previous shot's transient layer.
bool T48Sahne(UWorld *World, AActor *Street, const FVector &Camera, int32 Shot, bool Cut)
{
    static TArray<TWeakObjectPtr<UStaticMeshComponent>> Active;
    static int32 Warm = 0;
    if (Cut)
        Warm = 32;
    if (Warm > 0)
    {
        Mask48(World, Street, Shot, Cut);
        --Warm;
    }
    if (!Cut)
        return true;
    for (const auto &P : Active)
        if (P.IsValid())
            P->DestroyComponent();
    Active.Reset();
    const FString Dir = FPaths::ProjectDir() / TEXT("work/t48/mesh");
    auto *Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Developers/T48/M_T48.M_T48"));
    TArray<FString> Rows;
    if (!Mat || !FFileHelper::LoadFileToStringArray(Rows, *(Dir / FString::Printf(TEXT("%02d.txt"), Shot))) ||
        Rows.IsEmpty())
        return false;
    for (const FString &Row : Rows)
    {
        TArray<FString> S;
        Row.ParseIntoArrayWS(S);
        if (S.Num() != 6 || S[0].Contains(TEXT("..")) || S[0].Contains(TEXT("/")))
            return false;
        auto *Mesh = Build48(Dir / (S[0] + TEXT(".mesh")), Mat);
        if (!Mesh)
        {
            UE_LOG(LogTemp, Error, TEXT("T48 build failed %s"), *S[0]);
            return false;
        }
        auto Read = [&](int32 I) { return FCString::Atod(*S[I]); };
        const FRotator Axis(0, Read(1), 0);
        const FVector Location =
            FVector(Camera.X, Camera.Y, 14) + Axis.RotateVector(FVector(100 * Read(2), 100 * Read(3), 0));
        auto *C = NewObject<UStaticMeshComponent>(Street, NAME_None, RF_Transient);
        C->SetMobility(EComponentMobility::Movable);
        C->SetCanEverAffectNavigation(false);
        C->SetGenerateOverlapEvents(false);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetStaticMesh(Mesh);
        C->SetWorldTransform(FTransform(FRotator(0, Axis.Yaw + 90, 0), Location, FVector(Read(4), 1., Read(5))));
        C->RegisterComponent();
        Active.Add(C);
        const bool Nanite = C->HasValidNaniteData() && C->UseNaniteOverrideMaterials();
        UE_LOG(LogTemp, Display, TEXT("T48 shot=%d face=%s triangles=%d nanite=%d"), Shot, *S[0],
               Mesh->GetNumNaniteTriangles(), Nanite);
        if (!Nanite)
            return false;
    }
    return true;
}
#endif
