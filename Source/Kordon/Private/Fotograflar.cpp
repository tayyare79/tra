#include "KuryeGameMode.h"
#include "KuryeMotor.h"
#include "KuryeSokak.h"
#include "KuryeHedef.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "UnrealClient.h"

void AKuryeGameMode::YeniKare(AKuryeMotor* M,float Dt)
{
	const bool V4=FParse::Param(FCommandLine::Get(),TEXT("V4"));
 static const TCHAR* Dort[]={TEXT("v4-kordon-sinematik"),TEXT("v4-kafe"),TEXT("v4-motor-surucu"),TEXT("v4-cim"),TEXT("v4-yakin-insanlar"),TEXT("v4-kacan-yayalar")};
 const bool V3=FParse::Param(FCommandLine::Get(),TEXT("V3"));
	static const TCHAR* Yeni[]={TEXT("kordon-sinematik-v3"),TEXT("fab-metahuman-kafe"),TEXT("kalabalik-v3"),
		TEXT("fab-araclar"),TEXT("karsiyaka-v2")};
	static const TCHAR* Ad[]={TEXT("kordon-sinematik-v2"),TEXT("npc-kafe-yakin"),TEXT("npc-kalabalik"),
		TEXT("fizik-arac"),TEXT("fizik-yaya"),TEXT("fizik-kafe")};
	if(bFoto)
	{
		if(FScreenshotRequest::IsScreenshotRequested())return;
		if(++Cekim>=(V3?5:6)){FPlatformMisc::RequestExit(false);return;}
		Sayac=0;bFoto=false;
	}
	if(!Fotograf)
	{
#if WITH_EDITOR
		if(FParse::Param(FCommandLine::Get(),TEXT("TerasCek")))Cekim=5;
#endif
		Kalite(true);
		Isaret->SetActorHiddenInGame(true);
		Fotograf=GetWorld()->SpawnActor<ACameraActor>();
		GetWorld()->GetFirstPlayerController()->SetViewTarget(Fotograf);
	}
	if(Sayac==0)
	{
		auto* K=Fotograf->GetCameraComponent();
		K->bConstrainAspectRatio=false;
		K->PostProcessSettings.bOverride_AutoExposureBias=true;
		K->PostProcessSettings.AutoExposureBias=.4;
		FVector A,B;float Fov=65;
		M->SetActorHiddenInGame(Cekim==1 || Cekim==2);
		if(V4)
  {
   M->SetActorHiddenInGame(Cekim==1 || Cekim==3 || Cekim==4);
   K->PostProcessSettings.AutoExposureBias=-.25;
   FVector L=Sokak->CimHedef(),Y=Sokak->KacisHedef();
   switch(Cekim)
   {
   case 0:A={-270,450,171};B={144,-631,133};Fov=76;M->Yerlestir({-101,-51,0},-90);break;
   case 1:A={-449,-612,157};B={-636,-748,111};Fov=50;K->PostProcessSettings.AutoExposureBias=-1.46;M->Yerlestir({-555,-640,11},0);break;
   case 2:A={-228,-396,101};B={-45,-121,87};Fov=60;M->Yerlestir({-45,-120,0},-78);break;
   case 3:A=L+FVector(-451,180,235);B=L+FVector(16,-79,42);Fov=73;M->Yerlestir(L,0);break;
   case 4:A=Y+FVector(246,72,154);B=Y+FVector(0,0,136);Fov=41;K->PostProcessSettings.AutoExposureBias=-1.32;M->Yerlestir(Y,0);break;
   default:A=Y+FVector(-293,-423,112);B=Y+FVector(63,121,107);Fov=57;M->Yerlestir(Y+FVector(-28,510,0),-90);break;
   }
  }
  else if(V3)
		{
			M->SetActorHiddenInGame(Cekim!=0);
			switch(Cekim)
			{
			case 0:A={-242,470,175};B={162,-626,147};Fov=81;M->Yerlestir({-107,-45,0},-90);break;
			case 1:A={-532,-653,144};B={-658,-745,124};Fov=42;K->PostProcessSettings.AutoExposureBias=-1.25;M->Yerlestir({-548,-630,11},0);break;
			case 2:A={1175,-7840,212};B={1080,-9770,128};Fov=48;M->Yerlestir({1110,-8300,0},0);break;
			case 3:A={64,-125,97};B={525,-638,81};Fov=69;M->Yerlestir({220,-440,0},-90);break;
			default:A={7415,-8480,235};B={10215,-3950,376};Fov=26;M->Yerlestir({6790,-6050,9},0);break;
			}
		}
		else switch(Cekim)
		{
		case 0:A={-298,528,206};B={240,-626,164};Fov=81;M->Yerlestir({-111,-20,0},-90);break;
		case 1:A={-512,-548,147};B={-618,-748,122};Fov=59;K->PostProcessSettings.AutoExposureBias=-.44;M->Yerlestir({-560,-524,11},0);break;
		case 2:A={1032,-7880,202};B={1070,-10740,160};Fov=43;M->Yerlestir({889,-8780,0},0);break;
		case 3:A={115,80,211};B={524,-264,83};M->Yerlestir({468,129,0},-90);break;
		case 4:
		{
			FVector Y=Sokak->IlkYaya();
			A=Y+FVector(-474,-285,145);B=Y+FVector(0,-298,65);M->Yerlestir(Y+FVector(0,526,0),-90);break;
		}
		default:A={-718,-468,275};B={-755,-264,76};Fov=87;K->PostProcessSettings.AutoExposureBias=-.82;M->Yerlestir({-405,-275,0},180);break;
		}
#if WITH_EDITOR
		if(!V4 && Cekim==5)
  {
			// A glancing strike separates the chairs from the table in the shot.
			A={-633,-455,179};B={-716,-264,114};Fov=96;
			M->Yerlestir({-405,-237,0},180);
		}
#endif
		K->SetFieldOfView(Fov);
		Fotograf->SetActorLocationAndRotation(A,(B-A).Rotation());
	}
	if(V4 && Cekim==5 && Sayac<1.5f && Sayac+Dt>=1.5f)M->Yerlestir(Sokak->KacisHedef()+FVector(-28,510,0),-90,900);
 if(!V3 && !V4 && Sayac<1.3f && Sayac+Dt>=1.3f)
	{
		if(Cekim==3)M->Yerlestir({468,120,0},-90,1610);
		if(Cekim==4)M->Yerlestir(Sokak->IlkYaya()+FVector(0,175,0),-90,870);
#if WITH_EDITOR
		if(Cekim==5)M->Yerlestir({-405,-237,0},180,745);
#else
		if(Cekim==5)M->Yerlestir({-405,-275,0},180,932);
#endif
	}
	Sayac+=Dt;
	const float Sure[]={2.5,2.,2.,1.71,2.14,1.86};
	float An=Sure[Cekim];
#if WITH_EDITOR
	if(Cekim==5)An=1.85f;
#endif
	if(V4)An=Cekim==5?1.79f:2.35f;
 if(Sayac>An)
	{
		const FString File=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("renders")/(FString(V4?Dort[Cekim]:V3?Yeni[Cekim]:Ad[Cekim])+TEXT(".png")));
		FScreenshotRequest::RequestScreenshot(File,false,false);
		bFoto=true;
		UE_LOG(LogTemp,Display,TEXT("KURYE foto %s"),*File);
	}
}

#include "AudioMixerBlueprintLibrary.h"
void AKuryeGameMode::Video(AKuryeMotor* M,float Dt)
{
 const int KareNo=Cekim++;
 const bool V8=FParse::Param(FCommandLine::Get(),TEXT("V8Video"));
 const int KareSayisi=V8?690:bRadyoPilot?585:720;
 if(!KareNo)UAudioMixerBlueprintLibrary::StartRecordingOutput(this,26);
 if(KareNo<KareSayisi)
 {
  TestGaz=KareNo<278?1:0;TestYon=0;
  if(KareNo==312)M->Yerlestir(Sokak->DostHedef()+FVector(183,720,0),-90,570);
  if(KareNo==425)M->Yerlestir(Sokak->PiknikHedef()-FVector(860,0,0),0,805);
  if(V8 && KareNo==550)Hasar(100);
  if(KareNo==650){TestGaz=1;M->Yerlestir({-110,1160,0},-90,690);}
  if(KareNo>650)TestGaz=1;
  FString Ad=FPaths::ProjectDir()/(V8?TEXT("work/v8/video"):bRadyoPilot?TEXT("work/v7/video"):TEXT("work/v5/video"))/FString::Printf(TEXT("k%04d.png"),KareNo);
  FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Ad),true,false);
 }
 if(KareNo==KareSayisi)UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,V8?"v8radyo":bRadyoPilot?"v7radyo":"v5oyun","");
 if(KareNo>KareSayisi+80)FPlatformMisc::RequestExit(false);
}

void AKuryeGameMode::BesKare(AKuryeMotor* M,float Dt)
{
 static const TCHAR* Adlar[]={TEXT("kordon-sinematik"),TEXT("scooter"),TEXT("cim"),TEXT("kopek"),TEXT("carpma"),TEXT("kalkan-sinirli"),TEXT("can")};
 if(bFoto)
 {
  if(FScreenshotRequest::IsScreenshotRequested())return;
  bFoto=false;Sayac=0;
  if(++Cekim==7){FPlatformMisc::RequestExit(false);return;}
 }
 if(!Fotograf)
 {
  Kalite(true);
  Isaret->SetActorHiddenInGame(true);
  Fotograf=GetWorld()->SpawnActor<ACameraActor>();
  GetWorld()->GetFirstPlayerController()->SetViewTarget(Fotograf);
 }
 auto* K=Fotograf->GetCameraComponent();
 const FVector L=Sokak->CimHedef(),Y=Sokak->PiknikHedef();
 if(!Sayac)
 {
  K->bConstrainAspectRatio=false;
  K->PostProcessSettings.bOverride_AutoExposureBias=true;
  K->PostProcessSettings.AutoExposureBias=-.44;
  FVector A,B;float Fov=60;
  M->SetActorHiddenInGame(Cekim==2 || Cekim==3);
  switch(Cekim)
  {
   case 0:A={-270,450,171};B={144,-631,133};Fov=76;M->Yerlestir({-101,-51,0},-90);break;
   case 1:A={-346,-382,117};B={-70,-121,86};Fov=57;M->Yerlestir({-70,-120,0},-81);break;
   case 2:A=L+FVector(489,229,158);B=L+FVector(0,1,46);Fov=77;K->PostProcessSettings.AutoExposureBias=-1.37;M->Yerlestir(L,0);break;
   case 3:A=Sokak->DostHedef()+FVector(366,121,74);B=Sokak->DostHedef()+FVector(0,0,71);M->Yerlestir(B+FVector(-367,0,0),0);break;
   case 4:A=Y+FVector(-150,-464,126);B=Y+FVector(-22,0,78);M->Yerlestir(Y-FVector(338,0,0),0);break;
   case 5:A=Y+FVector(-168,-380,140);B=Y+FVector(69,0,90);break;
   default:GetWorld()->GetFirstPlayerController()->SetViewTarget(M);TestGaz=0;A=B=Y;break;
  }
  K->SetFieldOfView(Fov);Fotograf->SetActorLocationAndRotation(A,(B-A).Rotation());
 }
 if(Cekim==3)
 {
  FVector B;
  FVector A=Sokak->DostKamera(B);
  K->SetFieldOfView(56);
  K->PostProcessSettings.AutoExposureBias=-.95;
  Fotograf->SetActorLocationAndRotation(A,(B-A).Rotation());
 }
 if(Cekim==4 && Sayac<1.25 && Sayac+Dt>=1.25)M->Yerlestir(Y-FVector(298,0,0),0,911);
 if(Cekim==5)
 {
  FVector B=Sokak->TepkiHedef()+FVector(0,0,91),A=B+FVector(-227,-338,20);
  Fotograf->SetActorLocationAndRotation(A,(B-A).Rotation());
  K->SetFieldOfView(51);
 }
 if(Cekim==6 && Sayac<1.6 && Sayac+Dt>=1.6)Hasar(78);
 Sayac+=Dt;
 const float Sure[]={2.4,2.1,2.4,1.4,1.59,3.4,1.79};
 if(Sayac>Sure[Cekim])
 {
  const FString File=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("renders")/(FString("v5-")+Adlar[Cekim]+".png"));
  FScreenshotRequest::RequestScreenshot(File,Cekim==6,false);
  bFoto=true;
  UE_LOG(LogTemp,Display,TEXT("KURYE foto %s"),*File);
 }
}

// -KuryeCekim -RotaTest -MarkaCekim. First shot uses the unmodified spring arm in motion.
void AKuryeGameMode::MarkaKare(AKuryeMotor* M,float Dt)
{
 struct FKare {const TCHAR* Ad; float Yon; FVector Kamera,Odak; float Fov,EV;};
 const FKare Plan[]={
  {TEXT("arka"),0,{},{},0,0},
  {TEXT("yan"),-66,{48,399,99},{-4,0,88},48,-.55},
  {TEXT("yakin"),125,{-241,-64,151},{-70,0,118},39,-.75},
  {TEXT("gunbatimi"),-163,{-240,179,113},{-23,0,113},45,-.62},
  {TEXT("kalkan"),-66,{193,48,86},{51,0,77},39,-.66},
  {TEXT("sol"),63,{70,-415,99},{-6,0,86},48,-.55},
  {TEXT("sahil"),-69,{-234,185,104},{-20,0,112},49,-.25}
 };
 if(bFoto)
 {
  if(FScreenshotRequest::IsScreenshotRequested())return;
  bFoto=false;Sayac=0;
  if(++Cekim==UE_ARRAY_COUNT(Plan)){FPlatformMisc::RequestExit(false);return;}
 }
 const auto& F=Plan[Cekim];
 if(!Cekim)
 {
  if(!Sayac)M->Yerlestir(M->GetActorLocation(),-90,640);
  RotaPilot(M,Dt);
 }
 else if(!Sayac)
 {
  TestGaz=TestYon=0;
  if(!Fotograf)
  {
   Kalite(true);
   Fotograf=GetWorld()->SpawnActor<ACameraActor>();
   GetWorld()->GetFirstPlayerController()->SetViewTarget(Fotograf);
   Isaret->SetActorHiddenInGame(true);
  }
  const double Y=Cekim==1?-6910:Cekim==5?-6180:Cekim==6?-7340:-8760;
  M->Yerlestir({AKuryeSokak::Kiyi(Y)-(Cekim==1||Cekim>=5?135:239),Y,0},F.Yon);
  const FTransform T=M->GetActorTransform();
  auto* K=Fotograf->GetCameraComponent();
  K->bConstrainAspectRatio=false;
  K->PostProcessSettings.bOverride_AutoExposureBias=true;
  K->PostProcessSettings.AutoExposureBias=F.EV;
  K->SetFieldOfView(F.Fov);
  Fotograf->SetActorLocationAndRotation(T.TransformPosition(F.Kamera),T.TransformVector(F.Odak-F.Kamera).Rotation());
 }
 Sayac+=Dt;
 if(Sayac>(Cekim?2.1f:4.2f))
 {
  const FString File=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("renders")/(FString("v10-logo-")+F.Ad+".png"));
  UE_LOG(LogTemp,Display,TEXT("MARKA FOTO %s kmh=%.1f"),F.Ad,M->GetSpeedKmh());
  FScreenshotRequest::RequestScreenshot(File,!Cekim,false);bFoto=true;
 }
}
