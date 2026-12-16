#include "KuryeMotor.h"
#include "Genis.h"


#include "KuryeSes.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Texture2D.h"
#include "Animation/AnimSequence.h"
#include "KuryeGameMode.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

#include "KuryeSokak.h"
#include "Kismet/GameplayStatics.h"

#include "T42.inl"

AKuryeMotor::AKuryeMotor()
{
	PrimaryActorTick.bCanEverTick=true;
	RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Kok"));
	auto* C=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Kurye"));
	C->SetupAttachment(RootComponent);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Model(TEXT("/Game/Fab/V5/Kasa.Kasa"));
	C->SetStaticMesh(Model.Object);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetAffectDynamicIndirectLighting(false);
	C->SetAffectDistanceFieldLighting(false);
	Govde=C;
	auto Lastik=[this](FName Ad,UStaticMesh* Mesh,float X)
 {
  auto* G=CreateDefaultSubobject<UStaticMeshComponent>(Ad);
  G->SetupAttachment(Govde);
  G->SetStaticMesh(Mesh);
  G->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  G->SetAffectDynamicIndirectLighting(false);G->SetAffectDistanceFieldLighting(false);
  G->SetRelativeLocation({X,0,24.1});
  return G;
 };
 static ConstructorHelpers::FObjectFinder<UStaticMesh> A(TEXT("/Game/Fab/V5/Arka.Arka"));
 static ConstructorHelpers::FObjectFinder<UStaticMesh> B(TEXT("/Game/Fab/V5/On.On"));
 On=Lastik("OnLastik",B.Object,68.16);Arka=Lastik("ArkaLastik",A.Object,-68.16);
 static ConstructorHelpers::FObjectFinder<UStaticMesh> G(TEXT("/Game/Fab/V5/Gidon.Gidon"));
 Gidon=Lastik("Gidon",G.Object,32);Gidon->SetRelativeLocation({32,0,110});
 Surucu=CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Surucu"));
	Surucu->SetupAttachment(Govde);
	static ConstructorHelpers::FObjectFinder<USkeletalMesh> Kisi(TEXT("/Game/Fab/V5/KuryeV5.KuryeV5"));
	Surucu->SetSkeletalMeshAsset(Kisi.Object);
	Surucu->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Surucu->SetGenerateOverlapEvents(false);
	Surucu->SetAffectDynamicIndirectLighting(false);
	Surucu->SetAffectDistanceFieldLighting(false);
	Kol = CreateDefaultSubobject<USpringArmComponent>(TEXT("Kol"));
	Kol->SetupAttachment(RootComponent);
	Kol->SetRelativeLocation(FVector(0, 0, 186));
	Kol->SetRelativeRotation(FRotator(-10.f, 0.f, 0.f));
	Kol->TargetArmLength = 633.f;
	Kol->bDoCollisionTest = true;
	Kol->ProbeSize=14;
	Kol->CameraLagMaxDistance=95;
	Kol->bUseCameraLagSubstepping=true;
	Kol->bEnableCameraLag = true;
	Kol->CameraLagSpeed = 7.f;
	Kol->bEnableCameraRotationLag = true;
	Kol->CameraRotationLagSpeed = 6.f;
	Kol->bUsePawnControlRotation = false;
	Kol->bInheritPitch = false;
	Kol->bInheritRoll = false;

	Kamera = CreateDefaultSubobject<UCameraComponent>(TEXT("Kamera"));
	Kamera->SetupAttachment(Kol);
	Kamera->SetFieldOfView(78.f);
 Kamera->PostProcessSettings.bOverride_MotionBlurAmount=true;
 Kamera->PostProcessSettings.bOverride_MotionBlurMax=true;
 Kamera->PostProcessSettings.MotionBlurMax=1.8;
 Kamera->PostProcessSettings.MotionBlurAmount=0;
	Kamera->PostProcessSettings.bOverride_AutoExposureBias=true;
	Kamera->PostProcessSettings.AutoExposureBias=0.25f;
}


void AKuryeMotor::BeginPlay()
{
	Super::BeginPlay();
 auto* Poz=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Fab/V5/KuryeV5_Anim.KuryeV5_Anim"));
 Surucu->PlayAnimation(Poz,false);
 PozSure=Poz->GetPlayLength()/123.f;
 Surucu->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Sokak/Kumas.Kumas")));
 Surucu->SetPlayRate(0);
	bKordon=GetWorld()->GetMapName().Contains(TEXT("Kordon"));
	Baslangic=GetActorTransform();
 ResetToStart();
 if(FParse::Param(FCommandLine::Get(),TEXT("MarkaTest")))
 {
  TInlineComponentArray<UMeshComponent*> Parcalar(this);
  for(auto* Parca:Parcalar)
  {
   for(int32 I=0; I<Parca->GetNumMaterials(); ++I)
   {
    auto* Mat=Parca->GetMaterial(I);
    UE_LOG(LogTemp,Display,TEXT("MARKA SLOT %s %d %s"),*Parca->GetName(),I,*GetPathNameSafe(Mat));
    TArray<UTexture*> Dokular;
    if(Mat)Mat->GetUsedTextures(Dokular);
    for(auto* Doku:Dokular)
    {
     auto* T=Cast<UTexture2D>(Doku);
     UE_LOG(LogTemp,Display,TEXT("MARKA TEX %s %d %s srgb=%d mip=%d"),
      *Parca->GetName(),I,*GetPathNameSafe(Doku),T && T->SRGB,T?T->GetNumMips():0);
    }
   }
  }
 }
 if(!FParse::Param(FCommandLine::Get(),TEXT("KuryeCekim")))Binme=1.24;
}
void AKuryeMotor::ResetToStart()
{
 if(auto* GM=GetWorld()->GetAuthGameMode<AKuryeGameMode>())GM->BaslangicHazirla();
	Yerlestir(Baslangic.GetLocation(),Baslangic.Rotator().Yaw);
}
void AKuryeMotor::Yerlestir(FVector P,float Aci,float Hiz)
{
	Speed=Hiz;Ayak=FMath::SmoothStep(12.f,151.f,FMath::Abs(Speed));
 Surucu->SetPosition(30*Ayak*PozSure,false);Sarsinti=0;Sekme=0;Bordur=0;Binme=0;
 Govde->SetRelativeLocation(FVector::ZeroVector);
 Gidon->SetRelativeRotation(FRotator::ZeroRotator);
	Surucu->SetRelativeTransform(FTransform::Identity);
	Kol->SocketOffset=FVector::ZeroVector;
 KornaDuyulur=0;
	Lean=Direksiyon=Kayma=CarpmaBekleme=0;
	SinirDuzeltme=0;SonTemas=NAME_None;
	P.Z=bKordon?AKuryeSokak::Zemin(P):0;
	SetActorLocationAndRotation(P,FRotator(0,Aci,0));
	Govde->SetRelativeRotation(FRotator::ZeroRotator);
}
float AKuryeMotor::SagYatis() const
{
	return FVector::DotProduct(Govde->GetUpVector(),GetActorRightVector());
}

FVector AKuryeMotor::Supur(FVector P,FRotator Donus,FVector Delta)
{
	// A horizontal capsule follows the wheelbase. Sweep any remaining motion
	// along the contact plane, including a second hit at a corner.
	const FQuat Q=Donus.Quaternion()*FQuat(FVector::RightVector,HALF_PI);
	const FCollisionShape Sekil=FCollisionShape::MakeCapsule(38,101);
	FCollisionQueryParams Sorgu(SCENE_QUERY_STAT(KuryeSupur),false,this);
	if(Scan)for(auto* C:Scan->Passed)Sorgu.AddIgnoredComponent(C);
	for(int I=0;I<3 && Delta.SizeSquared()>.0001;I++)
	{
		FHitResult H;
		const FVector A=P+FVector(0,0,62);
		if(!GetWorld()->SweepSingleByChannel(H,A,A+Delta,Q,ECC_GameTraceChannel1,Sekil,Sorgu))
		{
			P+=Delta;
			break;
		}
		const float Before=Speed;
		ON_SCOPE_EXIT { if(Scan)Scan->Contact(H,Before,Speed,I); };
		FVector N=H.Normal.GetSafeNormal2D();
		if(N.IsNearlyZero()) break;
		if(H.GetComponent() && H.GetComponent()->ComponentTags.Num())
			SonTemas=H.GetComponent()->ComponentTags[0];
		if(SonTemas=="Yaya")
  {
   // Solve against the swept vertical capsule before applying any residual displacement.
   auto* S=Cast<AKuryeSokak>(H.GetComponent()->GetOwner());
   const float Vn=FMath::Max(0.,-FVector::DotProduct(Delta.GetSafeNormal(),N))*FMath::Abs(Speed);
   float Itki=0;
   if(H.bStartPenetrating)P+=N*(H.PenetrationDepth+.35f);
   else P+=Delta*H.Time;
   if(S && S->YayaTemas(H.GetComponent(),P,Donus.Vector(),N,Vn,Itki))
   {
    const float Once=FMath::Abs(Speed);
    const FVector V=Delta.GetSafeNormal()*Once+N*(Itki/255.);
    const float Oran=FMath::Clamp(Vn/FMath::Max(1.f,Once),0.f,1.f);
    Speed=FMath::Sign(Speed)*V.Size()*(1-.77f*Oran);
    S->Azalma=Once-FMath::Abs(Speed);
    UE_LOG(LogTemp,Display,TEXT("KURYE TEPKI once=%.2f sonra=%.2f fark=%.2f"),Once,FMath::Abs(Speed),S->Azalma);
    Kayma=FMath::Clamp(Kayma+float(N|GetActorRightVector())*23.f,-29.f,29.f);
    Sarsinti=FMath::Clamp(Vn/1010.f,.3f,1.f);
    if(auto* GM=GetWorld()->GetAuthGameMode<AKuryeGameMode>())
    {
     GM->Kural(-AKuryeGameMode::YayaCezasi);
     GM->Yavaslat(.078,.24);
     if(Vn>540)GM->Carpma(Vn);
    }
    P+=N*.42;
    break;
   }
   Speed*=.17f;
   break;
  }
  if(H.GetComponent() && (H.GetComponent()->ComponentHasTag("AtliAnit") || H.GetComponent()->ComponentHasTag("Bayrak") || H.GetComponent()->ComponentHasTag("Cami")))
  {
   P+=N*(H.bStartPenetrating?H.PenetrationDepth+.5:.35);
   if(!H.bStartPenetrating)P+=Delta*H.Time;
   Speed=Kayma=Sekme=Sarsinti=0;
   break;
  }
  if(H.bStartPenetrating)
		{
			P+=N*FMath::Min(40.f,H.PenetrationDepth+.5f);
			continue;
		}
		P+=Delta*H.Time+N*.35;
		float Darbe=FMath::Max(0.,-FVector::DotProduct(Delta.GetSafeNormal(),N));
		if(I==0)
		{
			float NormalHiz=FMath::Abs(Speed)*Darbe;
			if(NormalHiz>450 && CarpmaBekleme<=0)
			{
				if(NormalHiz>1150)Sekme=.72f;
				Sarsinti=FMath::Min(1.f,NormalHiz/1550.f);
				if(auto* C=H.GetComponent(); C && C->IsSimulatingPhysics())
				{
					// Momentum transfer from the bike plus rider at the bumper contact.
					const float Reduced=255.f*C->GetMass()/(255.f+C->GetMass());
					if(auto* Sokak=Cast<AKuryeSokak>(C->GetOwner()))Sokak->Darbe(C,NormalHiz);
					C->AddImpulseAtLocation(-N*(1.12f*Reduced*NormalHiz),H.ImpactPoint);
				}
				if(auto* GM=GetWorld()->GetAuthGameMode<AKuryeGameMode>())
    {
     GM->Carpma(NormalHiz);
     const bool Arac=SonTemas=="Park" || SonTemas=="Trafik";
     if(Arac)GM->Ses->Efekt("arac_carpma",P,.78);
     if(SonTemas=="Baba")Bordur=1;
     if(Arac && NormalHiz>740)GM->Hasar(8+NormalHiz*.009f);
     else if(NormalHiz>1150)GM->Hasar(9);
    }
				CarpmaBekleme=.8f;
			}
			if(Darbe>.79f && NormalHiz>280)Speed*=-.12f;
			else Speed*=1-.76f*Darbe*Darbe;
		}
		Delta=FVector::VectorPlaneProject(Delta*(1-H.Time),N);
	}
	if(bKordon)
	{
		if(P.Y<=6500)P.X=FMath::Min(P.X,AKuryeSokak::Kiyi(P.Y)-64.);
  if(!Izmir::Iceride(P))
  {
   ++SinirDuzeltme;
   // Last safe position is a guard for small gaps at the joins. Slide along
   // a free axis if possible, so a corner can always be exited in reverse.
   FVector Once=GetActorLocation();
   FVector A(P.X,Once.Y,0),B(Once.X,P.Y,0);
   P=Izmir::Iceride(A)?A:Izmir::Iceride(B)?B:Once;
  }
		P.Z=AKuryeSokak::Zemin(P);
	}
	else
	{
		P.X=FMath::Clamp(P.X,-5445.,5445.);
		P.Y=FMath::Clamp(P.Y,-2745.,2745.);
	}
	return P;
}

void AKuryeMotor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
 static const bool Test42=FParse::Param(FCommandLine::Get(),TEXT("T42Test"));
 if(Test42){FT42::Tick(*this);return;}
	auto* GM=GetWorld()->GetAuthGameMode<AKuryeGameMode>();
	if(!GM || GM->Kaza>=0 || GM->bIsiniyor || (GM->bCekim && Speed==0))return;
	const float Dt=FMath::Min(DeltaSeconds,.05f);
	CarpmaBekleme-=Dt;
 KornaDuyulur=FMath::Max(0.f,KornaDuyulur-Dt);
	float Gaz = 0.f, Yon = 0.f;
	bool bElFreni = false;
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if(PC->WasInputKeyJustPressed(EKeys::H))Korna();
  if(PC->WasInputKeyJustPressed(EKeys::T))GM->Ses->RadyoDegistir(this);
  if(PC->WasInputKeyJustPressed(EKeys::Y))GM->Ses->RadyoDegistir(this,true);
  if(PC->WasInputKeyJustPressed(EKeys::M)){GM->SonrakiDurak(this);return;}
  for(const FKey& Key:{EKeys::W,EKeys::S,EKeys::A,EKeys::D,EKeys::SpaceBar,EKeys::H,EKeys::T,EKeys::R})
    if(PC->WasInputKeyJustPressed(Key)) UE_LOG(LogTemp,Display,TEXT("TRA KEY %s"),*Key.ToString());
  auto Basili = [PC](const FKey& K) { return PC->IsInputKeyDown(K); };
		if (Basili(EKeys::W) || Basili(EKeys::Up)) Gaz += 1.f;
		if (Basili(EKeys::S) || Basili(EKeys::Down)) Gaz -= 1.f;
		if (Basili(EKeys::D) || Basili(EKeys::Right)) Yon += 1.f;
		if (Basili(EKeys::A) || Basili(EKeys::Left)) Yon -= 1.f;
		Gaz += PC->GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis) - PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftTriggerAxis);
		Yon += PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
		bElFreni = Basili(EKeys::SpaceBar) || Basili(EKeys::Gamepad_FaceButton_Bottom);
		if (PC->WasInputKeyJustPressed(EKeys::R) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Top))
		{
			ResetToStart();
			return;
		}
	}
	// Test pilotu: -KuryeTest ile 6 sn duz, sonra saga (denize dogru) kirar; konum gunluge yazilir
	static const bool bTest = FParse::Param(FCommandLine::Get(), TEXT("KuryeTest"));
	if (bTest && !GM->bDogrula && !GM->bRota)
	{
		TestZaman += Dt;
		Gaz = 1.f;
		Yon = TestZaman > 6.f ? 0.6f : 0.f;
		if (FMath::FloorToInt(TestZaman * 2.f) != FMath::FloorToInt((TestZaman - Dt) * 2.f))
		{
			UE_LOG(LogTemp, Display, TEXT("KURYE test t=%.1f konum=%s hiz=%.0f km/sa yaw=%.0f"), TestZaman, *GetActorLocation().ToString(), GetSpeedKmh(), GetActorRotation().Yaw);
		}
	}
	if(GM->bDogrula || GM->bVideo || GM->bRota){Gaz=GM->TestGaz; Yon=GM->TestYon;}
	#if WITH_EDITOR
 if(FParse::Param(FCommandLine::Get(),TEXT("T49Surus")))
 {
  // Closed-loop throttle on a straight section between two crossings.
  Gaz=Speed<808.f?.34f:0.f;
  Yon=0;
 }
#endif
 Gaz = FMath::Clamp(Gaz, -1.f, 1.f);
 if(Binme>0)
 {
  Binme=FMath::Max(0.f,Binme-Dt*(FMath::Abs(Gaz)>.1?4:1));
  Surucu->SetPosition((31+30*(1-Binme/1.24))*PozSure,false);
  return;
 }
 bool SertFren=bElFreni || Gaz*Speed< -155;
 GM->Ses->MotorSesi(FMath::Abs(Speed),Gaz,SertFren);
	Direksiyon=FMath::FInterpTo(Direksiyon,FMath::Clamp(Yon,-1.f,1.f),Dt,9.f);
	Yon=Direksiyon;

	// Hiz
	if (Gaz > 0.05f)
	{
		Speed += (Speed < 0.f ? BrakeDecel : Accel * (1.f - 0.55f * FMath::Clamp(Speed / MaxSpeed, 0.f, 1.f))) * Gaz * Dt;
	}
	else if (Gaz < -0.05f)
	{
		Speed -= (Speed > 0.f ? BrakeDecel : Accel * 0.5f) * -Gaz * Dt;
	}
	else
	{
		Speed = FMath::FInterpConstantTo(Speed, 0.f, Dt, Drag);
	}
	if (bElFreni)
	{
		Speed = FMath::FInterpConstantTo(Speed, 0.f, Dt, 760.f);
	}
	Speed = FMath::Clamp(Speed, -ReverseMax, MaxSpeed);
 if(bKordon && Izmir::Yaya(GetActorLocation()))
  Speed=FMath::FInterpConstantTo(Speed,FMath::Clamp(Speed,-277.77f,277.77f),Dt,1920.f);

	// Direksiyon: hizla artar; gaz basiliyken dururken de yavasca doner (duvardan kurtulmak icin)
	const float HizOrani = FMath::Clamp(FMath::Abs(Speed) / MaxSpeed, 0.f, 1.f);
	const float Tutus = FMath::Max(FMath::Clamp(FMath::Abs(Speed) / 350.f, 0.f, 1.f), FMath::Abs(Gaz) > 0.05f ? 0.45f : 0.f) * (1.f - 0.4f * HizOrani);
	const float Isaret = FMath::Abs(Speed) < 60.f ? (Gaz >= 0.f ? 1.f : -1.f) : FMath::Sign(Speed);
	FRotator Donus(0.f, GetActorRotation().Yaw, 0.f);
	Donus.Yaw += Yon * TurnRate * Tutus * Dt * Isaret * (bElFreni ? 1.5f : 1.f);

	// Slip opposes the turn, then the rear tyre recovers grip.
	Kayma=FMath::FInterpTo(Kayma,bElFreni?-Yon*27.f*HizOrani:0.f,Dt,bElFreni?6.f:4.f);
	const FVector Delta=FRotator(0,Donus.Yaw+Kayma,0).Vector()*Speed*Dt;
	const FVector Yeni=Supur(GetActorLocation(),Donus,Delta);
	if(FMath::Abs(Yeni.Z-GetActorLocation().Z)>6 && FMath::Abs(Speed)>210)Bordur=1;
 GM->SurusAdimi(GetActorLocation(),Yeni);
 SetActorLocationAndRotation(Yeni,Donus);
 Titresim+=Dt*(44+HizOrani*62);
 Bordur=FMath::Max(0.f,Bordur-Dt*4.2f);
 const float Tas=FMath::Sin(Titresim)*HizOrani*(Yeni.Z<5?.58:.18);
 Govde->SetRelativeLocation({0,0,Tas+8*FMath::Sin(PI*Bordur)});
	Lean=FMath::FInterpTo(Lean,Yon*FMath::Min(1.f,HizOrani*1.55f)*24.f,Dt,7.f);
	Govde->SetRelativeRotation(FRotator(0,0,Lean));
	Teker=FMath::Fmod(Teker-FMath::RadiansToDegrees(Speed*Dt/24.1f),360.f);
 const float GidonAci=16*Yon*(1-.62*HizOrani);
 Gidon->SetRelativeRotation(FRotator(0,GidonAci,0));
 On->SetRelativeRotation(FRotator(Teker,GidonAci,0));
 Arka->SetRelativeRotation(FRotator(Teker,0,0));
 Ayak=FMath::FInterpConstantTo(Ayak,FMath::SmoothStep(12.f,151.f,FMath::Abs(Speed)),Dt,4.8f);
 const float Kare=Ayak<.999f?30*Ayak:FMath::Abs(Yon)>.08?77+15*Yon:93+30*FMath::Frac(Titresim*.0055f);
 Surucu->SetPosition(Kare*PozSure,false);
 if(Sekme<=0)
 {
  const FRotator R(0,0,Lean*.16);
  const FVector Bel(-35,0,86);
  Surucu->SetRelativeLocationAndRotation(Bel-R.RotateVector(Bel),R);
 }
 if(Sekme>0)
	{
		Sekme=FMath::Max(0.f,Sekme-Dt);
		const float T=1-Sekme/.72f;
		const float Yukselis=FMath::Max(0.f,4*T*(1-T));
		const float Salinim=FMath::Sin(PI*T)*Yukselis;
		Surucu->SetRelativeLocationAndRotation({48*Salinim,8*Salinim,63*Yukselis},FRotator(-9*Salinim,0,6*Salinim));
	}
	Sarsinti*=FMath::Exp(-Dt*7);
	Kol->SocketOffset=FVector(-12*Sarsinti,4*Sarsinti*FMath::Sin(36*CarpmaBekleme),10*Sarsinti*FMath::Cos(49*CarpmaBekleme));
	Kol->SocketOffset.Z+=Tas*.71+4*FMath::Sin(PI*Bordur)+(SertFren?1.9*FMath::Sin(Titresim*.55):0);
 Kamera->PostProcessSettings.MotionBlurAmount=.12f*HizOrani*HizOrani;
 const double S=-Yeni.Y;
 const double Yaklas=FMath::Max3(1-FMath::SmoothStep(1200.,4100.,FMath::Abs(S-29200)),1-FMath::SmoothStep(950.,3150.,FMath::Abs(S-40900)),1-FMath::SmoothStep(1250.,4900.,FMath::Abs(S-61000)));
 float Meydan=bKordon?(Yeni.X<-5000?0.:Yaklas*(.38+.54*(1-HizOrani))):1-FMath::SmoothStep(0.f,480.f,FMath::Abs(Speed));
	// Let the recorded ride briefly look across each square. Live steering stays centred.
 const auto Bak=[S](double Merkez){return FMath::SmoothStep(Merkez-4950,Merkez-920,S)*(1-FMath::SmoothStep(Merkez-700,Merkez+1400,S));};
 const double Pan=GM->bRotaVideo?24*Bak(29200)+20*Bak(40900)+17*Bak(61000):0;
 const float YakinKamera=FMath::Clamp((633.f-Kol->TargetArmLength)/244.f,0.f,1.f);
 const float Pitch=GM->bRotaVideo?float(13*Bak(29200)+8*Bak(40900)+18*Bak(61000)):18.f*Meydan-11.f*YakinKamera;
 Kamera->SetRelativeRotation(FRotator(FMath::FInterpTo(float(Kamera->GetRelativeRotation().Pitch),Pitch,Dt,3.f),Pan,0));
	Kamera->SetFieldOfView(FMath::FInterpTo(Kamera->FieldOfView,78.f+10.f*HizOrani+16.f*Meydan,Dt,3.f));
}

bool AKuryeMotor::SurusPozu(bool Duruyor) const
{
 const auto* Kasa=Cast<UStaticMeshComponent>(Govde);
 if(!Kasa || !Kasa->GetStaticMesh() || Kasa->GetStaticMesh()->GetFName()!="Kasa" || !Gidon->GetStaticMesh() ||
  !On->GetStaticMesh() || !Arka->GetStaticMesh() || !Surucu->GetSkeletalMeshAsset() ||
  Surucu->GetSkeletalMeshAsset()->GetFName()!="KuryeV5")return false;
 auto Yukseklik=[this](FName Ad){return Surucu->GetSocketTransform(Ad,RTS_Component).GetLocation().Z;};
 float L=Yukseklik("foot_l"),R=Yukseklik("foot_r");
 UE_LOG(LogTemp,Display,TEXT("KURYE poz dur=%d ayak=%.1f/%.1f kalca=%.1f el=%.1f"),Duruyor,L,R,Yukseklik("pelvis"),Yukseklik("hand_l"));
 return R>30 && (Duruyor?(L>6 && L<15):(L>30 && FMath::Abs(Teker)>0)) &&
  FMath::Abs(Yukseklik("pelvis")-86)<4 && FMath::Abs(Yukseklik("hand_l")-119)<5;
}

void AKuryeMotor::Korna()
{
 KornaDuyulur=.85f;
 if(auto* GM=GetWorld()->GetAuthGameMode<AKuryeGameMode>())
  GM->Ses->Efekt("vespa_korna",GetActorLocation(),.52,1.2);
}

void AKuryeMotor::KazaPozu(float Sure)
{
 Speed=0;
 const float T=FMath::SmoothStep(0.f,.97f,Sure);
 const FRotator R(0,0,-89*T);
 const FVector Bel(-35,0,86);
 Govde->SetRelativeLocationAndRotation({0,0,22*T},FRotator(0,0,71*T));
 Surucu->SetWorldTransform(FTransform(R,Bel+FVector(91*T,-132*T,43*FMath::Sin(T*PI)-62*T)-R.RotateVector(Bel))*GetActorTransform());
}
