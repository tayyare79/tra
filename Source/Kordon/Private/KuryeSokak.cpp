#include "KuryeSokak.h"
#include "Genis.h"
#include "Anit.h"
#include "KuryeMotor.h"
#include "KuryeSes.h"
#include "KordonAssets.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"

namespace
{
#include "Kiyi.inl"
float Kesit(const int* X,double Y)
{
	double T=FMath::Clamp((6500.-Y)/200.,0.,149.999999);
	int I=int(T);
	return X[I]+(X[I+1]-X[I])*(T-I);
}

FTransform Yer(double X,double Y,double Z,double Aci,double Boy=1)
{
	return FTransform(FRotator(0,Aci,0),FVector(X,Y,Z),FVector(Boy));
}
}
float AKuryeSokak::Yol(double Y){return Y<-23500?KesitV6(Y,0):Kesit(Road,Y);}
float AKuryeSokak::Kiyi(double Y){return Y<-23500?KesitV6(Y,1):Kesit(Coast,Y);}
float AKuryeSokak::Zemin(FVector P)
{
	double X=P.X-Yol(P.Y);
 if(P.Y>6500 || (P.X<-270 && (P.X<-4700 || P.Y>=-35900) && (X<-258 || P.X<-850)))return Izmir::Kot(P);
 if(P.X>6400 && P.Y>-14350 && P.Y<-11450)return FMath::Lerp(12.,52.,FMath::SmoothStep(6635.,6700.,P.X));
	if(P.Y<-23500)return X<-261?11:X<535?0:P.X>Kiyi(P.Y)-600?12:9;
 if(X < -258) return 11;
	if(X < 782) return 0;
	if(X < 1005) return 10.5;
	return P.X>Kiyi(P.Y)-562 ? 12 : 9;
}

AKuryeSokak::AKuryeSokak()
{
	RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Sokak"));
	PrimaryActorTick.bCanEverTick=false;
}
UInstancedStaticMeshComponent* AKuryeSokak::Grup(const FString& Ad,int Mesafe)
{
	if(auto* Var=Gruplar.Find(Ad))return Var->Get();
	auto* C=NewObject<UInstancedStaticMeshComponent>(this);
	C->SetupAttachment(RootComponent);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetCanEverAffectNavigation(false);
	// Pose changes and moving cars must not invalidate software Lumen cards each frame.
	// Keep direct shadows, screen traces and scene lighting on the moving instances.
	if(Mesafe<=8000 || Ad.StartsWith(TEXT("Adim")) || Ad.StartsWith(TEXT("Yerde")) ||
		Ad.StartsWith(TEXT("Oto")) || Ad.StartsWith(TEXT("Masa")))
	{
		C->SetAffectDynamicIndirectLighting(false);
		C->SetAffectDistanceFieldLighting(false);
	}
	C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Sokak/%s.%s"),*Ad,*Ad)));
	ensure(C->GetStaticMesh());
	if(Ad.StartsWith(TEXT("Adim")) || Ad.StartsWith(TEXT("Masa")))
	{
		C->SetNumCustomDataFloats(5);
		if(UzakRenk)C->SetMaterial(0,UzakRenk);
	}
	if(!FParse::Param(FCommandLine::Get(),TEXT("T38Ust")))C->SetCullDistances(Mesafe-1200,Mesafe);
	if(Ad==TEXT("Konak"))C->SetCastShadow(false);
	C->RegisterComponent();
	Gruplar.Add(Ad,C);
	return C;
}

UBoxComponent* AKuryeSokak::Engel(FName Ad,double X,double Y,double RX,double RY,double H,double Aci)
{
	auto* C=NewObject<UBoxComponent>(this);
	C->ComponentTags.Add(Ad);
 YayaEngeli(Ad,X,Y,RX,RY,Aci);
	C->SetupAttachment(RootComponent);
	C->SetRelativeLocationAndRotation(FVector(X,Y,H/2),FRotator(0,Aci,0));
	C->InitBoxExtent(FVector(RX,RY,H/2));
	C->SetGenerateOverlapEvents(false);
	C->SetCanEverAffectNavigation(false);
	C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	C->SetCollisionResponseToAllChannels(ECR_Ignore);
	C->SetCollisionResponseToChannel(ECC_GameTraceChannel1,ECR_Block);
	if(H>190 && Ad!=TEXT("Rihtim") && Ad!=TEXT("Sinir"))
		C->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
	C->RegisterComponent();
	return C;
}

void AKuryeSokak::Kur(bool Kordon)
{
	bKordon=Kordon;
	Renkli=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/Ten.Ten"));
	UzakRenk=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/UzakTen.UzakTen"));
	for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
	{
		auto* C=It->GetStaticMeshComponent();
		if(!C->GetStaticMesh())continue;
		FString Ad=C->GetStaticMesh()->GetName();
		if(Ad==TEXT("KarsiyakaUfuk") || Ad==TEXT("TenteKafe") || Ad==TEXT("IskeleVapur") || Ad==TEXT("Palmiyeler") || Ad==TEXT("Araclar")) It->SetActorHiddenInGame(true);
		if(Ad=="AtliAnit")
  {
   // Only place a physical barrier when the private plinth is in the map.
   auto* Kaide=Engel("AtliAnit",Anit::Merkez.X,Anit::Merkez.Y,Anit::X,Anit::Y,Anit::H);
   Kaide->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
   It->SetCanBeDamaged(false);
   C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  }
  if(Kordon && Ad=="IzmirKorfezi")
  {
   // Continue the original water surface north of the harbour. Reuse all
   // material slots to keep the old and new portions under the same light.
   // Share the optical parameters on both halves. Leave the engine parent intact.
   KorfezSuyu=C->CreateDynamicMaterialInstance(0);
   auto* Koy=NewObject<UStaticMeshComponent>(this);
   Koy->SetupAttachment(RootComponent);
   Koy->SetStaticMesh(C->GetStaticMesh());
   for(int J=0;J<C->GetNumMaterials();J++)Koy->SetMaterial(J,C->GetMaterial(J));
   Koy->SetCastShadow(false);Koy->SetCollisionEnabled(ECollisionEnabled::NoCollision);
   Koy->SetCanEverAffectNavigation(false);Koy->SetGenerateOverlapEvents(false);
   FTransform BT=C->GetComponentTransform();
   BT.AddToTranslation(FVector(-C->Bounds.BoxExtent.X*2+1,0,0));
   Koy->SetWorldTransform(BT);Koy->RegisterComponent();
  }
  if(Ad=="KordonZemin")
  {
   for(int J=0;J<C->GetNumMaterials();J++)
   {
    if(!C->GetMaterial(J))continue;
    const FName Mat=C->GetMaterial(J)->GetFName();
    if(Mat=="M_Cimen") C->SetMaterial(J,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/KordonOtu.KordonOtu")));
    if(Mat=="M_Parke" || Mat=="M_ParkCebi" || Mat=="M_Tas")
    {
     auto* Yeni=LoadObject<UMaterialInterface>(nullptr,Mat=="M_Tas"?TEXT("/Game/Fab/V4/Kaldirim.Kaldirim"):TEXT("/Game/Fab/V4/Arnavut.Arnavut"));
     if(Yeni)C->SetMaterial(J,Yeni);
     UE_LOG(LogTemp,Display,TEXT("KURYE tas %s %s"),*Mat.ToString(),*GetNameSafe(Yeni));
    }
   }
  }
  if(Ad==TEXT("CimDetay")) It->SetActorHiddenInGame(true);
	}
	auto Hat=[this](FName Ad,FVector2D A,FVector2D B,double Kalinlik,double H)
	{
		FVector2D D=B-A,M=(A+B)/2;
		Engel(Ad,M.X,M.Y,D.Size()/2+3,Kalinlik,H,FMath::RadiansToDegrees(FMath::Atan2(D.Y,D.X)));
	};
	FRandomStream R(352);
	Taban(3100,-8500,9000,16500,0);
	if(Kordon)
	{
		Taban(4370,-8500,3580,15600,9);
		Taban(-1100,-8500,779,15600,11);
	}
	if(!Kordon)
	{
		Engel("Kule",0,0,489,489,2500);
		Grup(TEXT("Yali"))->AddInstance(Yer(-1440,-880,0,0));
		Engel("Cami",-1440,-930,553,612,1300);
		Grup(TEXT("Konak"),32000)->AddInstance(Yer(1540,-4310,-8,0));
		for(double X:{-4500.,-3500.,2800.,3700.,4800.})
		{
			Grup(TEXT("Palmiye"))->AddInstance(Yer(X,-2350,0,X*.7,1.12));
			Engel("Palmiye",X,-2350,26,26,800);
		}
		for(int S:{-1,1})
		{
			Engel("Sinir",5500*S,0,10,2800);
			Engel("Sinir",0,2800*S,5500,10);
		}
		for(FVector2D P:{FVector2D(-22,14),{-24,8},{-9,25},{2,26},{8,25},{17,16},{-25,0}})
			Engel("Palmiye",100*P.X,-100*P.Y,105,105,400);
		for(int X=-3800;X<2500;X+=600)
		{
			Engel("Bank",X,-1900,100,31,95);
			Engel("Direk",X,-2000,9,9,400);
		}
	}
	else
	{
		for(const auto& D:Duvar)
  {
   Hat("Bina",{D[0],D[1]},{D[2],D[3]},32,2800);
   const FVector Kenar(D[2]-D[0],D[3]-D[1],0);
   if(FMath::Abs(Kenar.Y)<.8*Kenar.Size() || D[0]<-1800 || Kenar.Size()<430)continue;
   const FVector Yon=Kenar.GetSafeNormal()*FMath::Sign(Kenar.Y);
   const FVector Dis(Yon.Y,-Yon.X,0);
   const int Bolum=FMath::Max(1,FMath::RoundToInt(Kenar.Size()/332));
   for(int J=0;J<Bolum;J++)
   {
    FVector P=FVector(D[0],D[1],11)+Kenar*((J+.5)/Bolum)+Dis*22;
    V4Grup("Dograma",11500)->AddInstance(FTransform(Dis.Rotation(),P,FVector(1,1.28,1.12)));
    if(J%2==0)for(int Kat=0;Kat<3;Kat++)
     V4Grup("Dograma")->AddInstance(FTransform(Dis.Rotation(),P+FVector(0,0,425+305*Kat),FVector(.56,1.29,.81)));
   }
  }
		for(int Y=6500;Y>-23500;Y-=200)
			Hat("Rihtim",{Kiyi(Y),double(Y)},{Kiyi(Y-200),double(Y-200)},27,155);
		// IskeleYeni: terminal walls, not the projecting roof. The old
		// 72 m planter strip belonged to the retired CimDetay mesh.
		Engel("Iskele",7990,-12900,775,940,530);
		for(int S:{-1,1})for(int X:{6550,8850})
			Engel("Direk",X,-12900+1170*S,23,25.5,588);
		for(int I=0;I<7;I++)Engel("Direk",1600+179*I,-10700+160*I,9,9,1080);
		for(int J=-36;J<130;J++)
		{
			int Y=-339-180*J;
			if(!Izmir::Agiz(Y))Engel("Baba",Yol(Y)-285,Y,8,8,87);
		}
		for(int Y=4700;Y>-23400;Y-=1700)
		{
			if(Y==-400 || Y==3000 || Y==-5500 || Y==-12300)continue;
			Engel("Direk",Yol(Y)-327,Y,13,13,690);
			for(float X:{1600.f,Kiyi(Y)-600})
			{
				Engel("Direk",X,Y,9,9,560);
				Engel("Bank",X+150,Y,30,99,94);
			}
		}
		auto Palm=[&](double X,double Y)
		{
			Grup(TEXT("Palmiye"),32000)->AddInstance(Yer(X,Y,6,R.FRandRange(0,360),R.FRandRange(.85f,1.19f)));
			Engel("Palmiye",X,Y,26,26,740);
		};
		for(int I:{-52,-37,-21,-5,12,20,27,34,42,50,59,68,79,92,107,125,140,160,180,200,220})
		{
			int Y=-I*100;
			if(I!=-37 && I!=-21 && I!=50 && I!=125)Palm(Yol(Y)-748,Y);
			if(I%3==0 || I>60)
   {
    // The quay outline includes the pier. Keep the palm row on dry land.
    if(I==125 || I==140)Palm(4730,Y+(I==125?1550:-1210));
    else Palm(Kiyi(Y)-800,Y);
   }
		}
		const double Kafeler[][2]={{-54,-41},{-40,-25},{-20,-9},{-8,1.8},{9.07,24.56},{25,31},{31.3,42},{44,58},{59,74},{76,95},{96,112},{114,132},{138,149},{152,173},{175,188},{192,214},{216,234}};
		for(const auto& K:Kafeler)
		{
			double Y=-50*(K[0]+K[1]),X=Yol(Y)-(K[0]==9.07?523:444);
			const bool Acik=K[0]==-40 || K[0]==44 || K[0]==114;
			// KordonTente has glass along the front and both returns.
			if(!Acik)Engel("Kafe",X-460,Y,460,50*(K[1]-K[0]),320);
			for(int T=0;T<5;T+=2)for(int F=0;F<2;F++)
			{
				if(F && R.FRand()<.62)continue;
				if(!Acik && !F && T%2==0)V4Grup("Servis",2470)->AddInstance(Yer(X-170,-100*(K[0]+T*(K[1]-K[0])/5+.5),82,0));
    for(int S:{1,-1})
    {
     double B=-100*(K[0]+T*(K[1]-K[0])/5+.5);
					if(!Acik)Otur({X-170-242*F+57*S,B,11},S>0?180:0,R.RandRange(0,3),R.FRand());
     else {R.RandRange(0,3);R.FRand();}
				}
			}
		}
		Filo=LoadObject<UKordonAssets>(nullptr,TEXT("/Game/Fab/KordonRuntime/Fleet.Fleet"));
		auto Park=[&](int Model,double X,double Y,double A,double S=1.)
		{
			const int Tip=Model==4?0:Model+1;
			float H=(Tip==0?91:75)*S;
			auto* C=Engel("Park",X,Y,S*(Tip<2?237:220),S*(Tip==3?89:96),2*H,A);
			auto& V=Araclar.Add_GetRef({C,Tip,float(S),Tip==0?2120.f:1510.f,{},true,H});
			Kaporta(V);
		};
		Park(0,570,-416,181);Park(1,567,-681,186,.96);Park(2,543,-1539,182);Park(4,573,-1922,0,.905);
		// Keep the traffic lane clear of the original double-parked van.
		Park(4,540,-3630,0,.82);
		for(int I=0;I<61;I++)
		{
			int Y=-2200-345*I;
			if(I%7<5 || FMath::Abs(Y+3630)<300)continue;
			Park(R.RandRange(0,2),Yol(Y)+522,Y,(I%2?180.:0.)+R.FRandRange(-4.f,4.f),.95);
		}
		Amortisor.SetSuspensionMaxRaise(13);
		Amortisor.SetSuspensionMaxDrop(12);
		Amortisor.SpringRate=30000;
		Amortisor.CompressionDamping=3600;
		Amortisor.ReboundDamping=3000;
		for(int I=0;I<10;I++)
  {
   const float Y=5600-I*6800;
   const float X=Yol(Y)+(Y<-23500?230:118)-820*FMath::SmoothStep(55100.f,59600.f,-Y);
			auto* C=Engel("Trafik",X,Y,226,93,114,-90);
			C->SetWorldLocation({X,Y,75});
			auto& V=Araclar.Add_GetRef({C,1+I%3,1,1460,{}});
			Kaporta(V);
			for(int J=0;J<4;J++)V.Yaylar.Emplace(&Amortisor);
		}
	}
	if(Kordon)
	{
		for(int Y=4700;Y>-23400;Y-=1700)
			if(Y!=-400)Otur({Kiyi(Y)-450,double(Y+27),1},0,R.RandRange(0,3),R.FRand());
	}
	for(int I=0;I<(Kordon?96:26);I++)
	{
		float Y=Kordon?5950-I*300+R.FRandRange(-75,75):R.FRandRange(-1600,2350);
		float X=Kordon?((I%3==0)?Kiyi(Y)-300:(I%3==1)?880:1170):(I%2?-R.FRandRange(630,768):R.FRandRange(720,2950));
		Yayalar.Insert(FYaya{FVector(X,Y,0),FVector::ZeroVector,(I%2?-1.f:1.f),R.FRandRange(81,169),R.FRand(),R.FRandRange(.89f,1.083f),-1,R.RandRange(0,3)},I);
		if(I>1 && Kordon)Yayalar[I].Tur=(I%13==0?2:I%11==0?1:I%17==0?4:0);
	}
	for(int I=0;I<4;I++)for(int F=0;F<12;F++)
 {
  const FString Ad=F<8?FString::Printf(TEXT("Adim%d_%d"),I,F):FString(F==8?TEXT("Masa"):F==9?TEXT("Piknik"):F==10?TEXT("Uzan"):TEXT("Bekle"))+FString::FromInt(I);
  auto* G=Pozlar[I][F]=V4Grup(Ad,F==8?5300:7900);
  G->SetNumCustomDataFloats(5);G->SetMaterial(0,UzakRenk);
 }
	if(Kordon)
	{
		Grup(TEXT("KordonTente"),50000)->AddInstance(FTransform::Identity);
		auto* Iskele=Grup(TEXT("IskeleYeni"),52000);
  Iskele->AddInstance(FTransform::Identity);
  Ses->SehirKur(Iskele);
		Grup(TEXT("KiyiDetay"),50000)->AddInstance(FTransform::Identity);
		for(const TCHAR* N:{TEXT("Sirtlar"),TEXT("KorfezEvleri"),TEXT("RihtimIsik")})
		{
			auto* U=Grup(N,1900000);
			U->SetCastShadow(false);
			U->SetAffectDistanceFieldLighting(false);
			U->SetAffectDynamicIndirectLighting(false);
			U->AddInstance(FTransform::Identity);
		}
		Teras();
  ParkKur();Meydanlar();Yesillendir();MahalleKur();
	}
	HatKur();
 KararKur();
	UE_LOG(LogTemp,Display,TEXT("KURYE sokak yaya=%d trafik=%d grup=%d"),Yayalar.Num(),Araclar.Num(),Gruplar.Num());
}

FVector AKuryeSokak::IlkYaya() const { return Yayalar[1].P; }

void AKuryeSokak::Ilerle(float Dt,AKuryeMotor* Motor)
{
	const FVector P=Motor->GetActorLocation();
 if(KorfezSuyu)
 {
  // Fade to the existing material well before Cumhuriyet and Konak.
  float Su=FMath::SmoothStep(-33500.f,-23900.f,float(P.Y));
  if(FMath::Abs(Su-SuKarisim)>.002f || (Su!=SuKarisim && (Su==0 || Su==1)))
  {
   SuKarisim=Su;
   KorfezSuyu->SetVectorParameterValue("Absorption",FMath::Lerp(FLinearColor(10,150,350,8),FLinearColor(21,44,79,8),Su));
   KorfezSuyu->SetVectorParameterValue("Scattering",FMath::Lerp(FLinearColor(1,1,1,.5),FLinearColor(.87,.94,1.16,.31),Su));
   KorfezSuyu->SetScalarParameterValue("Water Roughness",.02f+Su*.045f);
   KorfezSuyu->SetScalarParameterValue("Water Specular",.225f-Su*.083f);
   KorfezSuyu->SetScalarParameterValue("Water Fresnel Specular",.225f-Su*.052f);
  }
 }
 IsikGuncelle(Dt);
 if(bKordon)MahalleAkim(Dt,P);
	Trafik(Dt,P,Motor);
	if(bKordon)EsyalariGuncelle(Dt,Motor);
	Biriken+=Dt;
	if(Biriken<1.f/30.f)return;
	const float Adim=Biriken;
	Biriken=0;
 Algila(Adim,Motor);
	SohbetSaati-=Adim;
 if(bKordon){Akis(P.Y);Ruzgar(Adim,P);TopOyna(Adim);Kuslar(Adim);PiknikFizik(Adim);}
	if(Yuz && FVector::DistSquared2D(Yuz->GetComponentLocation(),P)<1800.*1800)
	{
		Nefes+=Adim;
		Yuz->SetWorldRotation(FRotator(-3+2*FMath::Sin(Nefes*1.7),6*FMath::Sin(Nefes*.87),1.7*FMath::Cos(Nefes*.67)));
	}
	TArray<FTransform> Gorunen[4][12];
	TArray<const FYaya*> Tonlar[4][12];
	int Id=-1;
	for(FYaya& Y:Yayalar)
	{
		++Id;
  auto& A=Zihin[Id];
  if(!A.Izinli)continue;
#if WITH_EDITOR
  A.Klip=-1;
#endif
  if(Id>=KiyiSon && KiyiSon && Y.Kavsak<0 && !Y.Ten && !Y.Kapsul && !A.Nesne[0] && Y.Kacis<0 && !Y.Eve && Y.Sinir<0 && Y.Dusus<0 && FVector::DistSquared2D(Y.P,P)>9200.*9200.)continue;
  const FVector Once=Y.P;
  float Guncelleme=0;
  if(Y.Dusus<0)
  {
   A.Birikim+=Adim;
   const double Kare=FVector::DistSquared2D(Y.P,P);
   const bool Aktif=Y.GecitNo>=0 || Y.Kavsak>=0 || Y.Kacis>=0 || Y.Sinir>=0 || Y.Eve || A.BakSon>SokakSaat;
   const int DilimAraligi=Kare<2400.*2400 || Aktif ? 1 : Kare<8000.*8000 ? 2 : 5;
   if((Dilim+Id)%DilimAraligi==0 || A.Birikim>=.21f)
   {
    Guncelleme=A.Birikim;
    Yuru(Y,Id,A.Birikim,P,Motor);
    AdimSonu(Y,A,Once,A.Birikim);
    A.Birikim=0;
   }
   Anit::Disari(Y.P,90);
  }
  // Keep the steering decision independent of the visible turn, even across LOD changes.
  // A passenger leaving the queue may be walking across the lane for several strides.
  const bool Cikis=Y.Kisi.IsValid() && Y.Kacis<0 && Y.Sinir<0 && !Y.Eve && A.Sira<0 &&
    (Y.Tur==0 || Y.Tur==4) && (Y.Dinlen>0 || (Y.P.X>6200 && FMath::Abs(Y.P.Y+12800)<610));
  const float HedefAci=Cikis && !A.SonYon.IsNearlyZero()?A.SonYon.Rotation().Yaw:Y.Aci;
  const float PozHizi=Y.Kacis>=0?365.f:Cikis?286.f:212.f;
  A.GorunenAci=A.YonHazir?FMath::FixedTurn(A.GorunenAci,HedefAci,Adim*PozHizi):HedefAci;
  A.YonHazir=true;
  if(A.Rol>=EGun::Gevrek)GunNesne(Y,A,P);
  if(!A.Disarda)
  {
   HavuzBirak(Y);
   KapsulGuncelle(Y,Id,Motor);
   continue;
  }
  if(Y.Tur==4 || Y.Etkinlik==7 || Y.Etkinlik==6)Canlilar(Y,P,Adim,Motor);
  if(Y.Etkinlik==6)continue;
  KapsulGuncelle(Y,Id,Motor);
  // The final constraint can cancel a proposed step. Count only the actual
  // displacement over the full update interval, also for time-sliced walkers.
  if(Guncelleme>0)
  {
   const double Esik=20.*Guncelleme;
   A.YavasSure=FVector::DistSquared2D(Y.P,Once)<Esik*Esik?A.YavasSure+Guncelleme:0;
  }
  if(SohbetSaati<=0 && Y.Dusus<0 && Y.Sinir<0 && Y.Kacis<0 && !Y.Eve && Zihin[Id].BakSon<SokakSaat && (Y.Tur==3 || Y.Es>=0) && FVector::DistSquared2D(Y.P,P)<815.*815)
  {
   if(Ses->Konus(Id,Y.SesNo,"sohbet",Y.P))SohbetSaati=8+Id%6;
  }
  if(Yakinda(Y,P,Adim))continue;
		if(Y.Tur==3 && Y.Etkinlik!=6)
  {
   const int K=Y.Etkinlik==5?10:Y.Etkinlik?9:8;
   if(FVector::DistSquared2D(P,Y.P)<(Y.Etkinlik?7900.*7900.:5200.*5200.))
			{
				Gorunen[Y.Tip][K].Add(Yer(Y.P.X,Y.P.Y,Y.P.Z,Y.Aci));
				Tonlar[Y.Tip][K].Add(&Y);
			}
			continue;
		}
		if(FVector::DistSquared2D(P,Y.P)>8300.*8300.)continue;
		const int F=Y.Tur==1 || Y.Tur==2 || A.YavasSure>=.08f?11:FMath::Clamp(int(Y.Evre*8),0,7);
#if WITH_EDITOR
  A.Klip=F<8?0:1;
#endif
		Tonlar[Y.Tip][F].Add(&Y);
		Gorunen[Y.Tip][F].Emplace(FRotator(0,A.GorunenAci,0),Y.P,FVector(Y.Boy));
	}
	if(SohbetSaati<=0)SohbetSaati=.65f;
 for(int I=0;I<4;I++)for(int F=0;F<12;F++)
	{
		auto* G=Pozlar[I][F];
		auto& T=Gorunen[I][F];
#if WITH_EDITOR
  PozKisi[I][F].Reset();
  for(const auto* Q:Tonlar[I][F])PozKisi[I][F].Add(int(Q-Yayalar.GetData()));
#endif
  if(F>=8 && F<=10)
  {
   auto& Eski=Oturanlar[I][F-8];
   if(Eski==Tonlar[I][F])continue;
   Eski=Tonlar[I][F];
  }
		while(G->GetInstanceCount()>T.Num())G->RemoveInstance(G->GetInstanceCount()-1);
		while(G->GetInstanceCount()<T.Num())G->AddInstance(T[G->GetInstanceCount()]);
		for(int J=0;J<T.Num();J++)G->SetCustomData(J,MakeArrayView(Tonlar[I][F][J]->Ton),false);
		if(T.Num())G->BatchUpdateInstancesTransforms(0,T,false,true,true);
	}
	
}
