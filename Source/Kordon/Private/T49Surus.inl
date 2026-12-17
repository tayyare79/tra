// Editor-only recording on the player's existing spring arm. Throttle is
// supplied in KuryeMotor::Tick. No camera rail or pose writes after launch.
if(!bIsiniyor && FParse::Param(FCommandLine::Get(),TEXT("T49Surus")))
{
 static int Step=0;
 static FDelegateHandle Hook;
 static int Bakiye=0;
 if(!Step)
 {
  Motor->Yerlestir(FVector(-110,-13430,0),-90,808);
  Bakiye=Para;
  Isaret->SetActorHiddenInGame(true);
  PC->GetHUD()->bShowHUD=false;
  TSharedPtr<FArchive> File(IFileManager::Get().CreateFileWriter(*(FPaths::ProjectDir()/TEXT("work/t49/surus.bgra"))));
  if(!File){FPlatformMisc::RequestExit(false);return;}
  Hook=UGameViewportClient::OnScreenshotCaptured().AddLambda([File](int W,int H,const TArray<FColor>& P)
  {
   check(P.Num()==W*H);
   File->Serialize(const_cast<FColor*>(P.GetData()),P.Num()*sizeof(FColor));
  });
 }
 if(Step%15==0)
  UE_LOG(LogTemp,Display,TEXT("T49 ride frame=%d x=%.1f y=%.1f kmh=%.2f contact=%s penalty=%d health=%.1f target=%d"),
    Step,Motor->GetActorLocation().X,Motor->GetActorLocation().Y,Motor->GetSpeedKmh(),*Motor->SonTemas.ToString(),
    int(Para<Bakiye || Ihlal),Can,int(PC->GetViewTarget()==Motor));
 if(Step==336 || Motor->SonTemas!=NAME_None || Kaza>=0 || Ihlal || Para<Bakiye || PC->GetViewTarget()!=Motor)
 {
  UGameViewportClient::OnScreenshotCaptured().Remove(Hook);
  UE_LOG(LogTemp,Display,TEXT("T49 end frames=%d"),Step-36);
  FPlatformMisc::RequestExit(false);
  return;
 }
 if(Step++>=36)FScreenshotRequest::RequestScreenshot(false);
}
