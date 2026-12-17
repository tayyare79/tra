#include "KuryeGameMode.h"
#include "Genis.h"
#include "KuryeSokak.h"
#include "KuryeMotor.h"
#include "KuryeHedef.h"
#include "AudioMixerBlueprintLibrary.h"
#include "UnrealClient.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"

void AKuryeGameMode::BaslangicHazirla()
{
 DurakSirasi=0;
 if(Sokak && bSiparisModu)Sokak->Akis(0);
}
void AKuryeGameMode::SonrakiDurak(AKuryeMotor* M)
{
 const TCHAR* Ad[]={TEXT("Kordon"),TEXT("Gündoğdu Meydanı"),TEXT("Cumhuriyet Meydanı"),TEXT("Konak Meydanı"),
  TEXT("Kıbrıs Şehitleri Caddesi"),TEXT("Alsancak Garı"),TEXT("Lozan Kapısı")};
 const int I=DurakSirasi=(DurakSirasi+1)%7;
 const double Y[]={0,-26900,-38700,-58200};
 const double A[]={-90,-90,-90,-90,-95,-100,-137};
 FVector Q=I<4?FVector(AKuryeSokak::Yol(Y[I])-125,Y[I],0):Izmir::Bolge(I-4);
 Sokak->Akis(Q.Y);
 M->Yerlestir(Q,A[I]);
 Goster(Ad[I],FLinearColor::White,2);
}

void AKuryeGameMode::RotaPilot(AKuryeMotor* M,float Dt)
{
 if(bOlcum && FParse::Param(FCommandLine::Get(),TEXT("AnitPerf")))
 {
  if(Gecen==0)
  {
   Sokak->Akis(-39900);
   M->Yerlestir({2410,-39900,9},-140);
   UE_LOG(LogTemp,Display,TEXT("KURYE ANIT PERF %s"),*M->GetActorLocation().ToString());
  }
  Gecen+=Dt;
  TestGaz=TestYon=0;
  return;
 }
 if(bOlcum && !Basladi)return;
 const FVector P=M->GetActorLocation();
 const double S=-P.Y;
 const double V=M->IleriHiz();
 const bool Bitti=S>=60600;
 // Follow the curb by throttle and steering alone, including the old bottleneck.
 const double Hedef=bOlcum?695.:1700.;
 TestGaz=(Bitti || (bRotaVideo && S>59500))?(V>30?-1:0):FMath::Clamp((Hedef-V)*.031,-1.,1.);
 const double Bak=FMath::Clamp(V*.54,335.,915.);
 auto Serit=[](double D)
 {
  return FMath::Lerp(-100.,AKuryeSokak::Yol(-D)-129.,FMath::SmoothStep(19100.,24800.,D));
 };
 double A=FMath::RadiansToDegrees(FMath::Atan2(Serit(S+Bak)-P.X,Bak));
 TestYon=Bitti?0:FMath::Clamp((A-FRotator::NormalizeAxis(M->GetActorRotation().Yaw+90))*.069,-.43,.43);
 if(Gecen>0)Mesafe+=FVector::Dist2D(P,Onceki);
 if(P.Z<-1 || P.Z>16 || M->Sekme>0 || (Gecen>0 && FVector::Dist2D(P,Onceki)>90))++Kusur;
 if(!Bitti && Gecen>2.5 && V<200)YavasSure+=Dt;
 Onceki=P;
 Gecen+=Dt;
 if(FMath::FloorToInt(Gecen*2)!=FMath::FloorToInt((Gecen-Dt)*2))
  UE_LOG(LogTemp,Display,TEXT("KURYE test t=%.1f konum=%s hiz=%.0f km/sa yaw=%.0f"),Gecen,*P.ToString(),M->GetSpeedKmh(),M->GetActorRotation().Yaw);
 const int Bolge=S<25700?0:S<36500?1:S<46000?2:S<56600?3:4;
 if(Bolge!=SonDurak)
 {
  SonDurak=Bolge;
  Kusur+=Sokak->MalzemeKontrol();
 }
 if(bSehirVideo)SehirVideo(M);
 else if(bRotaVideo)
 {
  const int K=Cekim++;
  if(!K)UAudioMixerBlueprintLibrary::StartRecordingOutput(this,42);
  if(K<1200)
  {
   FString F=FPaths::ProjectDir()/TEXT("work/v6/video")/FString::Printf(TEXT("k%04d.png"),K);
   FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(F),true,false);
  }
  if(K==1200)UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,"v6rota","");
  if(K>1280)FPlatformMisc::RequestExit(false);
 }
 if(!Sonuc && (Bitti || Gecen>(bOlcum?89.7:39.95)))
 {
  Sonuc=true;
  const bool Gecti=Bitti && Kusur==0 && YavasSure<.2 && M->SonTemas.IsNone() && Dogum==0 && Teslimat>=5 && Sokak->Gorulen==15;
  UE_LOG(LogTemp,Display,TEXT("KURYE ROTA %s sn=%.3f metre=%.2f teslim=%d akis=%d kusur=%d yavas=%.3f temas=%s can=%.1f"),
   Gecti?TEXT("PASS"):TEXT("FAIL"),Gecen,Mesafe*.01,Teslimat,Sokak->Gorulen,Kusur,YavasSure,*M->SonTemas.ToString(),Can);
  if(!bOlcum && !bRotaVideo)FPlatformMisc::RequestExitWithStatus(false,Gecti?0:1);
 }
}

void AKuryeGameMode::AltiKare(AKuryeMotor* M,float Dt)
{
 struct FKare {const TCHAR* Ad;FVector A,B;float Fov,EV;};
 const FVector T=Sokak->CocukMerkez();
 const FKare Plan[]={
  {TEXT("kordon-sinematik"),{-277,460,185},{165,-795,169},76,-.55},
  {TEXT("cim"),T+FVector(445,-205,110),T+FVector(0,-395,46),70,-.86},
  {TEXT("cocuk"),T+FVector(43,489,97),T+FVector(0,0,73),62,-.62},
  {TEXT("gundogdu"),{-571,-26450,290},{2290,-28800,1210},81,-.24},
  {TEXT("cumhuriyet-meydani"),{3110,-39370,230},{1200,-40900,478},58,-.25},
  {TEXT("gecis"),{670,-45800,316},{-190,-48700,360},74,-.48},
  {TEXT("konak-saat-kulesi"),{1230,-56050,362},{-193,-60620,1135},66,-.21}
 };
 if(bFoto)
 {
  if(FScreenshotRequest::IsScreenshotRequested())return;
  bFoto=false;Sayac=0;
  if(++Cekim==UE_ARRAY_COUNT(Plan)){FPlatformMisc::RequestExit(false);return;}
 }
 if(!Fotograf)
 {
  Kalite(true);
  Isaret->SetActorHiddenInGame(true);
  Fotograf=GetWorld()->SpawnActor<ACameraActor>();
  GetWorld()->GetFirstPlayerController()->SetViewTarget(Fotograf);
 }
 const auto& F=Plan[Cekim];
 if(Sayac==0)
 {
  M->SetActorHiddenInGame(Cekim!=0);
  M->Yerlestir(Cekim==0?FVector(-101,-51,0):Cekim<3?T+FVector(0,-515,0):F.A,-90);
  auto* K=Fotograf->GetCameraComponent();
  K->bConstrainAspectRatio=false;
  K->PostProcessSettings.bOverride_AutoExposureBias=true;
  K->PostProcessSettings.AutoExposureBias=F.EV;
  K->SetFieldOfView(F.Fov);Fotograf->SetActorLocationAndRotation(F.A,(F.B-F.A).Rotation());
 }
 Sayac+=Dt;
 if(Sayac>1.66)
 {
  Sokak->MalzemeKontrol();
  FString File=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("renders")/(FString("v6-")+F.Ad+".png"));
  FScreenshotRequest::RequestScreenshot(File,false,false);bFoto=true;
  UE_LOG(LogTemp,Display,TEXT("KURYE foto %s"),*File);
 }
}
