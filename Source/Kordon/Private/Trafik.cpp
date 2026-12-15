#include "KuryeSokak.h"
#include "KuryeSes.h"
#include "KuryeMotor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "KordonAssets.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

void AKuryeSokak::Taban(double X,double Y,double W,double D,double Z)
{
	auto* C=NewObject<UBoxComponent>(this);
	C->SetMobility(EComponentMobility::Static);
	C->SetWorldLocation({X,Y,Z-50});
	C->InitBoxExtent({W,D,50});
	C->SetGenerateOverlapEvents(false);
	C->SetCollisionObjectType(ECC_WorldStatic);
	C->SetCollisionEnabled(ECollisionEnabled::PhysicsOnly);
	C->SetCollisionResponseToAllChannels(ECR_Block);
	C->RegisterComponent();
}

void AKuryeSokak::Dinamik(UBoxComponent* C,float Kg,bool EngelMi)
{
	C->SetCollisionObjectType(ECC_PhysicsBody);
	C->SetCollisionResponseToChannel(ECC_PhysicsBody,ECR_Block);
	C->SetCollisionResponseToChannel(ECC_WorldStatic,ECR_Block);
	C->SetCollisionResponseToChannel(ECC_GameTraceChannel1,EngelMi?ECR_Block:ECR_Ignore);
	C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	C->SetSimulatePhysics(true);
	C->SetMassOverrideInKg(NAME_None,Kg);
	C->SetLinearDamping(.23f);
	C->SetAngularDamping(1.8f);
}

double AKuryeSokak::ParkOteleme() const
{
	return FVector::Dist2D(Araclar[0].Kutu->GetComponentLocation(),{570,-416,75});
}

void AKuryeSokak::Kaporta(FArac& V)
{
	if(!Filo || Filo->Parts.Num()!=32)return;
	const int Boya[]={7,15,8,12},Isik[]={3,18,17,16},Cam[]={23,6,0,2};
	const uint32 Ton[]={0x8d2022,0x184463,0xdcd8ce,0x343940,0xc6b597,0x546c69,0xdf9b30,0x858e9e,0xeee9dc};
	uint32 R=Ton[(Araclar.Num()-1)%UE_ARRAY_COUNT(Ton)];
	FLinearColor Renk=FLinearColor::FromSRGBColor(FColor(R>>16,R>>8,R));
	for(int J=0;J<7;J++)
	{
		auto* M=V.Parca[J]=NewObject<UStaticMeshComponent>(this);
		M->SetupAttachment(V.Kutu);
		M->SetStaticMesh(CastChecked<UStaticMesh>(Filo->Parts[8*V.Model+J]));
		M->SetRelativeLocation({0,0,-V.Yukseklik-1.4});
		M->SetRelativeScale3D(FVector(V.Olcek));
		M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		M->SetGenerateOverlapEvents(false);
		M->SetCanEverAffectNavigation(false);
		M->SetAffectDynamicIndirectLighting(false);
		M->SetAffectDistanceFieldLighting(false);
		M->SetCullDistance(13000);
		if(J==1)M->SetCastShadow(false);
		M->SetVisibility(J==6);
		if(J==6)
		{
			M->SetForcedLodModel(M->GetStaticMesh()->GetNumLODs());
			M->SetCastShadow(false);
		}
		if(J<2 || J==6)for(int K=0;K<M->GetNumMaterials();K++)
		{
			auto* Mat=M->GetMaterial(K);
			if(!Mat)continue;
			auto N=Mat->GetName();
			if(J==1 && N.EndsWith(FString::Printf(TEXT("_%d"),Cam[V.Model])))V.Cam=K;
			if(N.EndsWith(FString::Printf(TEXT("_%d"),Boya[V.Model])))
			{
				auto* MI=M->CreateDynamicMaterialInstance(K,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Sokak/OtoLake.OtoLake")));
				MI->SetVectorParameterValue("BaseColor",Renk);

			}
			if(J==0 && N.EndsWith(FString::Printf(TEXT("_%d"),Isik[V.Model])))
			{
				V.Far=M->CreateDynamicMaterialInstance(K);
				V.Far->SetScalarParameterValue("Headlight Amt LE",V.Park?0:1);
				V.Far->SetScalarParameterValue("Run Amt LE",V.Park?0:1);
			}
		}
		M->RegisterComponent();
	}
}

void AKuryeSokak::Detay(FArac& V,bool Yakin)
{
	if(!V.Parca[0] || V.Yakin==Yakin)return;
	V.Yakin=Yakin;
	++DetayGecis;
	for(int J=0;J<7;J++)V.Parca[J]->SetVisibility(Yakin!=(J==6));
}

bool AKuryeSokak::FiloTam() const
{
	int Modeller=0;
	for(const auto& V:Araclar)
	{
		if(!V.Parca[6] || V.Cam<0)return false;
		Modeller|=1<<V.Model;
	}
	return Modeller==15 && Araclar.Num()==51;
}

void AKuryeSokak::Darbe(UPrimitiveComponent* C,float Hiz)
{
	if(Hiz<920)return;
	for(auto& V:Araclar)if(V.Kutu==C && V.Cam>=0 && !V.Hasar)
	{
		V.Hasar=true;Ses->Efekt("cam_kirilma",V.Kutu->GetComponentLocation());
		++Cizik;
		V.Parca[1]->SetMaterial(V.Cam,CastChecked<UMaterialInterface>(Filo->Parts[V.Model*8+7]));
	}
}

// Peel inland between the mosque and the tower before the end of the quay.
static double AracHatti(double Y)
{
 return AKuryeSokak::Yol(Y)+118+112*FMath::SmoothStep(23000.,25200.,-Y)
  -820*FMath::SmoothStep(55100.,59600.,-Y);
}
void AKuryeSokak::Trafik(float Dt,FVector P,AKuryeMotor* Motor)
{
	if(Dt<.0001f)return;
	Fizikli=0;double EnYakin=1.e18;
 KameraBekle=FMath::Max(0.f,KameraBekle-Dt);
 const FVector Goz=Motor->Kamera->GetComponentLocation();
 const FVector Yon=Motor->Kamera->GetForwardVector();
 const FVector Giris(Yol(6100)+118,6100,75);
 const auto Gorunur=[&](FVector Q)
 {
  const FVector G=Q-Goz;
  return G.Size2D()<1250 || (G.Size2D()<13300 && (G.GetSafeNormal2D()|Yon.GetSafeNormal2D())>.32);
 };
	for(auto& V:Araclar)
	{
		auto* C=V.Kutu;
		auto T=C->GetComponentTransform();
		const FVector L=T.GetLocation();
		double D2=FVector::DistSquared2D(P,L);
		Detay(V,D2<FMath::Square(V.Yakin?2130.:1830.));
		bool Sim=C->IsSimulatingPhysics();
		if(!Sim && D2< FMath::Square(1210.))
		{
			Dinamik(C,V.Kutle,true);
			if(V.Park)C->PutAllRigidBodiesToSleep();
			else C->SetPhysicsLinearVelocity(C->GetForwardVector()*V.Hiz);
			Sim=true;
		}
		else if(Sim && D2>FMath::Square(1610.) && (!V.Park || !C->RigidBodyIsAwake()))
		{
			V.Hiz=C->GetPhysicsLinearVelocity().Size2D();
			C->SetSimulatePhysics(false);
			C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
			Sim=false;
		}
		if(Sim)++Fizikli;
		double Direksiyon=0;
		if(!V.Park)
		{
			if(D2<EnYakin){Ses->Araba(L,V.Hiz);EnYakin=D2;}
   V.Korna-=Dt;V.Gecis-=Dt;
   if(D2<830.*830 && V.Hiz>340 && V.Gecis<=0)
   {
    Ses->Efekt((&V-Araclar.GetData())%3?"araba_gecis":"dolmus_gecis",L,.31,3);
    V.Gecis=7;
   }
   auto& Surucu=Suruculer[&V-Araclar.GetData()];
   const double AralikY=L.Y-P.Y;
   const bool Takip=FMath::Abs(P.X-L.X)<186 && AralikY>0;
   const bool Bekliyor=Takip && AralikY<795 && Motor->GetSpeedKmh()<3;
   Surucu.Bekledi=Bekliyor?Surucu.Bekledi+Dt:0;
   bool Gecit=false,YayaVar=false;
   double Mesafe=Takip ? AralikY-435 : 4000;
   // Painted crossings in v6city.py. Check just the surrounding strips.
   for(int Y:{-26200,-31500,-38200,-43800,-49200,-56500})
   {
    const double Kalan=L.Y-Y;
    if(Kalan<0 || Kalan>1650)continue;
    Gecit=true;
    if(Komsu.IsEmpty())continue;
    const int B=int((Y+68000)/400);
    for(int K=B-1;K<=B+1;++K)for(int I:Komsu[K])
    {
     const auto& A=Yayalar[I];
     if(FMath::Abs(A.P.Y-Y)>225)continue;
     const double Yan=A.P.X-AracHatti(Y);
     const auto& Karar=Zihin[I];
     const bool Geciyor=Karar.Gecit>=0 && (Karar.Etap==1 || Karar.Etap==3);
     if(Geciyor || FMath::Abs(Yan)<173 || (FMath::Abs(Yan)<365 && A.Kacis>=0 && Yan*A.KacYon.X<0))
     {
      YayaVar=true;
      Mesafe=FMath::Min(Mesafe,Kalan-465);
     }
    }
   }
   if(Bekliyor && !Gecit && !YayaVar && Surucu.Bekledi>3.6f && V.Korna<=0 &&
      SokakSaat-Surucu.SonKorna>18 && Surucu.Bekledi<5)
   {
    Ses->Efekt("araba_korna",L,.31,4);
    V.Korna=5;Surucu.SonKorna=SokakSaat;
   }
   const FVector Arka=L-P;
   if(D2<910.*910 && (Arka|Yon)<-80 && FMath::Abs(Arka|Motor->Kamera->GetRightVector())<160)
    KameraBekle=.43f;
   bool Bos=P.Y<5500 || FMath::Abs(P.X-118)>240;
   const double DX=AracHatti(L.Y-350)-L.X;
			for(auto& D:Araclar)
			{
				if(D.Park || &D==&V)continue;
				FVector Q=D.Kutu->GetComponentLocation();
				if(Q.Y>5400)Bos=false;
				if(Q.Y<L.Y)Mesafe=FMath::Min(Mesafe,L.Y-Q.Y-530);
			}
			if(L.Y<-65100 && Bos && !Gorunur(Giris) && !Gorunur(L) && !Sim)
			{
				C->SetWorldLocationAndRotation(Giris,FRotator(0,-90,0),false,nullptr,ETeleportType::ResetPhysics);
				continue;
			}
			if(L.Y<-65100)Mesafe=0;
			const double Hedef=FMath::Clamp(Mesafe*1.68,0.,590.);
			const double Ac=FMath::Clamp(DX*.0018,-.28,.28);
			const FVector On=C->GetForwardVector(),Sag=C->GetRightVector();
			const double Yaw=FMath::DegreesToRadians(FMath::UnwindDegrees(T.Rotator().Yaw+90));
			Direksiyon=FMath::Clamp((Ac-Yaw)*1.8,-.45,.45);
			if(!Sim)
			{
				V.Hiz=FMath::FInterpConstantTo(V.Hiz,Hedef,Dt,360.);
				const double Y=L.Y-V.Hiz*Dt;
				C->SetWorldLocationAndRotation({AracHatti(Y),Y,75},FRotator(0,-90+FMath::RadiansToDegrees(FMath::Atan2(AracHatti(Y-100)-AracHatti(Y),100.)),0));
			}
			if(V.Far && V.Fren!=(Hedef<V.Hiz-10 || (Hedef<8 && Mesafe<10)))
			{
				V.Fren=!V.Fren;
				V.Far->SetScalarParameterValue("Brake Amt LE",V.Fren?1:0);
			}
			if(Sim)EnBuyukEgilme=FMath::Max(EnBuyukEgilme,float(-T.Rotator().Pitch));
			for(int J=0;Sim && J<4;J++)
			{
				// Four independent Chaos Vehicles springs, with contact forces at road level.
				auto& Yay=V.Yaylar[J];
				FVector W=T.TransformPosition(FVector(J<2?135:-135,J%2?76:-76,-75));
				double Z=Zemin(W);
				Yay.SetSuspensionLength(33+13+W.Z-Z,33);
				Yay.Simulate(Dt);
#if PLATFORM_WASM
    static int Samples=0;
    if(++Samples%800==1)UE_LOG(LogTemp,Display,TEXT("TRA CHAOS samples=%d bodies=%d spring=%.1f speed=%.1f wheels=%d"),Samples,Fizikli,double(Yay.GetSuspensionForce()),double(V.Hiz),Donen);
#endif
				double Fz=FMath::Clamp(double(Yay.GetSuspensionForce()),0.,V.Kutle*720.);
				if(Fz<=0)continue;
				W.Z=Z;
				FVector Vel=C->GetPhysicsLinearVelocityAtPoint(W);
				double A=J<2?Direksiyon:0;
				FVector Side=Sag*FMath::Cos(A)-On*FMath::Sin(A);
				double Fx=FMath::Clamp((Hedef-(Vel|On))*3.2,-620.,260.)*V.Kutle/4;
				double Fy=-(Vel|Side)*V.Kutle*3.3;
				FVector Grip=(On*Fx+Side*Fy).GetClampedToMaxSize(Fz*.91);
				C->AddForceAtLocation({Grip.X,Grip.Y,Fz},W);
			}
		}
		else if(!Sim || !C->RigidBodyIsAwake())continue;
		if(Sim)V.Hiz=C->GetPhysicsLinearVelocity()|C->GetForwardVector();
		if(!V.Yakin)continue;
		const double Radius=V.Parca[2]->GetStaticMesh()->GetBounds().BoxExtent.Z*V.Olcek;
		V.Tur=FMath::Fmod(V.Tur+V.Hiz*Dt/FMath::Max(1.,Radius),2*PI);
		for(int J=2;J<6;J++)
		{
			auto* W=V.Parca[J];
			FVector Hub=W->GetStaticMesh()->GetBounds().Origin*V.Olcek;
			FQuat Q=FQuat(FVector::UpVector,J<4?Direksiyon:0)*FQuat(FVector::RightVector,V.Tur);
			FVector Offset=Hub-Q.RotateVector(Hub);
			Offset.Z-=V.Yukseklik+1.4;
			W->SetRelativeLocationAndRotation(Offset,Q);
			if(!V.Park && FMath::Abs(V.Hiz)>150 && !Q.IsIdentity())++Donen;
		}
	}
 if(bKordon)
 {
  const bool Yakin=KameraBekle>0;
  Motor->Kol->TargetArmLength=FMath::FInterpTo(Motor->Kol->TargetArmLength,Yakin?389.f:633.f,Dt,Yakin?8.f:3.f);
  FVector Konum=Motor->Kol->GetRelativeLocation();
  Konum.Z=FMath::FInterpTo(Konum.Z,Yakin?231.:186.,double(Dt),Yakin?8.:3.);
  Motor->Kol->SetRelativeLocation(Konum);
 }
}

FVector AKuryeSokak::TrafikKonumu() const
{
	return Araclar.Last().Kutu->GetComponentLocation();
}
float AKuryeSokak::Donme() const
{
	return FMath::Abs(Araclar.Last().Kutu->GetPhysicsAngularVelocityInDegrees().Z);
}
float AKuryeSokak::TrafikHizi() const
{
	return FMath::Abs(Araclar.Last().Hiz);
}

bool AKuryeSokak::GecitBos(double Y) const
{
 for(const auto& V:Araclar)
 {
  if(V.Park)continue;
  const double Kalan=V.Kutu->GetComponentLocation().Y-Y;
  if(Kalan>-335 && Kalan<370+FMath::Max(0.,V.Hiz)*1.32)return false;
 }
 return true;
}
