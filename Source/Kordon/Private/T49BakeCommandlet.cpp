#include "T49BakeCommandlet.h"

UT49BakeCommandlet::UT49BakeCommandlet()
{
    IsClient = IsServer = false;
    IsEditor = LogToConsole = true;
}

#if WITH_EDITOR
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshCompiler.h"
#include "UObject/SavePackage.h"
#include "Misc/PackageName.h"

namespace T49Bake
{
struct FPanel
{
    FVector3f P[4];
    uint8 R, G, B, Slot;
};
static_assert(sizeof(FPanel) == 52);

bool Save(UStaticMesh* Mesh)
{
    FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
    UPackage* Package = Mesh->GetOutermost();
    const FString File = FPackageName::LongPackageNameToFilename(Package->GetName(), FPackageName::GetAssetPackageExtension());
    FSavePackageArgs Args;
    Args.TopLevelFlags = RF_Standalone | RF_Public;
    Args.SaveFlags = SAVE_NoError;
    return UPackage::SavePackage(Package, Mesh, *File, Args);
}

// Remove only the old first row from the streamed street furniture assets.
// The cook retains the original material slots, trees, signals and rear row.
// The source files are backed up before this offline, idempotent pass.
bool Strip(const FString& Name)
{
    auto* Mesh = LoadObject<UStaticMesh>(nullptr,*Name);
    if (!Mesh || !Mesh->GetMeshDescription(0)) return false;
    FMeshDescription& D = *Mesh->GetMeshDescription(0);
    const bool Pier = Name.EndsWith(TEXT("IskeleYeni"));
    const bool Konak = Name.EndsWith(TEXT("BlokKonak"));
    #include "Blok.inl"
    TArray<FTriangleID> Remove;
    for (FTriangleID Tri : D.Triangles().GetElementIDs())
    {
        FVector3f P(0);
        for (FVertexID V : D.GetTriangleVertices(Tri)) P += D.GetVertexPosition(V);
        P /= 3.f;
        if (Pier)
        {
            if (P.Z > 53 && P.X > 6950 && P.X < 9075 && FMath::Abs(P.Y+12900) < 1150) Remove.Add(Tri);
            continue;
        }
        const FString Mat = FStaticMeshAttributes(D).GetPolygonGroupMaterialSlotNames()[D.GetTrianglePolygonGroup(Tri)].ToString();
        if (Mat.Contains(TEXT("Kabuk")) || Mat.Contains(TEXT("Ada")) || Mat.Contains(TEXT("Zeytin")) ||
            Mat.Contains(TEXT("Golge")) || Mat.Contains(TEXT("Dal"))) continue;
        for (int32 I=0; I<UE_ARRAY_COUNT(Cepheler); ++I)
        {
            const auto& B=Cepheler[I];
            if (P.Y > B[1]+21 || P.Y < B[2]-21) continue;
            if (I < 11 && P.X <= B[0]+294 && P.X >= B[0]-(I==3?631:2100)) Remove.Add(Tri);
            // Remove older extruded commercial lettering on the other blocks.
            else if (I >= 11 && P.Z>331 && P.Z<418 && P.X>B[0]+73 && P.X<B[0]+106 && (Konak || I<13)) Remove.Add(Tri);
            break;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("T49 strip %s removed=%d"),*Name,Remove.Num());
    if (!Remove.Num()) return true;
    D.DeleteTriangles(Remove);
    FElementIDRemappings Remap;
    D.Compact(Remap);
    Mesh->CommitMeshDescription(0);
    Mesh->Build(false);
    return Save(Mesh);
}

bool Emit(const FString& Root, const FString& Dir, const FString& Id, bool Web,
          const TArray<UMaterialInterface*>& Materials)
{
    TArray<uint8> Raw, UVFile;
    if (!FFileHelper::LoadFileToArray(Raw,*(Dir/(Id+TEXT(".mesh")))) || Raw.IsEmpty() || Raw.Num()%sizeof(FPanel))
        return false;
    const int32 Count=Raw.Num()/sizeof(FPanel);
    if (Web && (!FFileHelper::LoadFileToArray(UVFile,*(Dir/(Id+TEXT(".uv")))) ||
                UVFile.Num()!=int64(Count)*4*sizeof(FVector2f))) return false;
    FMeshDescription D;
    FStaticMeshAttributes Attr(D);
    Attr.Register();
    D.ReserveNewVertices(Count*4);
    D.ReserveNewVertexInstances(Count*4);
    D.ReserveNewEdges(Count*5);
    D.ReserveNewTriangles(Count*2);
    D.ReserveNewPolygons(Count*2);
    auto Positions=Attr.GetVertexPositions();
    auto UV=Attr.GetVertexInstanceUVs();
    UV.SetNumChannels(1);
    auto Colors=Attr.GetVertexInstanceColors();
    auto Normals=Attr.GetVertexInstanceNormals();
    auto Tangents=Attr.GetVertexInstanceTangents();
    auto Signs=Attr.GetVertexInstanceBinormalSigns();
    auto Names=Attr.GetPolygonGroupMaterialSlotNames();
    TArray<FPolygonGroupID> Groups;
    for (auto* M:Materials)
    {
        auto G=D.CreatePolygonGroup();
        Names[G]=M->GetFName();
        Groups.Add(G);
    }
    constexpr float Metres[]={2,2,3,2,2,.4f,1,.8f};
    for (int32 I=0; I<Count; ++I)
    {
        FPanel Q;
        FMemory::Memcpy(&Q,Raw.GetData()+I*sizeof(Q),sizeof(Q));
        const int32 Slot=Web?0:Q.Slot;
        if (!Groups.IsValidIndex(Slot)) return false;
        const FVector3f A=Q.P[1]-Q.P[0], B=Q.P[2]-Q.P[0];
        const FVector3f Z=(A^B).GetSafeNormal(1.e-19f);
        if (Z.IsZero()) continue;
        // Project onto the dominant plane, continuously across brick joints.
        const FVector3f Abs=Z.GetAbs();
        const bool Up=Abs.Z>FMath::Max(Abs.X,Abs.Y);
        const FVector3f U=(!Up && Abs.X>Abs.Y)?FVector3f(0,-FMath::Sign(Z.X),0):FVector3f(Up?1.f:FMath::Sign(Z.Y),0,0);
        const FVector3f V=Up?FVector3f(0,1,0):FVector3f(0,0,-1);
        const FVector3f X=(U-Z*(U|Z)).GetSafeNormal();
        FLinearColor C=FLinearColor::FromSRGBColor(FColor(Q.R,Q.G,Q.B));
        const int32 N=Q.P[2]==Q.P[3]?3:4;
        FVertexInstanceID VI[4];
        for (int32 J=0; J<N; ++J)
        {
            const FVector3f P=Q.P[J];
            const FVertexID Vertex=D.CreateVertex();
            Positions[Vertex]=P*100.f;
            VI[J]=D.CreateVertexInstance(Vertex);
            FVector2f ST((P|U)/Metres[Slot],(P|V)/Metres[Slot]);
            if (Web) FMemory::Memcpy(&ST,UVFile.GetData()+(4*I+J)*sizeof(ST),sizeof(ST));
            UV.Set(VI[J],0,ST);
            const float Rain=.24f*(1+FMath::Sin(2.83f*P.X+P.Y+.21f*P.Z));
            const float Dirt=(Q.Slot==5 || Q.Slot==6)?0.f:FMath::Clamp(Rain+.49f-P.Z*.18f,.06f,.92f);
            Colors[VI[J]]=FVector4f(C.R,C.G,C.B,1-Dirt);
            Normals[VI[J]]=Z;
            Tangents[VI[J]]=X;
            Signs[VI[J]]=((Z^X)|V)<0?-1.f:1.f;
        }
        FVertexInstanceID T[]={VI[0],VI[2],VI[1]};
        D.CreateTriangle(Groups[Slot],T);
        if (N==4 && (B^(Q.P[3]-Q.P[0])).SizeSquared()>1.e-19f)
        {
            FVertexInstanceID R[]={VI[0],VI[3],VI[2]};
            D.CreateTriangle(Groups[Slot],R);
        }
    }
    const FString Name=TEXT("SM_")+Id, Path=Root/Name;
    UPackage* Package=CreatePackage(*Path);
    Package->FullyLoad();
    UStaticMesh* Mesh=NewObject<UStaticMesh>(Package,*Name,RF_Public|RF_Standalone);
    for (auto* M:Materials) Mesh->GetStaticMaterials().Add(FStaticMaterial(M,M->GetFName(),M->GetFName()));
    Mesh->bSupportRayTracing=false;
    Mesh->GetNaniteSettings().bEnabled=!Web;
    Mesh->GetNaniteSettings().KeepPercentTriangles=1.f;
    Mesh->GetNaniteSettings().TargetMinimumResidencyInKB=128;
    auto& S=Mesh->AddSourceModel().BuildSettings;
    S.bRecomputeNormals=S.bRecomputeTangents=S.bGenerateLightmapUVs=false;
    S.bUseFullPrecisionUVs=!Web;
    S.DistanceFieldResolutionScale=Web?0.f:.72f;
    S.bRemoveDegenerates=true;
    Mesh->CreateMeshDescription(0,MoveTemp(D));
    Mesh->CommitMeshDescription(0);
    Mesh->Build(false);
    if (!Save(Mesh) || (!Web && !Mesh->HasValidNaniteData())) return false;
    UE_LOG(LogTemp,Display,TEXT("T49 baked %s triangles=%d nanite=%d"),*Id,
           Web?Mesh->GetNumTriangles(0):Mesh->GetNumNaniteTriangles(),Mesh->HasValidNaniteData());
    Mesh->ClearMeshDescriptions();
    return true;
}
}
#endif

int32 UT49BakeCommandlet::Main(const FString& Params)
{
#if WITH_EDITOR
    if (FParse::Param(*Params,TEXT("Strip49")))
    {
        for (auto N:{TEXT("V6/BlokGundogdu"),TEXT("V6/BlokCumhuriyet"),TEXT("V6/BlokBulvar"),
                     TEXT("V6/BlokKonak"),TEXT("Sokak/IskeleYeni")})
            if (!T49Bake::Strip(FString(TEXT("/Game/"))+N)) return 3;
        return 0;
    }
    const bool Web=FParse::Param(*Params,TEXT("Web49"));
    const FString Dir=FPaths::ProjectDir()/(Web?TEXT("work/t49/web"):TEXT("work/t49/mac"));
    const FString Root=Web?TEXT("/Game/Genis/T49Web"):TEXT("/Game/Genis/T49");
    TArray<UMaterialInterface*> Materials;
    for (const TCHAR* Label:{TEXT("Siva"),TEXT("Boya"),TEXT("Tas"),TEXT("Mermer"),TEXT("Beton"),TEXT("Cam"),TEXT("Metal"),TEXT("Ahsap")})
    {
        const FString Name=FString(TEXT("M_"))+(Web?TEXT("Atlas"):Label);
        auto* Mat=LoadObject<UMaterialInterface>(nullptr,*(Root/(Name+TEXT(".")+Name)));
        if (!Mat) return 1;
        Materials.Add(Mat);
        if (Web) break;
    }
    TArray<FString> Ids;
    if (!FFileHelper::LoadFileToStringArray(Ids,*(Dir/TEXT("list.txt"))) || Ids.IsEmpty()) return 1;
    for (const FString& Id:Ids)
    {
        uint64 Free=0,Total=0;
        if (!FPlatformMisc::GetDiskTotalAndFreeSpace(FPaths::ProjectDir(),Total,Free) || Free<30ull*1024*1024*1024) return 4;
        if (!T49Bake::Emit(Root,Dir,Id,Web,Materials)) return 2;
    }
    return 0;
#else
    return 1;
#endif
}
