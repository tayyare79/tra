#include "KuryeSokak.h"
#include "Genis.h"
#include "KuryeMotor.h"
#include "KuryeSes.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "GeometryCollection/GeometryCollectionComponent.h"
#include "GeometryCollection/GeometryCollectionObject.h"
#include "GeometryCollection/GeometryCollectionSimulationTypes.h"

void AKuryeSokak::Teras()
{
	for(FString Ad:{FString("Saksi"),FString("Koli")})
		Kirik.Add(Ad,LoadObject<UGeometryCollection>(nullptr,*("/Game/Sokak/GC_"+Ad+".GC_"+Ad)));
	auto Ekle=[&](FString Ad,double X,double Y,float Aci,FVector Boyut,float Kg)
	{
		if(X<0 && Izmir::Agiz(Y) && Y>-20000)return;
  FVector P(X,Y,0);
		P.Z=Zemin(P);
		FTransform T(FRotator(0,Aci,0),P);
		auto* G=Ad=="Sofra"?V4Grup("MasaFab",5500):Ad=="Sandalye"?V4Grup("Tabure",5500):Grup(Ad,7900);
		auto& E=Esyalar.Add_GetRef({Ad,T,Boyut,Kg,G,G->AddInstance(T)});
		if(Ad=="Sofra")E.Servis=V4Grup("Servis",2470)->AddInstance(FTransform(FVector(0,0,76.1))*T);
  if(Ad=="Saksi")E.Cicek=Grup(TEXT("Cicek"),7900)->AddInstance(T);
	};
	for(int I=0;I<3;I++)
	{
		double Y=-275-I*235;
		for(int J=0;J<2;J++)
		{
			double X=-615-347*J;
			Ekle("Sofra",X,Y,0,{39,39,38},24);
			for(int S:{1,-1})
			{
				Ekle("Sandalye",X+S*68,Y,S>0?180:0,{21,22,44},5);
				if(J || (I==2 && S>0))Otur({X+S*68,Y,11},S>0?180:0,(I*2+J+(S>0))%4,I*.18+(S>0?.47:0));
			}
			if(J==0 && I!=0)Ekle("Semsiye",X,Y-88,0,{21,21,107},29);
		}
	}
	Yayalar.Add({{-796,-410,11},FVector::ZeroVector,1,78,0,1,-1,2,5});
	for(int Y:{-520,-840,1500,3050,-2590,-4810,-6950,-9500,-13100,-16000,-21350})
	{
		Ekle("Saksi",Yol(Y)-(Y==-520?453:390),Y,0,{22,22,24},17);
		if(Y!=-520)Ekle("Saksi",Yol(Y)-390,Y+64,0,{22,22,24},17);
	}
	for(int Y=4000;Y>-22700;Y-=1700)
	{
		Ekle("Cop",1340,Y,0,{22,22,37},21);
		Ekle("Cop",Kiyi(Y)-528,Y+220,0,{22,22,37},21);
		Ekle("Skuter",Yol(Y)-368,Y,-85,{45,12,49},16);
	}
	for(int Y:{-790,-2860,-5510,-8590,-17420})
		Ekle("Koli",Yol(Y)-385,Y,14,{25,20,18},3);
}

void AKuryeSokak::EsyalariGuncelle(float Dt,AKuryeMotor* M)
{
	FVector P=M->GetActorLocation(),U=M->GetActorForwardVector();
	float Hiz=M->GetSpeedKmh()/.036f;
	for(auto& E:Esyalar)
	{
		if(E.Sure>=0 && !E.C && !E.GC)continue;
		FVector L=E.T.GetLocation();
		if(E.Sure<0)
		{
			if(Hiz<95 || FVector::DistSquared2D(P,L)>195.*195)continue;
			FVector Q=FMath::ClosestPointOnSegment(L,P-U*64,P+U*74);
			if(FVector::Dist2D(Q,L)>36+FMath::Min(E.Boyut.X,E.Boyut.Y))continue;
			E.Sure=0;
   if(E.Ad=="Sandalye")Ses->Efekt("sandalye_devrilme",L);
   if(E.Ad=="Sofra")Ses->Efekt("masa_devrilme",L);
			FVector D=(U*1.6+(L-Q).GetSafeNormal2D()*.63).GetSafeNormal2D();
			float V=FMath::Clamp(Hiz*.58f*24/(E.Kg+17),95.f,630.f);
			if(Kirik.Contains(E.Ad) && Hiz>510)
   {
    Ses->Efekt(E.Ad=="Koli"?"karton":"saksi_kirilma",L);
				E.G->UpdateInstanceTransform(E.Index,FTransform(FVector(0,0,-3000)),false,true);
				if(E.Cicek>=0)Grup(TEXT("Cicek"))->UpdateInstanceTransform(E.Cicek,FTransform(FVector(0,0,-3000)),false,true);
				E.GC=NewObject<UGeometryCollectionComponent>(this);
				E.GC->SetRestCollection(Kirik[E.Ad]);
				E.GC->EnableClustering=true;
				E.GC->InitialVelocityType=EInitialVelocityTypeEnum::Chaos_Initial_Velocity_User_Defined;
				E.GC->InitialLinearVelocity=D*V*.4+FVector(0,0,184);
				E.GC->InitialAngularVelocity=FVector(2,3,4);
				E.GC->SetWorldTransform(E.T);
				E.GC->SetCollisionResponseToChannel(ECC_GameTraceChannel1,ECR_Ignore);
				E.GC->SetAffectDynamicIndirectLighting(false);E.GC->SetAffectDistanceFieldLighting(false);
				E.GC->SetNotifyBreaks(true);E.GC->RegisterComponent();E.GC->SetSimulatePhysics(true);
				int Root=E.GC->GetRootIndex();
				E.GC->ApplyBreakingLinearVelocity(Root,D*V*.53+FVector(0,0,137));
				E.GC->ApplyExternalStrain(Root,L+FVector(0,0,22),105,1,1,500000);
				E.GC->AddRadialImpulse(L+FVector(0,0,5),94,160,RIF_Linear,true);
				UE_LOG(LogTemp,Display,TEXT("KURYE kirilma %s kok=%d"),*E.Ad,Root);
				continue;
			}
			auto* C=NewObject<UBoxComponent>(this);E.C=C;
			C->SetWorldLocationAndRotation(L+FVector(0,0,E.Boyut.Z+1),E.T.Rotator());
			C->InitBoxExtent(E.Boyut);C->SetCollisionResponseToAllChannels(ECR_Ignore);
			C->SetGenerateOverlapEvents(false);C->RegisterComponent();Dinamik(C,E.Kg,false);
			C->SetAngularDamping(.78);
			C->AddImpulseAtLocation((D*V+FVector(0,0,V*.32))*E.Kg,L+FVector(0,0,E.Boyut.Z*1.74));
			for(auto& Y:Yayalar)
			{
				if(Y.Dusus>=0 || Y.Sinir>=0 || Y.Etkinlik || Y.Tur!=3 || FVector::DistSquared2D(Y.P,L)>78.*78)continue;
				if(E.Ad!="Sandalye")continue;
    Y.Tur=1;Y.Evre=.22;
    auto& A=Zihin[&Y-Yayalar.GetData()];
    A.Bak=P;A.BakBasla=SokakSaat;A.BakSon=SokakSaat+1.8f;
				if(Y.Esya){Y.Esya->DestroyComponent();Y.Esya=nullptr;}
			}
		}
		E.Sure+=Dt;
		const bool Bitti=E.Sure>6 || FVector::DistSquared2D(P,L)>3000.*3000;
		if(E.GC)
		{
			if(!E.bSayildi && E.Sure>.32f && E.GC->IsRootBroken())
			{
				const auto& T=E.GC->GetComponentSpaceTransforms3f();
				if(T.Num()>3)
				{
					const float Fark=FVector3f::Distance(T[0].GetLocation(),T[2].GetLocation());
					if(Fark>5)
					{
						E.bSayildi=true;
						if(E.Ad=="Saksi")Kirilan++;
						else Karton++;
						UE_LOG(LogTemp,Display,TEXT("KURYE ayrildi %s parca=%d fark=%.2f"),*E.Ad,T.Num()-1,Fark);
					}
				}
			}
			if(Bitti){E.GC->DestroyComponent();E.GC=nullptr;}
		}
		if(E.C)
		{
			auto T=E.C->GetComponentTransform();
			T.SetLocation(T.TransformPosition({0,0,-E.Boyut.Z}));
			E.G->UpdateInstanceTransform(E.Index,T,false,true);
			if(E.Cicek>=0)Grup(TEXT("Cicek"))->UpdateInstanceTransform(E.Cicek,T,false,true);
   if(E.Servis>=0)V4Grup("Servis")->UpdateInstanceTransform(E.Servis,FTransform(FVector(0,0,76.1))*T,false,true);
			if(!E.bSayildi && E.Ad=="Sandalye" && E.C->GetUpVector().Z<.42)
			{
				E.bSayildi=true;Devrilen++;
				UE_LOG(LogTemp,Display,TEXT("KURYE sandalye dikey=%.2f"),E.C->GetUpVector().Z);
			}
			if(Bitti || !E.C->RigidBodyIsAwake()){E.C->DestroyComponent();E.C=nullptr;}
		}
	}
}
