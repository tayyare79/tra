#include "KuryeGameMode.h"
#include "Genis.h"
#include "KuryeHUD.h"
#include "AudioMixerBlueprintLibrary.h"
#include "InputKeyEventArgs.h"
#include "KuryeSes.h"
#include "Kismet/GameplayStatics.h"
#include "KuryeHedef.h"
#include "KuryeMotor.h"
#include "KuryeSokak.h"
#include "Camera/CameraComponent.h"
#include "ShaderPipelineCache.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "Engine/DirectionalLight.h"
#include "Components/DirectionalLightComponent.h"
#endif
#include "UnrealClient.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Camera/CameraActor.h"
#include "EngineUtils.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Controller.h"
#include "GameFramework/Pawn.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "WebMenu.inl"

namespace
{
	const FLinearColor Sari(1.f, 0.78f, 0.05f);
	const FLinearColor Yesil(0.1f, 0.9f, 0.35f);
	const FLinearColor Kirmizi(1.f, 0.25f, 0.2f);
	constexpr float VarisYaricapi = 450.f;  // cm
	constexpr float OrtalamaHiz = 800.f;     // sure hesabi icin cm/s
}

AKuryeGameMode::AKuryeGameMode()
{
	PrimaryActorTick.bCanEverTick = true;
	DefaultPawnClass = AKuryeMotor::StaticClass();
	HUDClass = AKuryeHUD::StaticClass();

	// Generic delivery point IDs. Keep curb positions and route order unchanged.
 Restoranlar={
  {TEXT("Kıyı 01"),{-150,-1600}},
  {TEXT("Kıyı 02"),{-345,-22600}},
  {TEXT("Meydan 03"),{-311,-33200}},
  {TEXT("Rıhtım 04"),{39,-44800}},
  {TEXT("Bulvar 05"),{-255,-53400}},
  {TEXT("Konak 06"),{-1870,-64000}},
  {TEXT("Konak 07"),{-1870,-65700}},
  {TEXT("Kıyı 08"),{-134,3400}},
  {TEXT("Kıyı 09"),{-148,-12000}},
  {TEXT("Meydan 10"),{-295,-37700}}
 };
 Adresler={
  {TEXT("Apartman 7"),{-100,-19000}},
  {TEXT("Gündoğdu Meydanı"),{30,-29200}},
  {TEXT("Cumhuriyet Meydanı"),{0,-40900}},
  {TEXT("Cumhuriyet Bulvarı"),{118,-51000}},
  {TEXT("Saat Kulesi"),{40,-60200}},
  {TEXT("Yalı Camii"),{-836,-59600}},
  {TEXT("Kemeraltı"),{-2020,-61000}},
  {TEXT("Vapur İskelesi"),{1300,-13400}},
  {TEXT("Çimenlik"),{1500,-4000}},
  {TEXT("Sahil Bankı"),{1200,2500}},
  {TEXT("Sahil Yürüyüşü"),{1200,-21000}},
  {TEXT("Konak İskelesi"),{5510,-62300}}
 };
 const TCHAR* Yeni[]={TEXT("Kumru Durağı"),TEXT("Fincan Arası"),TEXT("Çınar Sofrası"),
  TEXT("Sokak Fırını"),TEXT("Saat Büfesi"),TEXT("Gölge Kafe"),TEXT("1476 Otopark Girişi"),
  TEXT("1472 İş Hanı"),TEXT("1469 Kitapçısı"),TEXT("Alsancak Garı"),TEXT("Liman Önü"),
  TEXT("Lozan Kapısı"),TEXT("Montrö Kapısı"),TEXT("9 Eylül Kapısı")};
 for(int I=0;I<14;I++)
  (I<6?Restoranlar:Adresler).Add({Yeni[I],FVector2D(Izmir::Durak(I))});
}

FTransform AKuryeGameMode::BaslangicBul() const
{
	// Sahnedeki kayitli kamera (IZ_Kamera) motorun cikis noktasi
	TActorIterator<ACameraActor> It(GetWorld());
	if (It)
	{
		// Kordon: kamera cadde ortasinda; serit taramasina gore x=-100 seridi bastan sona bos
		const FVector L = It->GetActorLocation();
		if (bSiparisModu || GetWorld()->GetMapName().Contains(TEXT("Kordon")))
		{
			return FTransform(FRotator(0.f, -90.f, 0.f), FVector(-100.f, L.Y, L.Z));
		}
		return FTransform(FRotator(0,-116.565,0), FVector(1170,2340,0));
	}
	return FTransform(FRotator(0.f, -90.f, 0.f), FVector(150.f, 0.f, 200.f));
}

void AKuryeGameMode::RestartPlayer(AController* NewPlayer)
{
	if (!NewPlayer)
	{
		return;
	}
	RestartPlayerAtTransform(NewPlayer, BaslangicBul());
}

void AKuryeGameMode::StartPlay()
{
	Super::StartPlay();
#if WITH_EDITOR
	if(FParse::Param(FCommandLine::Get(),TEXT("KirilmaHazirla"))){extern void KirilmaHazirla();KirilmaHazirla();FPlatformMisc::RequestExit(false);return;}
#endif
	bSiparisModu = GetWorld()->GetMapName().Contains(TEXT("Kordon"));
	bDogrula=FParse::Param(FCommandLine::Get(),TEXT("KuryeTest")) && !FParse::Param(FCommandLine::Get(),TEXT("KuryePerf"));
	bCekim=FParse::Param(FCommandLine::Get(),TEXT("KuryeCekim"));
	bIsiniyor=!IsRunningDedicatedServer() && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
	Acilis=FPlatformTime::Seconds();
	Kalite(FParse::Param(FCommandLine::Get(),TEXT("Sinematik")));
	Sokak=GetWorld()->SpawnActor<AKuryeSokak>();
	Ses=GetWorld()->SpawnActor<AKuryeSes>();
 Ses->Kur(bSiparisModu);
#if PLATFORM_WASM
 TraWeb::Connect(this);
#endif
 Sokak->Ses=Ses;
 Sokak->Kur(bSiparisModu);
 bOlcum=FParse::Param(FCommandLine::Get(),TEXT("KuryePerf")) && bSiparisModu;
 bSehirVideo=FParse::Param(FCommandLine::Get(),TEXT("V9Video"));
 bRotaVideo=bSehirVideo || FParse::Param(FCommandLine::Get(),TEXT("V6Video"));
 bRota=FParse::Param(FCommandLine::Get(),TEXT("T38Test")) || bOlcum || bRotaVideo || FParse::Param(FCommandLine::Get(),TEXT("RotaTest"));
 bVideo=FParse::Param(FCommandLine::Get(),TEXT("V5Video")) || FParse::Param(FCommandLine::Get(),TEXT("V8Video"));
 bRadyoPilot=bSiparisModu && (bVideo || bDogrula || bOlcum) && FParse::Param(FCommandLine::Get(),TEXT("RadyoPilot"));
 SonTeslim=BaslangicBul().GetLocation();
	if (bSiparisModu)
	{
		Isaret=GetWorld()->SpawnActor<AKuryeHedef>();
		YeniSiparis();
	}
	if(auto* PC=GetWorld()->GetFirstPlayerController())
	{
		if(PC->GetPawn())PC->SetViewTarget(PC->GetPawn());
	}
}

FVector AKuryeGameMode::ZemineOtur(const FVector2D& XY) const
{
	return FVector(XY,AKuryeSokak::Zemin(FVector(XY,0)));
}

void AKuryeGameMode::Kalite(bool Sinematik)
{
	bSinema=Sinematik;
#if !PLATFORM_WASM
	auto Sec=[Sinematik](const TCHAR* Ad,int Yuksek,int Sinema)
	{
		if(auto* C=IConsoleManager::Get().FindConsoleVariable(Ad))C->Set(Sinematik?Sinema:Yuksek,ECVF_SetByCode);
	};
	Sec(TEXT("r.DynamicRes.OperationMode"),2,0);
	Sec(TEXT("r.ScreenPercentage"),67,100);
	Sec(TEXT("r.VolumetricCloud"),0,1);
	Sec(TEXT("r.VolumetricFog"),0,1);
	Sec(TEXT("r.TSR.History.ScreenPercentage"),100,200);
	Sec(TEXT("r.TSR.History.UpdateQuality"),2,3);
	Sec(TEXT("r.LumenScene.SurfaceCache.CardCapturesPerFrame"),48,300);
	Sec(TEXT("r.LumenScene.SurfaceCache.CardCaptureFactor"),128,64);
#if PLATFORM_MAC
	Sec(TEXT("r.Lumen.Reflections.Allow"),bSiparisModu?1:0,1);
#else
	Sec(TEXT("r.Lumen.Reflections.Allow"),0,1);
#endif
	Sec(TEXT("r.Lumen.ScreenProbeGather.DownsampleFactor"),32,16);
	Sec(TEXT("r.Lumen.ScreenProbeGather.TracingOctahedronResolution"),4,8);
	Sec(TEXT("r.Lumen.ScreenProbeGather.RadianceCache.NumProbesToTraceBudget"),48,300);
	Sec(TEXT("r.Lumen.TraceMeshSDFs.Allow"),0,1);
	Sec(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional"),1,-2);
	Sec(TEXT("t.MaxFPS"),75,0);
	UE_LOG(LogTemp,Display,TEXT("KURYE kalite=%s"),Sinematik?TEXT("Sinematik"):TEXT("Yuksek"));
#endif
}

float AKuryeGameMode::HedefeMesafeMetre() const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const APawn* Oyuncu = PC ? PC->GetPawn() : nullptr;
	if (!Oyuncu || !bSiparisVar)
	{
		return 0.f;
	}
	return FVector::Dist2D(Oyuncu->GetActorLocation(), HedefKonum) / 100.f;
}

void AKuryeGameMode::YeniSiparis()
{
	if (Restoranlar.Num() == 0 || Adresler.Num() == 0)
	{
		return;
	}
	const bool Ilk=Teslimat<5;
	int32 R = Ilk?Teslimat:FMath::RandRange(0, Restoranlar.Num() - 1);
	if (!Ilk && R == SonRestoran && Restoranlar.Num() > 1)
	{
		R = (R + 1) % Restoranlar.Num();
	}
	SonRestoran = R;

	// Restorandan en az 60 m uzak bir adres sec
	TArray<int32> Uygun;
	for (int32 i = 0; i < Adresler.Num(); ++i)
	{
		if (FVector2D::Distance(Adresler[i].XY, Restoranlar[R].XY) > 6000.f)
		{
			Uygun.Add(i);
		}
	}
	const int32 A = Ilk?Teslimat:Uygun.Num() ? Uygun[FMath::RandRange(0, Uygun.Num() - 1)] : 0;

 SiparisiKur(R,A,Ilk);
}

void AKuryeGameMode::SiparisiKur(int R,int A,bool Ilk)
{
 Restoran = Restoranlar[R].Ad;
	Adres = Adresler[A].Ad;
	RestoranKonum = ZemineOtur(Restoranlar[R].XY);
	AdresKonum = ZemineOtur(Adresler[A].XY);

	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FVector Oyuncu = PC && PC->GetPawn() ? PC->GetPawn()->GetActorLocation() : RestoranKonum;
	const float Yol = FVector::Dist2D(Oyuncu, RestoranKonum) + FVector::Dist2D(RestoranKonum, AdresKonum);
	KalanSure = Yol / OrtalamaHiz + 20.f;
 if(!Ilk)
 {
  auto Al=Izmir::Tarif(Oyuncu,RestoranKonum),Ver=Izmir::Tarif(RestoranKonum,AdresKonum);
  KalanSure=Al.Sn+Ver.Sn+20.;
  UE_LOG(LogTemp,Display,TEXT("T38 siparis %s -> %s m=%.1f sn=%.2f"),*Restoran,*Adres,(Al.Uzunluk()+Ver.Uzunluk())*.01,KalanSure);
 }
	Odul = 40.f + FVector::Dist2D(RestoranKonum, AdresKonum) / 100.f * 0.4f;

	Ihlal=false;
 bSiparisVar = true;
	bPaketAlindi = false;
	PaketSagligi = 100.f;
	HedefKonum = RestoranKonum;
	if (Isaret)
	{
		Isaret->SetActorLocation(RestoranKonum);
		Isaret->SetRenk(Sari);
		Isaret->SetActorHiddenInGame(bSehirVideo);
	}
}

void AKuryeGameMode::SiparisBitti(float Bekleme)
{
	bSiparisVar = false;
	bPaketAlindi = false;
	YeniSiparisBekleme = Bekleme;
	if (Isaret)
	{
		Isaret->SetActorHiddenInGame(true);
	}
}

void AKuryeGameMode::Goster(const FString& Metin, const FLinearColor& Renk, float Sure)
{
	UE_LOG(LogTemp, Display, TEXT("KURYE mesaj: %s"), *Metin);
	Mesaj = Metin;
	MesajRengi = Renk;
	MesajSuresi = Sure;
}

void AKuryeGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	auto* PC=GetWorld()->GetFirstPlayerController();
	auto* Motor=PC?Cast<AKuryeMotor>(PC->GetPawn()):nullptr;
	if(!Motor || !Sokak)return;
	const float Gercek=DeltaSeconds/FMath::Max(.1f,UGameplayStatics::GetGlobalTimeDilation(this));
#if WITH_EDITOR
#include "T47.inl"
#include "T49Surus.inl"
#endif
 Ses->Ilerle(Gercek,Motor,Kaza>=0);
 Sokak->Ilerle(FMath::Min(DeltaSeconds,.05f),Motor);
 CanGuncelle(Gercek,Motor);
 static const bool SehirOlc=FParse::Param(FCommandLine::Get(),TEXT("SehirOlc"));
 if(SehirOlc)
 {
  // Same game and mixer frames in both takes, independent of shader warmup.
  ++Cekim;
  bIsiniyor=false;
  if(Cekim==150)
  {
   UE_LOG(LogTemp,Display,TEXT("KURYE SEHIR kayit %s"),*Motor->GetActorLocation().ToString());
   UAudioMixerBlueprintLibrary::StartRecordingOutput(this,32);
  }
  if(Cekim==1053)UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,
   FParse::Param(FCommandLine::Get(),TEXT("SehirKapali"))?"v9kapali":"v9acik","");
  if(Cekim>1120)FPlatformMisc::RequestExit(false);
 }
	if(bIsiniyor)
	{
		uint32 Is=FShaderPipelineCache::NumPrecompilesRemaining();
		#if WITH_EDITOR
		Is+=FAssetCompilingManager::Get().GetNumRemainingAssets();
#endif
		double Sure=FPlatformTime::Seconds()-Acilis;
		IsinmaKare=Is?0:IsinmaKare+1;
		if((IsinmaKare<45 || Sure<1.2) && Sure<30)return;
		bIsiniyor=false;
		UE_LOG(LogTemp,Display,TEXT("KURYE hazir sn=%.2f kalanPSO=%u"),Sure,Is);
	}
	#if PLATFORM_WASM
 if(!TraWeb::Words[0].load())return;
 TraWeb::Sample(this,Motor,Sokak);
#include "T49View.inl"
#endif
 static const bool bRadyoOlc=FParse::Param(FCommandLine::Get(),TEXT("RadyoOlc"));
 if(bRadyoOlc)
 {
  // Fixed 30 Hz, deterministic audio. Leave a lead-in for decoder and compressor.
  ++RadyoKare;
  if(RadyoKare==30)
  {
   UAudioMixerBlueprintLibrary::StartRecordingOutput(this,36);
   Ses->RadyoDegistir(Motor);
  }
  static const bool Uzak=FParse::Param(FCommandLine::Get(),TEXT("RadyoUzak"));
  if(Uzak)
  {
   // Same decoder start and gain as the near take. Sample the actual mixer at 25 m,
   // then move the listener off axis on each side of the fallen scooter.
   if(RadyoKare==60 || RadyoKare==300 || RadyoKare==345)
   {
    const float Aci=RadyoKare==60?0.f:RadyoKare==300?32.f:-32.f;
    const float DinlemeMesafesi=RadyoKare==60?2500.f:1000.f;
    PC->SetAudioListenerOverride(nullptr,Motor->GetActorLocation()+FVector(0,DinlemeMesafesi-32,110),FRotator(0,-90+Aci,0));
   }
   if(RadyoKare==300)Hasar(100);
   if(RadyoKare==390)PC->ClearAudioListenerOverride();
  }
  if(RadyoKare==1050)UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,Uzak?"v8uzak":"v8solo","");
  if(RadyoKare>1140)FPlatformMisc::RequestExit(false);
  return;
 }
 if(bRadyoPilot)
 {
  // Exercise the actual T binding, including pause and resume in the test run.
  ++RadyoKare;
  if(bDogrula && RadyoKare==88)
  {
   PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Y,IE_Pressed,1.f));
   PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Y,IE_Released,0.f));
  }
  if(RadyoKare==36 || (bDogrula && (RadyoKare==132 || RadyoKare==192)))
  {
   PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::T,IE_Pressed,1.f));
   PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::T,IE_Released,0.f));
  }
 }
 if(bSiparisModu && FParse::Param(FCommandLine::Get(),TEXT("AnitTest"))){AnitTest(Motor);return;}
 if(bSiparisModu && FParse::Param(FCommandLine::Get(),TEXT("Anit"))){AnitKare(Motor,Gercek);return;}
 if(bRota && bCekim && FParse::Param(FCommandLine::Get(),TEXT("MarkaCekim"))){MarkaKare(Motor,Gercek);return;}
 if(bRota && FParse::Param(FCommandLine::Get(),TEXT("T38Test")))GenisPilot(Motor,Gercek);else if(bRota)RotaPilot(Motor,Gercek);
 if(bVideo)Video(Motor,Gercek);
 if(bCekim && FParse::Param(FCommandLine::Get(),TEXT("V6"))){AltiKare(Motor,Gercek);return;}
 if(bCekim && FParse::Param(FCommandLine::Get(),TEXT("V5"))){BesKare(Motor,Gercek);return;}
 if(bCekim){if(bSiparisModu && FParse::Param(FCommandLine::Get(),TEXT("V2")))YeniKare(Motor,DeltaSeconds);else Kare(Motor,DeltaSeconds);return;}
	if(bDogrula)Dogrula(Motor,Gercek);
	static const bool bPerf = FParse::Param(FCommandLine::Get(), TEXT("KuryePerf"));
	if (bPerf)
	{
		static const double OlcumSuresi=FParse::Param(FCommandLine::Get(),TEXT("Kisa")) ? 15. :
   FParse::Param(FCommandLine::Get(),TEXT("Dakika")) ? 60. :
   FParse::Param(FCommandLine::Get(),TEXT("UcDakika")) ? 180. : 90.;
  static double Start = FPlatformTime::Seconds();
		static bool Done = false;
		static bool Recording = false;
		double Now = FPlatformTime::Seconds();
		if (!Recording && Now - Start >= 5.)
		{
			FVector2D Size;
			GEngine->GameViewport->GetViewportSize(Size);
			UE_LOG(LogTemp,Display,TEXT("KURYE PERF START viewport=%s"), *Size.ToString());
			GEngine->Exec(GetWorld(), TEXT("csvprofile start"));
			Start = Now;
			Recording = true; Basladi=true;
		}
		else if (Recording && !Done && Now - Start >= OlcumSuresi)
		{
			UE_LOG(LogTemp,Display,TEXT("KURYE PERF STOP elapsed=%.4f"), Now - Start);
			GEngine->Exec(GetWorld(), TEXT("csvprofile stop"));
			Done = true;
		}
	}
	if(Kaza>=0)return;
 KuralSuresi=FMath::Max(0.f,KuralSuresi-DeltaSeconds);
 MesajSuresi = FMath::Max(0.f, MesajSuresi - DeltaSeconds);
	if (!bSiparisModu)
	{
		return;
	}

	if (!bSiparisVar)
	{
		YeniSiparisBekleme -= DeltaSeconds;
		if (YeniSiparisBekleme <= 0.f)
		{
			YeniSiparis();
			Goster(FString::Printf(TEXT("Yeni sipariş: %s -> %s"), *Restoran, *Adres), Sari, 3.f);
		}
		return;
	}

	// Red-light waits do not reduce the order or the time component of its pay.
 if(!Sokak->IsiktaBekliyor())KalanSure -= DeltaSeconds;
	if (KalanSure <= 0.f)
	{
		KalanSure = 0.f;
		Goster(TEXT("Süre doldu, sipariş iptal!"), Kirmizi, 3.f);
		SiparisBitti(3.f);
		return;
	}

	if (HedefeMesafeMetre() * 100.f > VarisYaricapi)
	{
		return;
	}

	if (!bPaketAlindi)
	{
		bPaketAlindi = true;
  Ses->Efekt("paket_al",{},.52,.5,0);
		AlisHizi=Motor->GetSpeedKmh();
		HedefKonum = AdresKonum;
		KalanSure += 5.f;
		if (Isaret)
		{
			Isaret->SetActorLocation(AdresKonum);
			Isaret->SetRenk(Yesil);
		}
		Goster(FString::Printf(TEXT("Paket alındı! Teslimat: %s"), *Adres), Yesil, 3.f);
	}
	else
	{
		const int32 Kazanc = FMath::RoundToInt((Odul + KalanSure) * PaketSagligi / 100.f);
		Para += Kazanc;
  if(!Ihlal)Kural(TeslimBonusu);
		++Teslimat;
  SonTeslim=AdresKonum;Ses->Efekt("teslim",{},.56,.5,0);
		TeslimHizi=Motor->GetSpeedKmh();
		Goster(FString::Printf(TEXT("Teslim edildi! +%d TL"), Kazanc), Yesil, 3.f);
		SiparisBitti(.65f);
	}
}

void AKuryeGameMode::SurusAdimi(FVector A,FVector B)
{
 if(bSiparisModu && Sokak)Sokak->CizgiKontrol(A,B,this);
}

void AKuryeGameMode::Kural(int Tutar)
{
 if(Tutar<0)Ihlal=true;
 Para+=Tutar;
 SonTutar=Tutar;
 KuralSuresi=3.2f;
 const FString TL=FString::Printf(TEXT("%d TL"),FMath::Abs(Tutar));
 if(Tutar==-YayaCezasi)KuralMesaji=TEXT("Yayaya çarptın - ")+TL+TEXT(" ceza");
 else if(Tutar==-KirmiziCezasi)KuralMesaji=TEXT("Kırmızı ışık ihlali - ")+TL+TEXT(" ceza");
 else if(Tutar==YolBonusu)KuralMesaji=TEXT("Yayaya yol verdin - ")+TL+TEXT(" bonus");
 else KuralMesaji=TEXT("İhlalsiz teslimat - ")+TL+TEXT(" bonus");
 UE_LOG(LogTemp,Display,TEXT("KURYE KURAL %s bakiye=%d"),*KuralMesaji,Para);
}

void AKuryeGameMode::Carpma(float Hiz)
{
 if(Hiz>1150)Ses->SertCarpma();
	if (bSiparisVar && bPaketAlindi)
	{
		const float Hasar = FMath::Clamp((Hiz - 450.f) / 40.f, 4.f, 35.f);
		PaketSagligi = FMath::Max(0.f, PaketSagligi - Hasar);
		if (PaketSagligi <= 0.f)
		{
			Goster(TEXT("Paket parçalandı, sipariş iptal!"), Kirmizi, 3.f);
			SiparisBitti(3.f);
			return;
		}
		Goster(FString::Printf(TEXT("Dikkat! Paket %%%d"), FMath::RoundToInt(PaketSagligi)), Kirmizi, 1.5f);
	}
	else
	{
		Goster(TEXT("Dikkat!"), Kirmizi, 1.f);
	}
}

void AKuryeGameMode::Dogrula(AKuryeMotor* M,float Dt)
{
	auto Kontrol=[&](const TCHAR* Ad,bool Basari)
	{
		if(!Basari)++Hata;
		UE_LOG(LogTemp,Display,TEXT("KURYE CHECK %s %s pos=%s hiz=%.2f sag=%.3f temas=%s"),Ad,
			Basari?TEXT("PASS"):TEXT("FAIL"),*M->GetActorLocation().ToString(),M->GetSpeedKmh(),M->SagYatis(),*M->SonTemas.ToString());
	};
	Sayac+=Dt;
	const FVector P=M->GetActorLocation();
	switch(Adim)
	{
	case 0:
		TestGaz=1;
		if(!bSiparisModu){M->Yerlestir({0,1200,0},-90,1500);Adim=9;}
		break;
	case 1:
		if(!Teslimat && Sayac<17)return;
		Kontrol(TEXT("cim-grup"),Sokak->PiknikKontrol());
  Kontrol(TEXT("vespa-surus"),M->SurusPozu(false));
  Kontrol(TEXT("fab-filo"),Sokak->FiloTam());
		Kontrol(TEXT("fab-frey"),Sokak->FreyVar());
		Kontrol(TEXT("yaya-dagilim"),Sokak->Cesitlilik());
		Kontrol(TEXT("yaya-cift-yon"),Sokak->Karsilikli());
		Kontrol(TEXT("arac-lod"),Sokak->DetayGecis>12 && Sokak->Fizikli>0 && Sokak->Fizikli<12);
		Kontrol(TEXT("paket"),AlisHizi>10);
		Kontrol(TEXT("teslim"),Teslimat==1 && TeslimHizi>10);
		UE_LOG(LogTemp,Display,TEXT("KURYE gecis alis=%.2f teslim=%.2f"),AlisHizi,TeslimHizi);
		TestYon=1;M->Yerlestir({3300,-5000,0},-90,900);break;
	case 2:
		if(Sayac<.43)return;
		Kontrol(TEXT("sag"),M->SagYatis()>.08 && M->GetActorRotation().Yaw>-90);
		TestYon=-1;M->Yerlestir({3300,-5000,0},-90,900);break;
	case 3:
		if(Sayac<.43)return;
		Kontrol(TEXT("sol"),M->SagYatis()<-.08 && M->GetActorRotation().Yaw<-90);
		Kontrol(TEXT("zincir"),bSiparisVar && !bPaketAlindi && Teslimat==1);
		TestYon=0;M->Yerlestir({-40,-339,0},180,1600);break;
	case 4:
		if(Sayac<.38)return;
		Kontrol(TEXT("baba"),M->SonTemas=="Baba" && P.X>-285);
		M->Yerlestir({570,200,0},-90,1650);break;
	case 5:
		if(Sayac<.52)return;
		Kontrol(TEXT("park"),M->SonTemas=="Park" && P.Y>-320);
		Kontrol(TEXT("surucu-sekme"),M->Sekme>0);
		Kontrol(TEXT("cam-hasar"),Sokak->Cizik>0);
		Kontrol(TEXT("park-itme"),Sokak->ParkOteleme()>2);
		M->Yerlestir({AKuryeSokak::Kiyi(3600)-510,3600,0},0,1600);break;
	case 6:
		if(Sayac<.62)return;
		Kontrol(TEXT("rihtim"),M->SonTemas=="Rihtim" && P.X<AKuryeSokak::Kiyi(P.Y)-95);
		M->Yerlestir(Sokak->IlkYaya()+FVector(0,300,0),-90,1300);break;
	case 7:
		if(Sayac<.65)return;
		Kontrol(TEXT("dusme"),Sokak->Dusen>Sokak->Kalkan);
		TestGaz=0;M->ResetToStart();break;
	case 8:
		if(Sayac<3)return;
		Kontrol(TEXT("ayak-dur"),M->SurusPozu(true));
  Kontrol(TEXT("kalkma"),Sokak->Dusen>0 && Sokak->Dusen==Sokak->Kalkan);
		Kontrol(TEXT("ragdoll"),Sokak->FizikGordu>0 && Sokak->GecisGordu>0);
		M->Yerlestir({-405,-275,11},180,1280);Adim=10;break;
	case 11:
		if(Sayac<1)return;
		Kontrol(TEXT("sandalye"),Sokak->Devrilen>0);
		M->Yerlestir({-335,-520,11},180,1250);break;
	case 12:
		if(Sayac<1)return;
		Kontrol(TEXT("saksi"),Sokak->Kirilan>0);
		Kontrol(TEXT("tente"),Sokak->Dalga>.2f && Sokak->Dalga<25.f);
		UE_LOG(LogTemp,Display,TEXT("KURYE bez=%.3f"),Sokak->Dalga);
		UE_LOG(LogTemp,Display,TEXT("KURYE egilme=%.3f"),Sokak->EnBuyukEgilme);
		M->Yerlestir({-356,-2860,0},180,1270);break;
	case 13:
		if(Sayac<.85)return;
		Kontrol(TEXT("surucu-donus"),M->Sekme==0);
		Kontrol(TEXT("karton"),Sokak->Karton>0);
		Kontrol(TEXT("trafik-hareket"),Sokak->TrafikHizi()>200);
		M->Yerlestir(Sokak->TrafikKonumu()+FVector(0,-691,0),0);
		Sokak->EnBuyukEgilme=0;break;
	case 14:
		if(Sayac<.48)return;
		Kontrol(TEXT("fren"),Sokak->TrafikHizi()<465 && Sokak->EnBuyukEgilme>.08);
		UE_LOG(LogTemp,Display,TEXT("KURYE fren hiz=%.1f egilme=%.3f"),Sokak->TrafikHizi(),Sokak->EnBuyukEgilme);
		M->Yerlestir(Sokak->TrafikKonumu()+FVector(-322,-137,0),0,1580);break;
	case 15:
		if(Sayac<.21)return;
		Kontrol(TEXT("teker-donus"),Sokak->Donen>30);
		Kontrol(TEXT("trafik-carpma"),M->SonTemas=="Trafik" && Sokak->Donme()>1);
		UE_LOG(LogTemp,Display,TEXT("KURYE donme=%.1f"),Sokak->Donme());
		Sokak->ElKaldirdi=false;Sokak->Sicrayan=Sokak->Kosan=0;Sokak->Tepe=Sokak->Yanal=0;
  M->Yerlestir(Sokak->KacisHedef()+FVector(-28,510,0),-90,870);
  break;
 case 16:
  if(Sayac<1.3)return;
  UE_LOG(LogTemp,Display,TEXT("KURYE kacis sicrama=%d kosu=%d tepe=%.1f yana=%.1f"),Sokak->Sicrayan,Sokak->Kosan,Sokak->Tepe,Sokak->Yanal);
  Kontrol(TEXT("yaya-sicra"),Sokak->ElKaldirdi && Sokak->Sicrayan>0 && Sokak->Kosan>0 && Sokak->Tepe<4 && Sokak->Yanal>200);
  Kontrol(TEXT("cim-kapsam"),Sokak->OtKontrol());
  Kontrol(TEXT("temas-derinlik"),Sokak->Temas>0 && Sokak->EnDerin<.6 && Sokak->Aralik<2 && Sokak->Azalma>90);
  M->Yerlestir(Sokak->DostHedef()+FVector(320,420,0),-90,490);
  break;
 case 17:
  if(Sayac<=Dt+.0001f)M->Korna();
  TestGaz=Sayac<.18?-1:0;
  if(Sayac<1.35)return;
  Kontrol(TEXT("kopek-yuru"),Sokak->KopekAdim>4);
  UE_LOG(LogTemp,Display,TEXT("KURYE kopek yuru=%d"),Sokak->KopekAdim);
  M->Yerlestir(Sokak->PiknikHedef()-FVector(304,0,0),0,906);
  Sokak->OturanDustu=Sokak->Toparlandi=Sokak->Yaklasti=Sokak->Vurdu=0;
  break;
 case 18:
  if(Sayac<.84)return;
  Kontrol(TEXT("cocuk-model"),Sokak->CocukKontrol());
  UE_LOG(LogTemp,Display,TEXT("KURYE piknik oturan=%d savrulan=%d"),Sokak->OturanDustu,Sokak->Savrulan);
  Kontrol(TEXT("oturan-temas"),Sokak->OturanDustu>0 && Sokak->Savrulan>=3);
  M->Yerlestir(P,0);
  break;
 case 19:
  if(Sayac<3.25)return;
  Kontrol(TEXT("kalici-kalkis"),Sokak->Toparlandi>0 && Sokak->Kalkan==Sokak->Dusen);
  AlisHizi=Can;
  break;
 case 20:
  if(Sayac<5.2)return;
  Kontrol(TEXT("ilk-temas-sakin"),Sokak->Vurdu==0 && Sokak->Yaklasti==0);
  AlisHizi=Can;
  Hasar(13);
  Kontrol(TEXT("can-azal"),Can<AlisHizi && HasarIz>0);
  Kontrol(TEXT("ses"),Ses->Dogrula());
  TeslimHizi=Para;
  break;
 case 21:
  if(Sayac<.53)return;
  Hasar(100);
  Kontrol(TEXT("can-sifir"),Can==0 && Kaza>=0 && Para==int(TeslimHizi)-FMath::Clamp(int(TeslimHizi),0,15));
  break;
 case 22:
  if(Sayac<3.2)return;
  Kontrol(TEXT("yeniden-dog"),Dogum>0 && Can==100 && FVector::Dist2D(P,SonTeslim)<6);
  break;
 case 23:
  if(Koruma>0)return;
  Hasar(14);
  if(bRadyoPilot)Carpma(1200); // Isolate impact ducking from simultaneous NPC reactions.
  break;
 case 24:
  if(Sayac<8.2)return;
  UE_LOG(LogTemp,Display,TEXT("KURYE yenilenen can=%.2f"),Can);
  Kontrol(TEXT("can-yenile"),Can>87 && Can<91);
  break;
 case 10:
		if(Sayac<.9)return;
		Kontrol(TEXT("kule"),M->SonTemas=="Kule" && P.Y>489);Adim=25;break;
	default:
		UE_LOG(LogTemp,Display,TEXT("KURYE SON hata=%d"),Hata);
		FPlatformMisc::RequestExitWithStatus(false,Hata?1:0);
		return;
	}
	Sayac=0;
	++Adim;
}

void AKuryeGameMode::Kare(AKuryeMotor* M,float Dt)
{
	const TCHAR* Adlar[]={TEXT("oyun-kordon"),TEXT("oyun-sinematik"),TEXT("oyun-kafe"),TEXT("oyun-yaya"),TEXT("saat-oyun")};
	if(!bSiparisModu)Cekim=4;
	if(bFoto)
	{
		if(FScreenshotRequest::IsScreenshotRequested())return;
		if(Cekim==3 || Cekim==4){FPlatformMisc::RequestExit(false);return;}
		++Cekim;Sayac=0;bFoto=false;
	}
	if(Sayac==0)
	{
		if(Cekim==1 || Cekim==4)Kalite(true);
		if(Cekim==4)
		{
			M->Kamera->SetRelativeRotation(FRotator(18,0,0));
			M->Kamera->SetFieldOfView(94);
		}
		if(Cekim>0 && Cekim<4)
		{
			if(Isaret)Isaret->SetActorHiddenInGame(true);
			if(!Fotograf)Fotograf=GetWorld()->SpawnActor<ACameraActor>();
			auto* K=Fotograf->GetCameraComponent();
			K->bConstrainAspectRatio=false;
			K->SetFieldOfView(Cekim==1?76:65);
			K->PostProcessSettings.bOverride_AutoExposureBias=true;
			K->PostProcessSettings.AutoExposureBias=Cekim==2?0.f:.55f;
			K->PostProcessSettings.bOverride_AutoExposureMinBrightness=Cekim==2;
			K->PostProcessSettings.AutoExposureMinBrightness=11.8f;
			FVector A,B;
			if(Cekim==1){A={-332,495,173};B={85,-385,112};}
			if(Cekim==2){A={-720,-3010,162};B={-582,-2780,123};}
			if(Cekim==3)
			{
				auto P=Sokak->IlkYaya();
				A=P+FVector(-335,-515,157);B=P+FVector(10,-230,80);
				M->Yerlestir(P+FVector(0,580,0),-90);
			}
			Fotograf->SetActorLocationAndRotation(A,(B-A).Rotation());
			GetWorld()->GetFirstPlayerController()->SetViewTarget(Fotograf);
		}
	}
	Sayac+=Dt;
	if(Sayac>(Cekim==3?1.9f:3.5f))
	{
		const FString File=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("renders")/(FString(Adlar[Cekim])+TEXT(".png")));
		FScreenshotRequest::RequestScreenshot(File,Cekim==0 || Cekim==4,false);
		bFoto=true;
		UE_LOG(LogTemp,Display,TEXT("KURYE foto %s"),*File);
	}
}

void AKuryeGameMode::Yavaslat(float Sure,float Oran)
{
 Yavas=FMath::Max(Yavas,Sure);
 UGameplayStatics::SetGlobalTimeDilation(this,Oran);
}

void AKuryeGameMode::Hasar(float Miktar)
{
 if(Kaza>=0 || Koruma>0 || Miktar<=0)return;
 Can=FMath::Max(0.f,Can-Miktar);
 Yenile=7;HasarIz=.46;Koruma=.33;
 Ses->Efekt("can_azalma",{},.6,.3,0);
 UE_LOG(LogTemp,Display,TEXT("KURYE can=%.1f hasar=%.1f"),Can,Miktar);
 if(Can<=0)
 {
  Kaza=0;Ceza=FMath::Clamp(Para,0,15);Para-=Ceza;
  MesajSuresi=0;
  Yavaslat(.86,.29);
 }
}

void AKuryeGameMode::CanGuncelle(float Dt,AKuryeMotor* Motor)
{
 if(Yavas>0 && (Yavas-=Dt)<=0)UGameplayStatics::SetGlobalTimeDilation(this,1);
 HasarIz=FMath::Max(0.f,HasarIz-Dt);
 Koruma-=Dt;
 if(Kaza<0)
 {
  if((Yenile-=Dt)<0)Can=FMath::Min(100.f,Can+Dt*2.1f);
  return;
 }
 Kaza+=Dt;
 Motor->KazaPozu(Kaza);
 if(Kaza<3)return;
 Motor->Yerlestir(SonTeslim,-90);
 Can=100;Koruma=3;Kaza=-1;Dogum++;
 Ses->MotorSesi(0,0,false);
 UE_LOG(LogTemp,Display,TEXT("KURYE dogum=%d ceza=%d nokta=%s"),Dogum,Ceza,*SonTeslim.ToString());
}
