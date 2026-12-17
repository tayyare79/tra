// Editor -game only. One process per take, one row per fixed 30 Hz step.
// Scripts/t47_tekrar.py converts the time samples to camera rows offline.
if(FParse::Param(FCommandLine::Get(),TEXT("T47Tekrar")))
{
 // Camera and output path only. Keep gameplay lighting, quality, crowds and buildings.
 static const FString Dizin=FPaths::ProjectDir()/TEXT("work/t49/");
 static TArray<FString> Satir;
 static int Indis=0;
 static FDelegateHandle Kayit;
 if(!Fotograf)
 {
  if(!FFileHelper::LoadFileToStringArray(Satir,*(Dizin+"tekrar.txt")) || Satir.IsEmpty())
  {
   UE_LOG(LogTemp,Error,TEXT("T47 missing camera track"));
   FPlatformMisc::RequestExit(false);return;
  }
  bIsiniyor=false;
  PC->GetHUD()->bShowHUD=false;
  Isaret->SetActorHiddenInGame(true);
  Motor->SetActorHiddenInGame(true);
  Fotograf=GetWorld()->SpawnActor<ACameraActor>();
  PC->SetViewTarget(Fotograf);
  auto* Kamera=Fotograf->GetCameraComponent();
  Kamera->bConstrainAspectRatio=false;
  TSharedPtr<FArchive> Dosya(IFileManager::Get().CreateFileWriter(*(Dizin+"tekrar.bgra")));
  if(!Dosya){FPlatformMisc::RequestExit(false);return;}
  Kayit=UGameViewportClient::OnScreenshotCaptured().AddLambda([Dosya](int W,int H,const TArray<FColor>& P)
  {
   check(P.Num()==W*H);
   Dosya->Serialize(const_cast<FColor*>(P.GetData()),P.Num()*sizeof(FColor));
  });
 }
 if(Indis>=Satir.Num())
 {
  UGameViewportClient::OnScreenshotCaptured().Remove(Kayit);
  UE_LOG(LogTemp,Display,TEXT("T47 done steps=%d"),Indis);
  FPlatformMisc::RequestExit(false);return;
 }
 TArray<FString> S;
 Satir[Indis++].ParseIntoArrayWS(S);
 if(S.Num()!=8){FPlatformMisc::RequestExit(false);return;}
 auto Oku=[&](int N){return FCString::Atod(*S[N]);};
 const FVector Konum(Oku(0),Oku(1),Oku(2));
 auto* Kamera=Fotograf->GetCameraComponent();
 if(Oku(6)>0)
 {
  Motor->Yerlestir(Konum,-90);
  Sokak->Akis(Konum.Y);
  Kamera->NotifyCameraCut();
  UE_LOG(LogTemp,Display,TEXT("T47 step %d at %s"),Indis,*Konum.ToString());
 }
 Ses->Ilerle(Gercek,Motor,false);
 Sokak->Ilerle(FMath::Min(DeltaSeconds,.05f),Motor);
 Fotograf->SetActorLocationAndRotation(Konum,FRotator(Oku(4),Oku(3),0));
 Kamera->SetFieldOfView(Oku(5));
 if(Oku(7)>0)FScreenshotRequest::RequestScreenshot(false);
 return;
}
