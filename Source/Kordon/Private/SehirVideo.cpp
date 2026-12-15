#include "KuryeGameMode.h"
#include "KuryeHedef.h"
#include "KuryeMotor.h"
#include "KuryeSes.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/PlayerController.h"
#include "AudioMixerBlueprintLibrary.h"
#include "UnrealClient.h"

void AKuryeGameMode::SehirVideo(AKuryeMotor* Motor)
{
#if WITH_EDITOR
 // The fixed-step route runs uninterrupted. Cut the same ten seconds from
 // the picture and the master submix (see video-v9.sh).
 const int K=Cekim++;
 auto* PC=GetWorld()->GetFirstPlayerController();
 static FDelegateHandle Kayit;
 if(K==0)
 {
  Isaret->SetActorHiddenInGame(true);
  Fotograf=GetWorld()->SpawnActor<ACameraActor>();
  Fotograf->GetCameraComponent()->bConstrainAspectRatio=false;
  const auto Yol=FPaths::ProjectDir()/TEXT("work/v9/video.bgra");
  TSharedPtr<FArchive> Dosya(IFileManager::Get().CreateFileWriter(*Yol));
  check(Dosya);
  Kayit=UGameViewportClient::OnScreenshotCaptured().AddLambda([Dosya](int W,int H,const TArray<FColor>& Kare)
  {
   check(W==1920 && H==1080 && Kare.Num()==W*H);
   Dosya->Serialize(const_cast<FColor*>(Kare.GetData()),Kare.Num()*sizeof(FColor));
  });
  UAudioMixerBlueprintLibrary::StartRecordingOutput(this,46);
 }
 const bool Iskele=K>=1140;
 if((K>=201 && K<393) || Iskele)
 {
  const double T=FMath::Clamp(Iskele?(K-1140)/180.:(K-201)/192.,0.,1.);
  const FVector V=Ses->VapurKonum(Iskele);
  const FVector A=Iskele?FMath::Lerp(FVector(980,-57400,1640),FVector(6460,-58050,675),T):
   FMath::Lerp(FVector(5100,-4800,520),FVector(6440,-7050,395),T);
  const FVector B=V+(Iskele?FVector(0,-1120+890*T,440):FVector(0,450,450));
  Fotograf->SetActorLocationAndRotation(A,(B-A).Rotation());
  Fotograf->GetCameraComponent()->SetFieldOfView(Iskele?61:28-9*T);
  if(PC->GetViewTarget()!=Fotograf)PC->SetViewTarget(Fotograf);
  if(K%30==0)UE_LOG(LogTemp,Display,TEXT("KURYE SEHIR kamera=%d iskele=%d mesafe=%.2f tekne=%s"),K,Iskele,FVector::Dist(A,V)*.01,*V.ToString());
 }
 else if(K==393)PC->SetViewTarget(Motor);
 if(K<740 || (K>=1040 && K<1320))FScreenshotRequest::RequestScreenshot(false);
 if(K==1320)
 {
  UGameViewportClient::OnScreenshotCaptured().Remove(Kayit);
  UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,"v9sehir","");
 }
 if(K>1400)FPlatformMisc::RequestExit(false);
#endif
}
