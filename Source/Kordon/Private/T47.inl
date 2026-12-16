// Editor -game only. One process per take, one row per fixed 30 Hz step.
// Scripts/t47_tekrar.py converts the time samples to camera rows offline.
if(bCekim && FParse::Param(FCommandLine::Get(),TEXT("T47Tekrar")))
{
 static const bool Detay=FParse::Param(FCommandLine::Get(),TEXT("T48Detay"));
 static const FString Dizin=FPaths::ProjectDir()/(Detay?TEXT("work/t48/"):TEXT("work/t47/"));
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
  Kalite(true);
  PC->GetHUD()->bShowHUD=false;
  Isaret->SetActorHiddenInGame(true);
  Motor->SetActorHiddenInGame(true);
  Fotograf=GetWorld()->SpawnActor<ACameraActor>();
  PC->SetViewTarget(Fotograf);
  auto* Kamera=Fotograf->GetCameraComponent();
  Kamera->bConstrainAspectRatio=false;
  auto& PP=Kamera->PostProcessSettings;
  PP.bOverride_MotionBlurAmount=true;PP.MotionBlurAmount=0;
  PP.bOverride_AutoExposureBias=true;PP.AutoExposureBias=-.22f;
  for(TActorIterator<ADirectionalLight> I(GetWorld());I;++I)
  {
   I->SetActorRotation(FRotator(-43.,163.,0.));
   if(auto* L=I->GetComponentByClass<UDirectionalLightComponent>())
   {
    L->SetIntensity(79000.f);
    L->SetTemperature(5650.f);
   }
  }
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
 if(S.Num()!=(Detay?9:8)){FPlatformMisc::RequestExit(false);return;}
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
 if(Detay)
 {
  extern bool T48Sahne(UWorld*,AActor*,const FVector&,int32,bool);
  if(!T48Sahne(GetWorld(),Sokak,Konum,int32(Oku(8)),Oku(6)>0))
  {
   UE_LOG(LogTemp,Error,TEXT("T48 incomplete at step %d"),Indis);
   FPlatformMisc::RequestExit(false);return;
  }
 }
 Ses->Ilerle(Gercek,Motor,false);
 Sokak->Ilerle(FMath::Min(DeltaSeconds,.05f),Motor);
 // The original seated extras have no corresponding chairs in the film sets.
 if(Detay)for(auto& Y:Sokak->Yayalar)
 {
  if(Y.Tur!=3 || Y.P.X>0)continue;
  if(Y.Ten)Y.Ten->SetHiddenInGame(true);
  if(Y.Esya)Y.Esya->SetHiddenInGame(true);
 }
 Fotograf->SetActorLocationAndRotation(Konum,FRotator(Oku(4),Oku(3),0));
 Kamera->SetFieldOfView(Oku(5));
 if(Oku(7)>0)FScreenshotRequest::RequestScreenshot(false);
 return;
}
