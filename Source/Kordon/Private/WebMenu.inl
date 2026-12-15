// Shared words 0..3 are written by the page, 4..31 and the timing ring by UE.
// Poll before world tick, even while the game clock is paused.
#if PLATFORM_WASM
#include <atomic>
#include <emscripten/emscripten.h>
#include "Misc/CoreDelegates.h"
#include "Misc/App.h"
namespace TraWeb
{
 static std::atomic<int32> Words[32+16384]{};
 static_assert(sizeof(Words[0])==4);
 static void Set(const TCHAR* Name,int Value)
 {
  if(auto* C=IConsoleManager::Get().FindConsoleVariable(Name))C->Set(Value,ECVF_SetByCode);
 }
 static void Connect(AKuryeGameMode* Game)
 {
  Set(TEXT("r.Streaming.PoolSize"),768);
  Set(TEXT("r.Streaming.UseFixedPoolSize"),1);
  Set(TEXT("r.DynamicRes.OperationMode"),0);
  MAIN_THREAD_ASYNC_EM_ASM({
   if(globalThis["traConnect"])globalThis["traConnect"](HEAP32.buffer, $0);
  }, double(reinterpret_cast<UPTRINT>(Words)));
  FCoreDelegates::OnBeginFrame.AddWeakLambda(Game,[Game]()
  {
   if(!Game->GetWorld() || !Game->Ses)return;
   int Quality=FMath::Clamp(Words[1].load(),0,2);
   static int Prev=-1;
   if(Prev!=Quality)
   {
    Prev=Quality;
    Set(TEXT("r.ScreenPercentage"),Quality==2?100:Quality==1?80:60);
    Set(TEXT("r.ShadowQuality"),Quality==2?4:Quality==1?3:0);
    Set(TEXT("r.BloomQuality"),Quality==2?4:Quality==1?2:0);
   }
   Game->Ses->WebVolume=FMath::Clamp(Words[3].load(),0,100)*.01f;
   const bool Pause=Words[0].load()!=1;
   FApp::SetVolumeMultiplier(Pause?0.f:FMath::Clamp(Words[2].load(),0,100)*.01f);
   if(!Game->bIsiniyor)
   {
    if(Pause!=UGameplayStatics::IsGamePaused(Game))
    {
     if(auto* PC=Game->GetWorld()->GetFirstPlayerController())PC->FlushPressedKeys();
     UGameplayStatics::SetGamePaused(Game,Pause);
    }
    Words[4]=UGameplayStatics::IsGamePaused(Game)?2:1;
    Words[5]=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"))->GetInt();
   }
  });
 }
 static void Sample(AKuryeGameMode* G, AKuryeMotor* M, AKuryeSokak* S)
 {
  const double Now=FPlatformTime::Seconds();
  static double Last=0;
  const int32 Frame=Words[6].load();
  Words[32+(Frame&16383)]=Last?FMath::RoundToInt(FMath::Min(1000.,Now-Last)*1e6):0;
  Last=Now;
  Words[7]=M->GetActorLocation().X;
  Words[8]=M->GetActorLocation().Y;
  Words[9]=M->GetSpeedKmh()*10;
  Words[10]=G->KalanSure*1000;
  Words[11]=G->Teslimat;
  Words[12]=G->Para;
  Words[13]=G->bPaketAlindi;
  Words[14]=G->Can;
  Words[15]=S->Gorulen;
  Words[16]=S->KopekAdim;
  Words[17]=S->Temas;
  Words[18]=S->Toparlandi;
  Words[19]=S->Fizikli;
  Words[20]=G->Ses->Tepe;
  Words[21]=G->Ses->WebRadio;
  Words[22]=G->Ses->Calan.Contains("kopek_havlama");
  Words[23]=S->Donen;
  Words[24]=G->Ses->WebLines;
  Words[25]=G->Ses->WebReactions;
  Words[26]=G->HedefKonum.X;
  Words[27]=G->HedefKonum.Y;
  Words[28]=M->GetActorRotation().Yaw*100;
  Words[29]=G->Ses->WebVolume*100+.5f;
  Words[30]=FApp::GetVolumeMultiplier()*100+.5f;
  Words[6]=Frame+1;
 }
}
#endif
