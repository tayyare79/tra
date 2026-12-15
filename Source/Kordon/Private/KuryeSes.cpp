#include "KuryeSes.h"
#include "Anit.h"
#include "RadyoEfekt.h"
#include "Components/StaticMeshComponent.h"
#include "Misc/ConfigCacheIni.h"
#include "KuryeMotor.h"
#include "KuryeSokak.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundAttenuation.h"
#include "GameFramework/PlayerController.h"

UAudioComponent* AKuryeSes::Cal(FName Ad,FVector P,float Gain,float Uzak,bool Loop,USceneComponent* Ana,float Ofset,float Genislik)
{
 auto* Dalga=Banka.FindRef(Ad).Get();
 if(!Dalga)return nullptr;
 auto* C=NewObject<UAudioComponent>(this);
 C->bAutoActivate=false;
 C->bAutoDestroy=!Loop;
 C->bAllowSpatialization=Uzak>0;
 C->SetSound(Dalga);
 C->SetVolumeMultiplier(Gain);
 if(Uzak>0)
 {
  C->bOverrideAttenuation=true;
  auto& A=C->AttenuationOverrides;
  A.bAttenuate=true;
  A.bSpatialize=true;
  A.AttenuationShapeExtents=FVector(FMath::Min(310.f,Uzak*.24f),0,0);
  if(Genislik>0)
  {
   // The bed has its own equal-power distance law. Keep UE panning.
   A.AttenuationShapeExtents.X=Uzak-1;
   A.NonSpatializedRadiusStart=Genislik;
   A.NonSpatializedRadiusEnd=0;
   A.bEnableReverbSend=false;
  }
  A.FalloffDistance=Uzak-A.AttenuationShapeExtents.X;
  A.DistanceAlgorithm=EAttenuationDistanceModel::Linear;
 }
 if(Ana)
 {
  C->SetupAttachment(Ana);
  C->SetRelativeLocation(P);
 }
 else C->SetWorldLocation(P);
 C->RegisterComponent();
 C->Play(Ofset);
 if(Loop)Dongu.Add(Ad,C);
 if(!Tetik.Contains(Ad) || Ad=="carpma_insan")
  UE_LOG(LogTemp,Display,TEXT("KURYE SES %s loop=%d 3B=%d play=%d kanal=%s"),*Ad.ToString(),Loop,Uzak>0,C->IsPlaying(),*C->GetName());
 Tetik.Add(Ad);
 if(C->IsPlaying())Calan.Add(Ad);
 return C;
}
void AKuryeSes::Kur(bool Kordon)
{
 Sahil=Kordon;
 TArray<FString> Liste;
 GConfig->GetArray(TEXT("Kordon.Radyo"),TEXT("Parca"),Liste,GGameIni);
 for(const FString& Satir:Liste)
 {
  FParca P;
  if(Satir.Split(TEXT("|"),&P.Ad,&P.Baslik) && !P.Ad.IsEmpty() && !P.Baslik.IsEmpty())Parcalar.Add(P);
 }
 Solo=FParse::Param(FCommandLine::Get(),TEXT("RadyoOlc"));
 // The open source checkout has no licensed audio bank.
 bool YerelSes=false;
 GConfig->GetBool(TEXT("Kordon.Audio"),TEXT("bUseLocalBank"),YerelSes,GGameIni);
 if(Solo || !YerelSes)return;
 const TCHAR* Adlar[]={
#include "Sesler.inl"
 };
 for(const TCHAR* Ad:Adlar)
 {
  FString Yol=FString::Printf(TEXT("/Game/Fab/V5/Ses/%s.%s"),Ad,Ad);
  auto* W=LoadObject<USoundWave>(nullptr,*Yol);
  if(ensure(W))Banka.Add(Ad,W);
 }
 Cal("vespa_rolanti",{},.32,0,true);
 Cal("vespa_seyir",{},.001,0,true);
 Cal("kordon_ambiyans",{},.15,6800,true);
 Cal("kalabalik",{},.12,2900,true);
 if(Kordon)
 {
  Cal("deniz_dalga",{},.22,3800,true);
  Cal("kafe_bardak",{},.13,1320,true);
  Cal("araba_rolanti",{},.001,1450,true);
 }
}
void AKuryeSes::Efekt(FName Ad,FVector P,float Gain,float Bekle,float Uzak)
{
 if(Saat<Bekleme.FindRef(Ad) || (Uzak>0 && FVector::DistSquared2D(P,Konum)>Uzak*Uzak))return;
 Bekleme.Add(Ad,Saat+Bekle);
 Cal(Ad,P,Gain,Uzak);
}
bool AKuryeSes::Konus(int Id,int Ses,const FString& Durum,FVector P)
{
 if(Anit::Yakin(P,600) || Anit::Yakin(Konum,600))return false;
 const bool Fon=Durum=="sohbet";
 const bool Temas=Durum=="carpma" || Durum=="piknik";
 if(FVector::DistSquared2D(P,Konum)>FMath::Square(Fon?820.:Temas?1430.:1150.) || (!Temas && (Saat<SonSoz || Saat<Kisi.FindRef(Id))))return false;
 for(int I=Sozler.Num()-1;I>=0;--I)
 {
  const auto& R=Sozler[I];
  if(R.Son<=Saat){Sozler.RemoveAt(I);continue;}
  if(Temas && (R.Id==Id || R.Fon))
  {
   if(auto* C=R.Kanal.Get())C->Stop();
   Sozler.RemoveAt(I);
  }
  else if(R.Id==Id || Fon)return false;
 }
 if(Sozler.Num()>=2)return false;
 static const TCHAR* Sesler[]={TEXT("celil"),TEXT("salih"),TEXT("doga"),TEXT("oguncan"),TEXT("melek"),TEXT("filiz"),TEXT("gozde"),TEXT("ahu")};
 TArray<FName> Adaylar;
 auto Bul=[&](const FString& Hal)
 {
  for(const auto& E:Banka)
  {
   FString N=E.Key.ToString();
   if(N.StartsWith(Hal+(Ses<4?"_erkek_":"_kadin_")) && N.EndsWith(Sesler[Ses]))Adaylar.Add(E.Key);
  }
 };
 Bul(Durum);
 // Keep the speaker and the context. A silent gesture is preferable to
 // an unrelated line or alternating the same two clips on a short loop.
 if(Adaylar.IsEmpty() && Durum=="vurma")Bul("sinir");
 FName Ad;
 float EnEski=Saat-(Fon?78.f:Temas?24.f:47.f);
 for(FName K:Adaylar)
 {
  if(K==SonKayit)continue;
  const float* Son=KlipSaati.Find(K);
  if(!Son || *Son<=EnEski)
  {
   Ad=K;
   if(!Son)break;
   EnEski=*Son;
  }
 }
 if(Ad.IsNone())return false;
 auto* C=Cal(Ad,P+FVector(0,0,118),Fon?.25:.96,Fon?1250:1850);
 if(!C)return false;
 float Son=Saat+Banka[Ad]->Duration;
 Sozler.Add({Id,Son,C,Fon});
 ++WebLines;if(!Fon)++WebReactions;
 Tepe=FMath::Max(Tepe,Sozler.Num());
 Kisi.Add(Id,Son+.27f);SonKlip.Add(Id,Ad);
 SonKayit=Ad;KlipSaati.Add(Ad,Saat);
 SonSoz=Saat+(Fon?1.25f:.32f);
 UE_LOG(LogTemp,Display,TEXT("KURYE REPLIK kisi=%d ses=%d klip=%s eszamanli=%d"),Id,Ses,*Ad.ToString(),Sozler.Num());
 return true;
}
void AKuryeSes::MotorSesi(float Hiz,float Gaz,bool Fren)
{
 float T=FMath::SmoothStep(12.f,730.f,Hiz),H=Hiz/1700;
 auto* R=Dongu.FindRef("vespa_rolanti").Get();
 auto* S=Dongu.FindRef("vespa_seyir").Get();
 if(!R || !S)return;
 R->SetPitchMultiplier(.95+.35*T);
 R->SetVolumeMultiplier(.31*(1-T)+.006);
 S->SetPitchMultiplier(.77+.62*H+.05*Gaz);
 S->SetVolumeMultiplier(.005+T*(.26+.095*H));
 if(Gaz>.55 && !Gazda && Hiz<1050)Efekt("vespa_gaz",{},.22,3.8,0);
 if(Fren && !Frende && Hiz>280)Efekt("vespa_fren",{},.38,1.8,0);
 Gazda=Gaz>.55;Frende=Fren;
}
void AKuryeSes::Araba(FVector P,float Hiz)
{
 if(auto* C=Dongu.FindRef("araba_rolanti").Get())
 {
  C->SetWorldLocation(P);
  C->SetPitchMultiplier(.94+FMath::Abs(Hiz)*.00043);
  C->SetVolumeMultiplier(.18);
 }
}
void AKuryeSes::RadyoDegistir(AKuryeMotor* Motor,bool Sonraki)
{
 if(Sonraki && !CokParca())
 {
  UE_LOG(LogTemp,Display,TEXT("KURYE RADYO Y pasif adet=%d kanal=%s"),Parcalar.Num(),*GetNameSafe(Radyo));
  return;
 }
 if(Parcalar.IsEmpty())return;
 if(!Radyo || Sonraki)
 {
  const int Yeni=Sonraki?(Sira+1)%Parcalar.Num():Sira;
  const auto& Ad=Parcalar[Yeni].Ad;
  const FString Yol=FString::Printf(TEXT("/Game/Radyo/%s.%s"),*Ad,*Ad);
  auto* Parca=LoadObject<USoundWave>(nullptr,*Yol,nullptr,LOAD_NoWarn);
  if(!Parca)
  {
   UE_LOG(LogTemp,Warning,TEXT("Radyo bulunamadı %s"),*Yol);
   return;
  }
  Sira=Yeni;
  if(!Radyo)
  {
   Radyo=NewObject<UAudioComponent>(Motor);
   Radyo->bAutoActivate=false;
   Radyo->bAutoDestroy=false;
   Radyo->bAllowSpatialization=true;
   Radyo->SetupAttachment(Motor->Gidon);
   auto* Zincir=NewObject<USoundEffectSourcePresetChain>(Radyo);
   Preset=NewObject<URadyoEfektPreset>(Zincir);
   Zincir->Chain.AddDefaulted_GetRef().Preset=Preset;
   Radyo->SetSourceEffectChain(Zincir);
   RadyoMesafe(true);
   Radyo->RegisterComponent();
  }
  else Radyo->Stop();
  Preset->Kontrol->SesIslendi.store(false);
  Radyo->SetSound(Parca);
  Radyo->Play(Solo?184.f:0.f);
  YaziSonu=Saat+2.6f;
  EqBildirildi=false;
  UE_LOG(LogTemp,Display,TEXT("KURYE RADYO gain=%.4f replik=0 darbe=0 play=%d"),Kisma,Radyo->IsPlaying());
 }
 else
 {
  const bool Duraklat=Radyo->GetPlayState()==EAudioComponentPlayState::Playing;
  Radyo->SetPaused(Duraklat);
  if(Duraklat)YaziSonu=0;
 }
 UE_LOG(LogTemp,Display,TEXT("KURYE RADYO %s parca=%s play=%d paused=%d loop=%d kanal=%s baslik=%s"),
  Sonraki?TEXT("Y"):TEXT("T"),*Radyo->GetSound()->GetName(),Radyo->GetPlayState()==EAudioComponentPlayState::Playing,
  Radyo->GetPlayState()==EAudioComponentPlayState::Paused,Radyo->GetSound()->IsLooping(),*Radyo->GetName(),*RadyoBaslik());
}

void AKuryeSes::RadyoMesafe(bool Suruste)
{
 // The chase camera sits 633 cm behind the rider, plus up to 95 cm lag.
 // Only the radio compensates for that boom. Keep the 25 m point fixed.
 Takip=Suruste;
 FSoundAttenuationSettings A;
 A.bAttenuate=true;
 A.bSpatialize=true;
 A.bEnableReverbSend=false;
 A.StereoSpread=0;
 A.bApplyNormalizationToStereoSounds=false;
 A.NonSpatializedRadiusEnd=Suruste?820.f:400.f;
 A.NonSpatializedRadiusStart=A.NonSpatializedRadiusEnd+140.f;
 A.AttenuationShapeExtents=FVector(A.NonSpatializedRadiusEnd,0,0);
 A.DistanceAlgorithm=EAttenuationDistanceModel::Linear;
 A.FalloffDistance=(2500.f-A.NonSpatializedRadiusEnd)/.75f;
 Radyo->AdjustAttenuation(A);
}

void AKuryeSes::RadyoGuncelle(float Dt,AKuryeMotor* Motor,bool Kaza)
{
 if(!Radyo)return;
 using namespace RadyoAyar;
 const auto* PC=GetWorld()->GetFirstPlayerController();
 const bool Suruste=!Kaza && PC && PC->GetViewTarget()==Motor;
 if(Takip!=Suruste)RadyoMesafe(Suruste);
 if(!EqBildirildi && Preset->Kontrol->SesIslendi.load())
 {
  EqBildirildi=true;
  UE_LOG(LogTemp,Display,TEXT("KURYE RADYO EQ aktif parca=%s zincir=%d gidon=%d HP=%.0f LP=%.0f trim=%.1f"),
   *Radyo->GetSound()->GetName(),Radyo->SourceEffectChain->Chain.Num(),Radyo->GetAttachParent()==Motor->Gidon,AltHz,UstHz,CikisDb);
 }
 const float V=FMath::Clamp(FMath::Abs(Motor->IleriHiz())/Motor->MaxSpeed,0.f,1.f);
 const float Maske=V*V;
 const float Hz=Kaza?KazaHz:FMath::Lerp(20000.f,RuzgarHz,Maske);
 const bool Filtre=Kaza || Maske>.001f;
 if(Filtre && (Boguk!=Kaza || FMath::Abs(Radyo->LowPassFilterFrequency-Hz)>10))
 {
  // UE 5.9 setters only update the active sound. Keep the component in sync on track changes.
  Radyo->LowPassFilterFrequency=Hz;
  Radyo->SetLowPassFilterFrequency(Hz);
 }
 if(bool(Radyo->bEnableLowPassFilter)!=Filtre)
 {
  Radyo->bEnableLowPassFilter=Filtre;
  Radyo->SetLowPassFilterEnabled(Filtre);
 }
 if(Boguk!=Kaza)
 {
  Boguk=Kaza;
  const auto& A=Radyo->AttenuationOverrides;
  const auto T=Radyo->GetComponentTransform();
  UE_LOG(LogTemp,Display,TEXT("KURYE RADYO boguk=%d lpf=%.0f gidon=%d 3B=%d yayilim=%.0f yakin=%.2f m25=%.2f"),
   Boguk,Filtre?Hz:20000.f,Radyo->GetAttachParent()==Motor->Gidon,A.bSpatialize,A.StereoSpread,
   A.Evaluate(T,T.GetLocation()+FVector(700,0,0)),A.Evaluate(T,T.GetLocation()+FVector(2500,0,0)));
 }
 const bool Replik=Konusuluyor();
 const bool Darbe=Saat<DarbeSonu;
 const float Kisik=Genlik(KisikDb);
 const float Hedef=Replik || Darbe ? Kisik : 1.f;
 const float Sure=Hedef==Kisik ? KisSure : AcSure;
 const float Onceki=Kisma;
 Kisma=FMath::FInterpConstantTo(Kisma,Hedef,Dt,(1-Kisik)/Sure);
 const float Ruzgar=Genlik(RuzgarDb*Maske);
 Preset->Kontrol->Kazanc.store(WebVolume*Kisma*Ruzgar);
 WebRadio=Radyo->GetPlayState()==EAudioComponentPlayState::Playing;
 if(Onceki!=Hedef && Kisma==Hedef)
  UE_LOG(LogTemp,Display,TEXT("KURYE RADYO gain=%.4f replik=%d darbe=%d play=%d"),Kisma,Replik,Darbe,
   Radyo->GetPlayState()==EAudioComponentPlayState::Playing);
 if(!HizBildirildi && V>=1.f)
 {
  HizBildirildi=true;
  UE_LOG(LogTemp,Display,TEXT("KURYE RADYO hiz=%.3f ruzgar=%.4f lpf=%.0f"),V,Ruzgar,Radyo->LowPassFilterFrequency);
 }
}

bool AKuryeSes::Konusuluyor() const
{
 return Sozler.ContainsByPredicate([](const FSoz& R){
  return R.Kanal.IsValid() && R.Kanal->IsPlaying();
 });
}

void AKuryeSes::Ilerle(float Dt,AKuryeMotor* Motor,bool Kaza)
{
 Saat+=Dt;
 RadyoGuncelle(Dt,Motor,Kaza);
 Konum=Motor->GetActorLocation();
 if(Anit::Yakin(Konum,600) && Sozler.Num())
 {
  for(auto& R:Sozler)if(auto* C=R.Kanal.Get())C->Stop();
  Sozler.Reset();
 }
 auto Bolge=[&](FName N,double X,double Y)
 {
  if(auto* C=Dongu.FindRef(N).Get())C->SetWorldLocation({X,Y,110});
 };
 const double Y=Konum.Y;
 const double K=AKuryeSokak::Kiyi(Y);
 Bolge("kordon_ambiyans",Sahil?FMath::Clamp(Konum.X,0.,K-1100):0,Y+380);
 Bolge("kalabalik",Sahil?AKuryeSokak::Yol(Y)+1160:180,Y-270);
 if(!Sahil)return;
 SehirGuncelle(Dt,FMath::Clamp(FMath::Abs(Motor->IleriHiz())/Motor->MaxSpeed,0.f,1.f));
 Bolge("deniz_dalga",K+185,Y);
 Bolge("kafe_bardak",AKuryeSokak::Yol(Y)-615,Y-95);
 if(Y<-57000 && !Konak)
 {
  Konak=true;Marti=Saat+14;Vapur=Saat+31;
  Cal("marti",{K-2500,Y-450,750},.39,11300,false);
  VapurDuduk(true);
  UE_LOG(LogTemp,Display,TEXT("KURYE Konak marti vapur"));
 }
 if(Y>-53500)Konak=false;
 if(Saat>Marti){Marti=Saat+13+FMath::Fmod(Saat,7.f);Efekt("marti",{K-1350,Y-900,640},.24,8,9300);}
 if(Saat>Vapur){Vapur=Saat+37;VapurDuduk(false);}
}
bool AKuryeSes::Dogrula() const
{
 const bool Sessiz=FParse::Param(FCommandLine::Get(),TEXT("NoSound"));
 const auto& Kanit=Sessiz?Tetik:Calan;
 bool Replik=false;
 for(FName N:Kanit)if(N.ToString().Contains("_erkek_") || N.ToString().Contains("_kadin_"))Replik=true;
 UE_LOG(LogTemp,Display,TEXT("KURYE ses banka=%d loop=%d tetik=%d oynayan=%d tepe=%d"),Banka.Num(),Dongu.Num(),Tetik.Num(),Calan.Num(),Tepe);
 return Banka.Num()==131 && Dongu.Num()==(SehirAcik?12:7) && Tepe<=2 && Replik && Kanit.Contains("paket_al") && Kanit.Contains("teslim") && Kanit.Contains("carpma_insan") && Kanit.Contains("can_azalma") && Banka.Contains("vurma") && Kanit.Contains("vespa_fren") && Kanit.Contains("vespa_korna");
}
