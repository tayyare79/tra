// Local packaging QA. The first three camera transforms are taken
// from the original camera path. Two closer views check the north facades.
// IDs 6..9 sample the glass from small lateral offsets around view 4.
static int Angle49=[](){int Id=0;FParse::Value(FCommandLine::Get(),TEXT("T49View="),Id);return Id;}();
if(Angle49>=1 && Angle49<=9)
{
 constexpr double Views[][6]={
  {-20.000000,4766.000000,250.000000,125.197633,-0.974000,106.450000},
  {-7.000000,3083.000000,250.000000,-111.987000,28.140000,106.450000},
  {-8.000000,-24419.000000,250.000000,-171.511000,14.470000,106.450000},
  {-1310,6475,1310,94,-21,81},
  {-1550,5870,1660,145,-23,79},
 };
 constexpr double OffsetX[]={-12,-4,4,12};
 const auto& V=Views[Angle49<=5 ? Angle49-1 : 3];
 if(!Fotograf)
 {
  const FVector Position(V[0]+(Angle49>5 ? OffsetX[Angle49-6] : 0),V[1],V[2]);
  Motor->Yerlestir(Position,-90);
  Sokak->Akis(Position.Y);
  Motor->SetActorHiddenInGame(true);
  Isaret->SetActorHiddenInGame(true);
  PC->GetHUD()->bShowHUD=false;
  Fotograf=GetWorld()->SpawnActor<ACameraActor>();
  Fotograf->SetActorLocationAndRotation(Position,FRotator(V[4],V[3],0));
  Fotograf->GetCameraComponent()->bConstrainAspectRatio=false;
  Fotograf->GetCameraComponent()->SetFieldOfView(V[5]);
  PC->SetViewTarget(Fotograf);
  Fotograf->GetCameraComponent()->NotifyCameraCut();
 }
 if(++Cekim==100)
 {
  MAIN_THREAD_ASYNC_EM_ASM({console.log("T49VIEW "+$0);}, Angle49);
 }
 return;
}
