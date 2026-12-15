#include "Anit.h"
#include "KuryeGameMode.h"
#include "KuryeHedef.h"
#include "KuryeMotor.h"
#include "KuryeSes.h"
#include "KuryeSokak.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "UnrealClient.h"

bool AKuryeSokak::AnitYayaTest(AKuryeMotor* M)
{
 for(const auto& Y:Yayalar)if(Anit::Yakin(Y.P,75))return false;
 const int I=Yayalar.Num(), Once=Temas;
 FYaya& Y=Yayalar.Add_GetRef(FYaya{Anit::Merkez+FVector(415,0,0),FVector::ZeroVector,1,120,0,1,-1,0});
 KapsulGuncelle(Y,I,M);
 float Itki=0;
 const bool Sessiz=Y.Kapsul && !YayaTemas(Y.Kapsul,M->GetActorLocation(),FVector::ForwardVector,FVector::ForwardVector,1600,Itki)
  && Temas==Once && Itki==0 && Y.Dusus<0 && !Y.bDusme;
 if(Y.Kapsul){Temaslar.Remove(Y.Kapsul);Y.Kapsul->DestroyComponent();}
 Yayalar.Pop();
 FVector Q=Anit::Merkez;
 Anit::Disari(Q,90);
 return Sessiz && !Anit::Yakin(Q,89);
}

void AKuryeGameMode::AnitTest(AKuryeMotor* M)
{
 auto Bak=[&](const TCHAR* Ad,bool Ok)
 {
  UE_LOG(LogTemp,Display,TEXT("KURYE ANIT %s %s"),Ad,Ok?TEXT("PASS"):TEXT("FAIL"));
  if(!Ok)++Kusur;
 };
 if(++Cekim==1)M->Yerlestir(Anit::Merkez+FVector(625,0,0),180,1600);
 if(Cekim==42)
 {
  bool Sabit=true; int Adet=0;
  for(TActorIterator<AStaticMeshActor> I(GetWorld());I;++I)
  {
   auto* C=I->GetStaticMeshComponent();
   if(!C->GetStaticMesh())continue;
   const FString Ad=C->GetStaticMesh()->GetName();
   if(Ad=="AtliAnit" || Ad=="Suvari" || Ad=="R_sag" || Ad=="R_sol" || Ad=="R_front")
   {
    ++Adet;
    Sabit&=!I->CanBeDamaged() && !C->IsSimulatingPhysics() && C->Mobility==EComponentMobility::Static;
   }
  }
  Bak(TEXT("sabit"),Sabit && Adet==5);
  Bak(TEXT("temas"),M->SonTemas=="AtliAnit" && M->IleriHiz()==0 && M->Sekme==0 &&
      Can==100 && PaketSagligi==100 && FMath::Abs(M->GetActorLocation().X-Anit::Merkez.X-Anit::X-101)<2);
  Bak(TEXT("yaya"),Sokak->AnitYayaTest(M));
  const int Once=Ses->Tetik.Num();
  Ses->Konus(777,1,"carpma",M->GetActorLocation());
  Bak(TEXT("ses"),Ses->Tetik.Num()==Once);
  M->Yerlestir(Anit::Merkez+FVector(430,0,0),0);
 }
 if(Cekim==115)
 {
  const auto P=M->Kamera->GetComponentLocation();
  Bak(TEXT("kamera"),P.X>Anit::Merkez.X+Anit::X && P.X<M->GetActorLocation().X && !Anit::Yakin(P,10));
  for(const FVector D:{FVector(1,0,0),FVector(-1,0,0),FVector(0,1,0),FVector(0,-1,0)})
  {
   FHitResult Hit;
   const FVector O=Anit::Merkez+FVector(0,0,240);
   Bak(TEXT("kamera-tarama"),GetWorld()->SweepSingleByChannel(Hit,O+D*590,O,FQuat::Identity,ECC_Camera,
    FCollisionShape::MakeSphere(14)) && Hit.GetComponent()->ComponentHasTag("AtliAnit") && !Anit::Yakin(Hit.Location,10));
  }
  FPlatformMisc::RequestExitWithStatus(false,Kusur?1:0);
 }
}

void AKuryeGameMode::AnitKare(AKuryeMotor* M,float Dt)
{
 struct FPlan {const TCHAR* Ad; FVector A,B;float Fov,EV;};
 const FPlan Plan[]={
  {TEXT("meydan"),{1210,1000,0},{},78,0},
  {TEXT("on"),{888,0,149},{50,0,493},65,0},
  {TEXT("sag"),{690,-1420,150},{0,0,413},60,0},
  {TEXT("sol"),{194,355,130},{94,84,377},88,1.36},
  {TEXT("capraz"),{1520,-917,139},{0,0,415},54,0},
  {TEXT("diger"),{1600,945,144},{0,0,415},52,-.39},
  {TEXT("profil"),{136,-2320,365},{0,0,401},39.5,0},
  {TEXT("yakin"),{152,-578,652},{51,0,762},29,0},
  {TEXT("portre"),{73,-243,751},{-23,0,808},18,.12},
  {TEXT("kitabe"),{835,-186,471},{185,0,441},27,-.4},
  {TEXT("yuz"),{149,-180,775},{-23,0,807},18,0},
  {TEXT("ters"),{-70,2020,207},{0,0,410},45,1.15},
  {TEXT("kabartma-on"),{696,0,344},{200,0,336},60,0},
  {TEXT("kabartma-sag"),{120,-512,260},{74,-108,309},53,0},
  {TEXT("kabartma-sol"),{80,504,260},{74,108,309},53,0},
  {TEXT("sinematik"),{507,-1169,91},{-19,0,423},70,-.38}
 };
 if(bFoto)
 {
  if(FScreenshotRequest::IsScreenshotRequested())return;
  bFoto=false;Sayac=0;
  if(++Cekim==UE_ARRAY_COUNT(Plan)){FPlatformMisc::RequestExit(false);return;}
 }
 const auto& F=Plan[Cekim];
 if(Sayac==0)
 {
  auto* PC=GetWorld()->GetFirstPlayerController();
  Isaret->SetActorHiddenInGame(true);
  M->Yerlestir(Anit::Merkez+FVector(1210,1000,0),-140);
  if(Cekim==0)
  {
   bCekim=false;
   PC->SetViewTarget(M);
  }
  else
  {
   if(!Fotograf)
   {
    Kalite(true);
    Fotograf=GetWorld()->SpawnActor<ACameraActor>();
    PC->SetViewTarget(Fotograf);
    M->SetActorHiddenInGame(true);
   }
   auto* K=Fotograf->GetCameraComponent();
   K->bConstrainAspectRatio=false;
   K->PostProcessSettings.bOverride_AutoExposureBias=true;
   K->PostProcessSettings.AutoExposureBias=F.EV;
   K->PostProcessSettings.bOverride_WhiteTemp=true;
   K->PostProcessSettings.WhiteTemp=5250;
   K->PostProcessSettings.bOverride_DepthOfFieldFocalDistance=true;
   K->PostProcessSettings.DepthOfFieldFocalDistance=(F.B-F.A).Size();
   K->PostProcessSettings.bOverride_DepthOfFieldFstop=true;
   K->PostProcessSettings.DepthOfFieldFstop=F.Fov<=30?4.f:2.8f;
   K->SetFieldOfView(F.Fov);
   Fotograf->SetActorLocationAndRotation(Anit::Merkez+F.A,(F.B-F.A).Rotation());
  }
 }
 Sayac+=Dt;
 if(Sayac>(Cekim?1.6:3.2))
 {
  const FString File=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("renders")/(FString("v9-ataturk-")+F.Ad+".png"));
  FScreenshotRequest::RequestScreenshot(File,false,false);bFoto=true;
  UE_LOG(LogTemp,Display,TEXT("KURYE foto %s"),*File);
 }
}
