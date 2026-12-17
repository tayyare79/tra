#include "KuryeSokak.h"
#include "KuryeMotor.h"
#include "SemtTen.h"
#include "KuryeSes.h"
#include "ZoneGraphData.h"
#include "ZoneGraphSubsystem.h"
#include "ZoneGraphQuery.h"
#include "MassEntitySubsystem.h"
#include "MassEntityManager.h"
#include "MassCrowdFragments.h"
#include "MassCrowdSubsystem.h"
#include "MassZoneGraphNavigationFragments.h"
#include "MassCommonFragments.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "PhysicsControlComponent.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "PhysicsEngine/BodyInstance.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

void AKuryeSokak::Otur(FVector P,float Yon,int Tip,float Evre)
{
	Yayalar.Add({P,FVector::ZeroVector,1,0,Evre,1,-1,Tip,3,Yon});
}

void AKuryeSokak::HatKur()
{
	for(int I=0;I<4;I++)
	{
		FString N=FString::Printf(TEXT("Yaya%d"),I);
		Tenler.Add(LoadObject<USkeletalMesh>(nullptr,*("/Game/Fab/V5/"+N+"."+N)));
		Hareket.Add(LoadObject<UAnimSequence>(nullptr,*("/Game/Fab/V5/"+N+"_Anim."+N+"_Anim")));
	}
	auto Klip=[&](FString Model,FString Ad)
 {
  DostModel.Add(LoadObject<USkeletalMesh>(nullptr,*(Model+"."+FPaths::GetCleanFilename(Model))));
  DostPoz.Add(LoadObject<UAnimSequence>(nullptr,*(Ad+"."+FPaths::GetCleanFilename(Ad))));
 };
 for(const TCHAR* A:{TEXT("Walk_Loop"),TEXT("Run_Loop"),TEXT("Idle_Playing")})
  Klip("/Game/German_Shepherd_3D_Model/Models/SK_GermanShepherd_01",FString("/Game/German_Shepherd_3D_Model/Animations/A_type1_")+A+"_v01");
 for(const TCHAR* A:{TEXT("OturDost"),TEXT("Cocuk0"),TEXT("Cocuk1")})
  {
  const FString Dir=FString(A).StartsWith(TEXT("Cocuk"))?TEXT("/Game/V6/"):TEXT("/Game/Fab/V5/");
  Klip(Dir+A,Dir+A+"_Anim");
 }
 if(!bKordon){Dagit();return;}
	Hatlar=GetWorld()->SpawnActor<AZoneGraphData>();
	auto* Z=GetWorld()->GetSubsystem<UZoneGraphSubsystem>();
	if(Hatlar->IsRegistered())Z->UnregisterZoneGraphData(*Hatlar);
	auto& S=Hatlar->GetStorageMutable();
	auto& Alan=S.Zones.AddDefaulted_GetRef();
	for(int I=0;I<12;I++)
	{
		auto& L=S.Lanes.AddDefaulted_GetRef();
		L.Width=I==5?520:210;L.PointsBegin=S.LanePoints.Num();
		float U=0;
		const int Bas=I<6?-23200:-66600;
  for(int Y=Bas;Y<=(I<6?6200:-23400);Y+=200)
		{
			float X=I==0?Kiyi(Y)-235:I==1?Yol(Y)+901:I==2?Yol(Y)+1270:I==3?Kiyi(Y)-390:I==4?Yol(Y)+1068:Kiyi(Y)-1040;
			if(I>=6)
   {
    const float K=Kiyi(Y);
    const float HatX[]={K-235,Yol(Y)+845,Yol(Y)+1090,K-419,Yol(Y)+1370,K-791};
    X=HatX[I-6];
    if(I==7 || I==8 || I==10)
    {
     const double Sapma=1-FMath::SmoothStep(650.,2000.,FMath::Abs(Y+40900.));
     // Put all three lanes on the road side of the full stepped apron.
     const double G=1-FMath::SmoothStep(880.,1820.,FMath::Abs(Y+29200.));
     X=FMath::Lerp(double(X),I==7?661.:I==8?795.:923.,G);
     // Keep a verge between the usual walking line and the kerb.
     // Preserve the three separate walking lines instead of compressing them at the kerb.
     X-=Sapma*(I==10?445:I==8?302:156);
     // Pass the palm and its root bed on the seaward side without
     // compressing opposing walkers into the same line.
     X+=158.*(1.-FMath::SmoothStep(265.,1025.,FMath::Abs(Y+32070.)));
     if(Y<-56500)X+=1090*FMath::SmoothStep(56500.,58500.,double(-Y));
    }
   }
   // Keep the ferry terminal clear even at the discontinuity in the shore line.
   if(I<6 && (I==0 || I==3 || I==5) && FMath::Abs(Y+12900)<2200)
    X=FMath::Min(X,I==0?6855.f:I==3?6590.f:6290.f);
   FVector P(X,Y,0);
			P.Z=Zemin(P);
			const FVector D=Y==Bas?FVector::RightVector:P-S.LanePoints.Last();
			if(Y!=Bas)U+=D.Size();
			S.LanePointProgressions.Add(U);
			S.LanePoints.Add(P);S.Bounds+=P;
			S.LaneTangentVectors.Add(D.GetSafeNormal());
			S.LaneUpVectors.Add(FVector::UpVector);
		}
		L.PointsEnd=S.LanePoints.Num();
	}
	Alan.Bounds=S.Bounds;Alan.LanesEnd=S.Lanes.Num();
	Z->RegisterZoneGraphData(*Hatlar);
	auto& E=GetWorld()->GetSubsystem<UMassEntitySubsystem>()->GetMutableEntityManager();
	const UScriptStruct* Parcalar[]={FMassCrowdTag::StaticStruct(),FMassCrowdLaneTrackingFragment::StaticStruct(),
		FMassZoneGraphLaneLocationFragment::StaticStruct()};
	auto Tip=E.CreateArchetype(MakeArrayView(Parcalar));
	int Id=0;
	for(auto& Y:Yayalar)
	{
		Y.Merkez=Y.P;
		if(Y.Tur==3 || Y.Tur==5)continue;
		Y.Kisi=E.CreateEntity(Tip);
		auto& F=E.GetFragmentDataChecked<FMassZoneGraphLaneLocationFragment>(Y.Kisi);
		int I=(Id>=96?6:0)+Id%6; ++Id;
		F.LaneHandle=FZoneGraphLaneHandle(I,S.DataHandle);
		F.LaneLength=S.LanePointProgressions[S.Lanes[I].PointsEnd-1];
		F.DistanceAlongLane=(I>=6?(Y.P.Y+66600)/43200:(Y.P.Y+23200)/29400)*F.LaneLength;
		FZoneGraphLaneLocation Q;
		UE::ZoneGraph::Query::CalculateLocationAlongLane(S,I,F.DistanceAlongLane,Q);
		Y.P=Q.Position;
		Y.Yon=((Id/6+I*3)%5<2)?-1:1;
		if(Id==2)Y.Yon=-1;
	}
 if(bKordon){GecitKur();KiyiSon=Yayalar.Num();MahalleAkimKur();GunKur();}
	Dagit();
	Musteri();
	UE_LOG(LogTemp,Display,TEXT("KURYE MassCrowd=%d hat=%d kayit=%d"),Id,S.Lanes.Num(),
		int(GetWorld()->GetSubsystem<UMassCrowdSubsystem>()->HasCrowdDataForZoneGraph(S.DataHandle)));
}

void AKuryeSokak::Yuru(FYaya& Y,int Id,float Dt,FVector P,AKuryeMotor* Motor)
{
	if(Tepki(Y,Id,Dt,P,Motor))return;
 if(Y.Kavsak>=0){SokaktaYuru(Y,Dt,P,Motor);return;}
 if(Y.GecitNo>=0){GecitteYuru(Y,Dt,P,Motor);return;}
 if(Y.SokakNo<0)Y.Saat+=Dt;
	if(Y.Etkinlik==6)
 {
  const float Faz=ParkSaat*2.05f+Y.Sohbet;
  FVector Hedef=Y.Merkez+FVector(Y.Yon*32*FMath::Cos(Faz),38*FMath::Sin(Faz),0);
  FVector U=Motor->GetActorForwardVector();
  FVector Hat=FMath::ClosestPointOnSegment(Hedef,P-U*94,P+U*(94+FMath::Max(0.f,Motor->IleriHiz())*.41));
  if(FVector::DistSquared2D(Hedef,Hat)<137.*137)
  {
   FVector N=(Hedef-Hat).GetSafeNormal2D();
   Hedef=Hat+(N.IsNearlyZero()?Motor->GetActorRightVector():N)*148;
   Hedef.Z=Y.Merkez.Z;
  }
  Y.P=FMath::VInterpConstantTo(Y.P,Hedef,Dt,384);
  Y.Evre=FMath::Frac(Y.Evre+1.43f*Dt);
  Y.Aci=(Y.Yon>0?180:0)+13*FMath::Sin(Faz);
  return;
 }
 auto& A=Zihin[Id];
 Y.Dinlen=FMath::Max(-1.f,Y.Dinlen-Dt);
 if(A.SesAni>=0 && A.SesAni<=SokakSaat)
 {
  A.SesAni=-1;
  if(FVector::DistSquared2D(Y.P,P)<740.*740)Ses->Konus(Id,Y.SesNo,"sinir",Y.P);
 }
 if(A.Disarda && bKordon && (Y.Kacis>=0 || FVector::DistSquared2D(P,Y.P)<1550.*1550) && Kacin(Y,Id,Dt,P,Motor))return;
 if(A.Disarda && A.BakBasla<=SokakSaat && A.BakSon>SokakSaat)
 {
  float Hedef=(A.Bak-Y.P).Rotation().Yaw;
  if(Y.Tur==3)
  {
   if(A.TanikSon>SokakSaat && SokakSaat>A.BakBasla+.32f)
    Hedef=(P-Y.P).Rotation().Yaw;
   const float Delta=FMath::FindDeltaAngleDegrees(A.Oturma,Hedef);
   const float Pay=Y.P.X<0?53.f:65.f;
   Hedef=A.Oturma+FMath::Clamp(Delta,-Pay,Pay);
   if(A.TanikSon>SokakSaat)
   {
    // Brief startle before following the rider. Avoid a 120 degree swivel
    // when someone passes directly behind a chair.
    const float T=FMath::Clamp((SokakSaat-A.BakBasla)/.54f,0.f,1.f);
    const float Geri=FMath::Sin(PI*T);
    Hedef=FMath::Lerp(Hedef,A.Oturma+(Delta>=0?-24.f:24.f),Geri*.82f);
   }
  }
  Y.Aci=FMath::FixedTurn(Y.Aci,Hedef,Dt*(Y.Tur==3?174:235+35*A.Mizac));
  return;
 }
 if(Y.SokakNo>=0){SokaktaYuru(Y,Dt,P,Motor);return;}
 if(A.Rol>=EGun::Vitrin && GunAdimi(Y,Id,Dt,P))return;
 if(Y.Tur==3)
 {
  Y.Aci=FMath::FixedTurn(Y.Aci,A.Oturma,Dt*85);
  return;
 }
	if(Y.Tur==5)
	{
		Y.P=AdimAt(Id,Y.Merkez+FVector(0,115*FMath::Sin(Y.Saat*.84),0),Dt,112,false);
		Y.Yon=FMath::Cos(Y.Saat*.84)>0?1:-1;
		Y.Aci=FMath::FixedTurn(Y.Aci,Y.Yon*90,Dt*280);
		Y.Evre=FMath::Frac(Y.Evre+Dt*.69);
		return;
	}
	if(Y.Es>=0 && (Y.Saat>Y.Sohbet || Yayalar[Y.Es].Dusus>=0))
 {
  const int J=Y.Es;
  auto& D=Yayalar[J];
  if(D.Dusus<0 && D.Es==Id && (FMath::Min(Id,J)/19)%3!=1)
  {
   A.Arkadas=J;Zihin[J].Arkadas=Id;
   D.Yon=Y.Yon;
   D.Hiz=Y.Hiz=FMath::Min(D.Hiz,Y.Hiz);
   D.Es=-1;D.Tur=0;
  }
  Y.Es=-1;Y.Tur=0;
 }
 // Stagger individual breaks. A phone user puts the phone away before walking.
 if(Y.Kisi.IsValid() && A.Engelli>.61f)
 {
  // Move to the open side after a blocked overtaking attempt.
  double En=-1;
  for(double S:{-1.,1.})for(double L:{85.,145.,215.})
  {
   const FVector C=Y.P+FVector(S*L,65*Y.Yon,0);
   if(!Acik(C,true) || !GecitBos(C,Id))continue;
   double Bos=Alan(Id,C,.2);
   if(Bos>En){En=Bos;Y.Ofset=FMath::Clamp(Y.Ofset+S*L,-277.,277.);}
  }
  if(En<65)Y.Yon*=-1;
  A.Engelli=0;
 }
 if(Y.Kisi.IsValid() && Y.Es<0 && A.Arkadas<0 && A.Sira<0 && Y.Saat>A.Sonraki)
 {
  if(Y.Tur==2 || Y.Tur==1)
  {
   if(Y.Esya){Y.Esya->DestroyComponent();Y.Esya=nullptr;}
   Y.Tur=0;A.Sonraki=Y.Saat+52+Id%31;
  }
  else if(Y.Tur==0)
  {
   Y.Tur=1;A.Sonraki=Y.Saat+2.4f+.32f*(Id%9);
  }
 }
	// Join only at the tail. An empty place in front belongs to the next
 // waiting passenger. Approach from the paved apron, clear of the rails.
 if(Y.Kisi.IsValid() && Y.Tur==0 && A.Arkadas<0 && A.Sira<0 &&
    Y.P.X>6000 && Y.P.X<6860 && FMath::Abs(Y.P.Y+12800)<430 && A.VapurSon<=SokakSaat && Id%3!=1)
 {
  int Son=-1, Benzer=0;
  for(int I=0;I<4;++I)if(Kuyruk[I]>=0)
  {
   Son=I;
   if(Yayalar[Kuyruk[I]].Tip==Y.Tip)++Benzer;
  }
  if(Son<3 && Benzer<2 && (Son<0 || Yayalar[Kuyruk[Son]].Tip!=Y.Tip))
  {
   A.Sira=Son+1;Kuyruk[A.Sira]=Id;A.VapurSon=SokakSaat+34;A.Sure=0;
  }
 }
 if(A.Sira>=0)
 {
  while(A.Sira>0 && Kuyruk[A.Sira-1]<0)
  {
   Kuyruk[A.Sira]=-1;Kuyruk[--A.Sira]=Id;
  }
  const FVector SiraYeri(6960-A.Sira*114,-12809+9*(Id%3),12);
  const bool Bekliyor=FVector::DistSquared2D(Y.P,SiraYeri)<=21.*21;
  if(A.Sira==0 && Bekliyor)A.Sure+=Dt;
  if(A.Sure>=4.3+.67*(Id%5) || SokakSaat>=A.VapurSon)
  {
   Kuyruk[A.Sira]=-1;A.Sira=-1;A.VapurSon=SokakSaat+95;A.Sure=0;
   A.Sonraki=Y.Saat+18;Y.Tur=0;
  }
  else if(!Bekliyor)
  {
   // Turn towards the correct opening before crossing the face of the gates.
   const FVector H=A.Sira==0 && FMath::Abs(Y.P.Y+12800)>69?
     FVector(6875,-12800,12):SiraYeri;
   const FVector Eski=Y.P;
   const FVector Sonraki=AdimAt(Id,H,Dt,123,false);
   // In the last stride, wait for a passenger to clear the way instead
   // of alternating between two equal detours into the neighbouring lane.
   const double EskiUzaklik=FVector::Dist2D(Eski,H);
   if(EskiUzaklik>123 || FVector::Dist2D(Sonraki,H)<EskiUzaklik-Dt*18)Y.P=Sonraki;
   const FVector D=Y.P-Eski;
   Y.Tur=D.Size2D()>Dt*35?0:1;
   Y.Aci=FMath::FixedTurn(Y.Aci,(H-Y.P).Rotation().Yaw,Dt*185);
   Y.Evre=FMath::Frac(Y.Evre+D.Size2D()/128.);
   return;
  }
  else
  {
   Y.Tur=1;
   Y.Aci=FMath::FixedTurn(Y.Aci,13*FMath::Sin(.79*Y.Saat+Id*.93),Dt*95);
   return;
  }
 }
 const bool Dur=Y.Tur==1 || Y.Tur==2;
	if(!Dur && !bKordon)Y.Evre=FMath::Frac(Y.Evre+Dt*Y.Hiz/128);
	float Hedef=Dur?35*FMath::Sin(Id*4.3):90*Y.Yon;
	if(Y.Es>=0)Hedef=(Yayalar[Y.Es].P-Y.P).Rotation().Yaw;
	Y.Aci=FMath::FixedTurn(Y.Aci,Hedef,Dt*240);
	if(!Y.Kisi.IsValid() && bKordon)return;
 if(Dur && bKordon)return;
	if(!bKordon)
	{
		Y.P.Y+=Y.Hiz*Dt*Y.Yon;
		if(Y.P.Y>2500 || Y.P.Y<-1700)Y.Yon=Y.P.Y>2500?-1:1;
		return;
	}
	auto& E=GetWorld()->GetSubsystem<UMassEntitySubsystem>()->GetMutableEntityManager();
	auto& F=E.GetFragmentDataChecked<FMassZoneGraphLaneLocationFragment>(Y.Kisi);
	if(!Dur)
 {
  double Hiz=Y.Hiz;
  if(A.Arkadas>=0)
  {
   const auto& D=Yayalar[A.Arkadas];
   const double Fark=(D.P.Y-Y.P.Y)*Y.Yon;
   if(FMath::Abs(Fark)>980 || D.Yon!=Y.Yon)A.Arkadas=-1;
   else Hiz*=FMath::Clamp(1.+Fark/270.,.28,1.38);
  }
  F.DistanceAlongLane+=Y.Yon*Hiz*Dt;
 }
	if(F.DistanceAlongLane>=F.LaneLength || F.DistanceAlongLane<0)
	{
		Y.Yon=-Y.Yon;
		F.DistanceAlongLane=FMath::Clamp(F.DistanceAlongLane,0.f,F.LaneLength);
	}
	FZoneGraphLaneLocation Q;
	UE::ZoneGraph::Query::CalculateLocationAlongLane(Hatlar->GetStorage(),F.LaneHandle.Index,F.DistanceAlongLane,Q);
	FVector N=Q.Position;
	N.X+=Y.Ofset;
 if(!Dur)N.X+=21*FMath::Sin(Y.Saat*.52+Id*2.41);
 N.X=FMath::Clamp(N.X,Yol(N.Y)+(N.Y<-23500?545.:810.),Kiyi(N.Y)-75.);
 // Through walkers use the apron behind the last queue slot, not the gate opening.
 const double Iskele=FMath::Abs(N.Y+12800);
 if(Iskele<1700)N.X=FMath::Min(N.X,6370.+FMath::Max(0.,Iskele-560.)*.86);
 // Recover the walking pace gradually before reversing onto the promenade.
 const float Gecis=FMath::SmoothStep(.18f,.65f,Y.Dinlen);
 const float Sinir=208.f-182.f*Gecis;
 Y.P=AdimAt(Id,N,Dt,Sinir,false);
}

bool AKuryeSokak::Yakinda(FYaya& Y,FVector P,float Dt)
{
	auto& A=Zihin[&Y-Yayalar.GetData()];
 const bool Tam=A.Rol==EGun::Bisiklet || A.Rol==EGun::Araba || A.Rol==EGun::Dukkan;
 const double R=(A.Rol==EGun::Bisiklet?6225:Tam?2600:Y.Tur==3?1240:1610)+(Y.Ten?175:0);
 const bool Yeni=!Y.Ten;
	auto*& C=Y.Ten;
	if(Y.Dusus<0 && Y.Sinir<0 && !Y.Eve && FVector::DistSquared2D(P,Y.P)>R*R)
	{
  HavuzBirak(Y);
		return false;
	}
	if(!C)
	{
		if(BosTen[Y.Tip].Num())C=BosTen[Y.Tip].Pop();
		else
		{
			C=NewObject<USemtTen>(this);
			C->SetSkeletalMeshAsset(Tenler[Y.Tip]);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetGenerateOverlapEvents(false);
			C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);
			C->SetCanEverAffectNavigation(false);C->RegisterComponent();
			C->PlayAnimation(Hareket[Y.Tip],false);C->SetPlayRate(0);
		}
		C->SetVisibility(true);C->SetComponentTickEnabled(true);
		if(Renkli)
		{
			auto* Mat=Cast<UMaterialInstanceDynamic>(C->GetMaterial(0));
			const bool Esik=A.Rol==EGun::Araba || A.Rol==EGun::Dukkan;
   auto* Kaynak=Esik?EsikRenk.Get():Renkli.Get();
   if(!Mat || Mat->Parent!=Kaynak)Mat=C->CreateDynamicMaterialInstance(0,Kaynak);
			static const FName Kod[]={"RedK","GreenK","BlueK","SkinK","HairK"};
			for(int I=0;I<5;I++)Mat->SetScalarParameterValue(Kod[I],Y.Ton[I]);
   Mat->SetScalarParameterValue("TypeK",Y.Tip);
		}
		if(A.Rol!=EGun::Bank && Y.Tur>=2 && Y.Tur!=4 && Y.Etkinlik!=7 && Y.Etkinlik!=5 && Y.Etkinlik!=6 && (Y.Tur!=3 || Y.Etkinlik>0 || Y.P.X<0))
		{
			Y.Esya=NewObject<UStaticMeshComponent>(this);
			const TCHAR* Esya[]={TEXT("Kahve"),TEXT("Kumru"),TEXT("Cay"),TEXT("Kahve"),TEXT("Su"),TEXT(""),TEXT(""),TEXT("")};
   const FString N=Y.Tur==2?TEXT("Telefon"):Esya[Y.Etkinlik];
   const FString YolAd=N=="Telefon"?TEXT("/Game/Sokak/"):TEXT("/Game/Fab/V4/");
			Y.Esya->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*(YolAd+N+"."+N)));
			Y.Esya->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Y.Esya->SetAffectDynamicIndirectLighting(false);Y.Esya->SetAffectDistanceFieldLighting(false);
			Y.Esya->RegisterComponent();
		}
	}
	const auto& Bellek=Zihin[&Y-Yayalar.GetData()];
 const bool Irkil=Y.Tur==3 && Bellek.BakBasla<=SokakSaat && Bellek.BakSon>SokakSaat;
 const float Tepki=Y.Kacis-A.Gecikme;
 const bool Kacti=Y.Kacis>=0 && Tepki>0;
 const bool Geri=Kacti && A.TepkiNo==0 && Tepki<.4f;
 int Clip=Y.Eve?0:Y.Yumruk>=0?(Y.Tip%2?16:15):Y.Sinir>=0?(Y.Sinir<.54?13:Bellek.Saldir?14:1):Kacti?(Geri?0:7):
  Irkil?3:A.Rol==EGun::Kosu && Y.Tur==0?7:A.Rol==EGun::Bisiklet?3:
  A.Rol==EGun::Masa && Y.Tur==3?(A.Parca==0?17:3):Y.Etkinlik==5?10:Y.Etkinlik==6?0:Y.Etkinlik?(Y.Etkinlik==1?8:9):
  Y.Tur==3 && Y.P.X>0?17+Y.Tip%2:Y.Tur==5?5:Y.Tur<=3?Y.Tur:0;
	const bool Durakla=A.YavasSure>=.08f && (Clip==0 || Clip==5 || Clip==7);
 if(Durakla)Clip=1;
#if WITH_EDITOR
 A.Klip=Y.bDusme?-1:Clip;
#endif
 const float T=Clip==15 || Clip==16?FMath::Clamp(Y.Yumruk/.89f,0.f,1.f):Clip==14?Y.Evre:Clip==13?Y.Sinir/.54f:Geri?1.f-FMath::Frac(Tepki*1.7f+Y.Evre):
  Clip==7?(!Kacti?Y.Evre:FMath::Frac(Tepki*(1.91f+.11f*A.TepkiNo)+Y.Evre+.173f*Y.Tip)):Clip && Clip!=5?FMath::Frac(Y.Saat/(5.7+Y.Tip*.51)+Y.Evre):Y.Evre;
	if(!Y.bDusme)
	{
		const bool Esikte=(A.Asama==1 || A.Asama==3) && Y.Kacis<0 && Y.Dusus<0;
  const FVector EsikOfset=!Esikte?FVector::ZeroVector:
   A.Rol==EGun::Dukkan?-A.Eksen*(51*(1-A.Oran)):
   A.Rol==EGun::Araba?FRotator(0,A.Donus,0).RotateVector(FVector(47,-FMath::Sign(A.Parca)*47,0)*(1-A.Oran)):FVector::ZeroVector;
  CastChecked<USemtTen>(C)->Gecis(Yeni,Kacti,Clip,Dt);
  C->SetWorldTransform(FTransform(FRotator(0,A.GorunenAci,0),Y.P+EsikOfset,FVector(Y.Boy)),false,nullptr,ETeleportType::TeleportPhysics);
		C->SetPosition(Hareket[Y.Tip]->GetPlayLength()*(31*Clip+T*30)/588.f,false);
  GunPoz(Y,A,int(&Y-Yayalar.GetData()),Dt);
  if(Yeni)C->RefreshBoneTransforms();
		if(Y.Esya)
		{
			Y.Esya->SetVisibility((A.Rol!=EGun::Masa || A.Parca!=0) && !Irkil && Y.Kacis<0 && Y.Sinir<0 && !Y.Eve);
   if(Y.Tur==3 || Y.Tur==5)
   {
    const FVector El=C->GetSocketLocation("hand_l");
    Y.Esya->SetWorldLocationAndRotation(El+C->GetComponentQuat().RotateVector(FVector(5,5,-2)),C->GetComponentRotation());
   }
			if(Y.Tur==2)Y.Esya->SetWorldLocationAndRotation(C->GetSocketLocation("hand_l")+FVector(0,0,6),FRotator(0,Y.Aci+90,0));
			

		}
	}
	if(Y.Kacis>.18f && Y.Kacis<.39f && C->GetSocketLocation("hand_l").Z>C->GetSocketLocation("back").Z+15)
    ElKaldirdi=true;
 if(Y.Dusus<0)return true;
	if(!Y.bDusme)
	{
		C->RefreshBoneTransforms();
		C->SetCollisionProfileName(TEXT("Ragdoll"));
		C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		C->SetCollisionResponseToChannel(ECC_GameTraceChannel1,ECR_Ignore);
		C->SetAllBodiesSimulatePhysics(true);
		// Folded knees can begin inside another shape. Limit separation velocity
  // per body, without reducing the horizontal contact impulse.
  for(auto* Body:C->Bodies)if(Body)
  {
   Body->SetMaxDepenetrationVelocity(66);
   Body->SetMaxAngularVelocityInRadians(Y.Tur==3?5.1f:8.6f,false);
  }
  C->SetAllPhysicsLinearVelocity(Y.V);
		Y.Kontrol=NewObject<UPhysicsControlComponent>(this);
		Y.Kontrol->RegisterComponent();
		Y.Parcalar=Y.Kontrol->CreateBodyModifiersFromSkeletalMeshBelow(C,"pelvis",true,"Dusme",FPhysicsControlModifierData());
		Y.bDusme=true;
		if(Y.Esya)Y.Esya->SetVisibility(false);
		if(Y.Tur==1 || Y.Tur==2)
		{
			Y.Tur=0;Y.Es=-1;
			if(Y.Esya){Y.Esya->DestroyComponent();Y.Esya=nullptr;}
		}
		C->AddImpulse(Y.V*.22,"back",true);
		UE_LOG(LogTemp,Display,TEXT("KURYE ragdoll govde=%d pelvis=%s"),Y.Parcalar.Num(),*C->GetSocketLocation("pelvis").ToString());
	}
	if(Y.Dusus>0 && Y.Dusus<.62)
 {
  for(auto* Body:C->Bodies)if(Body && Body->IsInstanceSimulatingPhysics())
  {
   FVector V=Body->GetUnrealWorldVelocity();
   const float Ust=Y.Tur==3?159:238;
   if(V.Z>Ust || V.Size2D()>650)
   {
    V.Z=FMath::Min(V.Z,double(Ust));
    Body->SetLinearVelocity(V.GetClampedToMaxSize2D(650),false);
   }
  }
 }
 const float Once=Y.Dusus;
 Y.Dusus+=Dt;
 if(Once<.34 && Y.Dusus>=.34)Ses->Efekt(Y.Etkinlik?"dusme_cim":"dusme_tas",Y.P,.58);
 if(Once<.93 && Y.Dusus>=.93)
 {
  FVector Yer=C->GetSocketLocation("pelvis");
  const FVector Bel=Yer;
  Yer.Z=bKordon?Zemin(Yer):0;
  if(FVector::Dist2D(Yer,Y.P)<1050)Y.P=Yer;
  const FVector Eksen=C->GetSocketLocation("head")-Bel;
  const FVector Omuz=C->GetSocketLocation("upperarm_r")-C->GetSocketLocation("upperarm_l");
  Y.ArkaUstu=(Omuz^Eksen).Z>0;
  Y.Aci=(Y.ArkaUstu?-Eksen:Eksen).Rotation().Yaw;
 }
 
	const float Agirlik=FMath::SmoothStep(0.f,.11f,Y.Dusus)*(1-FMath::SmoothStep(1.04f,1.82f,Y.Dusus));
	Y.Kontrol->SetBodyModifiersPhysicsBlendWeight(Y.Parcalar,Agirlik);
	if(Y.Parcalar.Num()>=6 && C->IsSimulatingPhysics("pelvis"))
	{
		if(Agirlik>.97f && C->GetSocketLocation("pelvis").Z<Y.P.Z+70)++FizikGordu;
		if(Y.Dusus>1.4 && Agirlik>.1 && Agirlik<.9)++GecisGordu;
	}
	if(Y.Dusus>.96)
	{
		const float Kalk=FMath::Clamp((Y.Dusus-1.16f)/(Bellek.KalkSure-1.18f),0.f,1.f);
  C->SetPosition(Hareket[Y.Tip]->GetPlayLength()*((Y.ArkaUstu?12:11)*31+30*Kalk)/588.f,false);
  if(Y.Dusus>=1.68 && Once<1.68)
  C->SetWorldTransform(FTransform(FRotator(0,Y.Aci,0),Y.P,FVector(Y.Boy)),false,nullptr,ETeleportType::TeleportPhysics);
	}
	if(Y.Dusus>=Bellek.KalkSure)
	{
		Y.Kontrol->DestroyComponent();Y.Kontrol=nullptr;
		C->SetAllBodiesSimulatePhysics(false);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetAllBodiesPhysicsBlendWeight(0);Y.Dusus=-1;Y.bDusme=false;
		Y.Sinir=0;Y.Dinlen=.15;
  if(C->IsVisible() && C->GetSkeletalMeshAsset()==Tenler[Y.Tip])++Toparlandi;
  if(Bellek.OfkeSure>1.5f)Ses->Konus(&Y-Yayalar.GetData(),Y.SesNo,"sinir",Y.P);
  ++Kalkan;
		UE_LOG(LogTemp,Display,TEXT("KURYE ayakta fizik=%d gecis=%d"),FizikGordu,GecisGordu);
	}
	return true;
}

void AKuryeSokak::Dagit()
{
	FRandomStream R(8917);
	constexpr uint32 Palet[]={0x9b3d37,0x255460,0x436378,0xb8a32b,0x456958,0xdce6eb,
		0x293649,0x364b96,0x373339,0x84415a,0x7d895e,0x477d91,0x90273b,0xd1d9df,0x645479,0x185957};
	for(int I=0;I<Yayalar.Num();I++)
	{
		auto& Y=Yayalar[I];
		if(Y.Kisi.IsValid())
		{
			float W=I%6==5?242:I%6==1?66:96;
			Y.Ofset=R.FRandRange(-W,W);
			Y.P.X+=Y.Ofset;
			Y.Aci=Y.Yon*90;
			if((I%19==8 && I+1<Yayalar.Num() && Yayalar[I+1].Kisi.IsValid()) || (I%19==9 && Yayalar[I-1].Kisi.IsValid()))
			{
				Y.Tur=1;
				Y.Es=I%19==8?I+1:I-1;
				Y.Sohbet=26+I/19*9;
				if(I%19==9)
				{
					auto& A=Yayalar[I-1];
					auto& E=GetWorld()->GetSubsystem<UMassEntitySubsystem>()->GetMutableEntityManager();
					E.GetFragmentDataChecked<FMassZoneGraphLaneLocationFragment>(Y.Kisi)=
						E.GetFragmentDataChecked<FMassZoneGraphLaneLocationFragment>(A.Kisi);
					Y.Ofset=A.Ofset+(A.Ofset>0?-113:113);
					Y.P=A.P+FVector(Y.Ofset-A.Ofset,0,0);
					Y.Tip=(A.Tip+1+R.RandRange(0,2))%4;
				}
			}
		}
		// Pick against already assigned neighbours including the opposite seat.
		Y.SesNo=(Y.Tip%2)*4+(I*7+I/5+Y.Tip/2)%4;
  Y.Renk=R.RandRange(0,15);
		for(int K=0;K<16;K++)
		{
			bool Tekrar=false;
			for(int J=0;J<I;J++)
			{
				auto& A=Yayalar[J];
				if(A.Renk==Y.Renk && FVector::DistSquared2D(A.P,Y.P)<480.*480){Tekrar=true;break;}
			}
			if(!Tekrar)break;
			Y.Renk=(Y.Renk+1)%16;
		}
		const auto X=Palet[Y.Renk];
		auto C=FLinearColor::FromSRGBColor(FColor(X>>16,X>>8,X));
		const float K=R.FRandRange(.78,1.15);
		Y.Ton[0]=C.R*K;Y.Ton[1]=C.G*K;Y.Ton[2]=C.B*K;
		Y.Ton[3]=R.FRandRange(.63,1.19);
		Y.Ton[4]=R.FRandRange(.01,.79);
	}
}

bool AKuryeSokak::Cesitlilik() const
{
	TSet<int> Ton;
	float Min=250,Max=0,Sol=0,Sag=0;
	int Dost=0,Cift=0,Bank=0;
	for(const auto& Y:Yayalar)
	{
		if(Y.Tur==3 && Y.P.X>1500)++Bank;
		if(!Y.Kisi.IsValid())continue;
		if(Y.Es>=0 && Y.Tip!=Yayalar[Y.Es].Tip && Y.Renk!=Yayalar[Y.Es].Renk)++Cift;
		if(Y.Tur==4)++Dost;
		Min=FMath::Min(Min,Y.Hiz);Max=FMath::Max(Max,Y.Hiz);
		Sol=FMath::Min(Sol,Y.Ofset);Sag=FMath::Max(Sag,Y.Ofset);
		Ton.Add(Y.Renk);
	}
	UE_LOG(LogTemp,Display,TEXT("KURYE palet=%d hiz=%.1f..%.1f ofset=%.1f..%.1f sohbet=%d kopek=%d bank=%d"),Ton.Num(),Min,Max,Sol,Sag,Cift,Dost,Bank);
	return Renkli && UzakRenk && Max-Min>72 && Sag-Sol>340 && Ton.Num()==16 && Cift>=12 && Dost>=6 && Bank>=10;
}

bool AKuryeSokak::Karsilikli() const
{
	int IkiYon[6]={},N=0;
	for(int I=0;I<96;I++)
	{
		const auto& Y=Yayalar[I];
		if(!Y.Kisi.IsValid())return false;
		if(Y.Tur==0)
		{
			auto& E=GetWorld()->GetSubsystem<UMassEntitySubsystem>()->GetMutableEntityManager();
			const auto& F=E.GetFragmentDataChecked<FMassZoneGraphLaneLocationFragment>(Y.Kisi);
			if(!F.LaneHandle.IsValid() || F.LaneHandle.Index>=6)return false;
			IkiYon[F.LaneHandle.Index]|=Y.Yon>0?1:2;
			if(FMath::Abs(Y.P.Y-Y.Merkez.Y)>110)++N;
		}
	}
	for(int M:IkiYon)if(M!=3)return false;
	return N>140;
}

void AKuryeSokak::Musteri()
{
	auto Parca=[this](const FString& Ad,USceneComponent* Ust,FVector P)
	{
		auto* Mesh=LoadObject<UStaticMesh>(nullptr,*((Ad=="FreyOtur"?FString("/Game/Fab/V4/"):FString("/Game/Fab/KordonRuntime/"))+Ad+"."+Ad));
		if(!Mesh)return static_cast<UStaticMeshComponent*>(nullptr);
		auto* C=NewObject<UStaticMeshComponent>(this);
		C->SetupAttachment(Ust);
		C->SetRelativeLocation(P);
		C->SetStaticMesh(Mesh);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);
		C->SetCullDistance(2600);
		C->RegisterComponent();
		return C;
	};
	auto* Govde=Parca("FreyOtur",RootComponent,{-683,-745,11});
	if(!Govde)return;
	Yuz=Parca("FreyPortre",Govde,{.2,0,103.5});
	if(Yuz)Parca("FreySac",Yuz,FVector::ZeroVector);
}

FVector AKuryeSokak::KacisHedef() const
{
 for(const auto& Y:Yayalar)
  if(Y.Kisi.IsValid() && (Y.Tur==1 || Y.Tur==2) && Y.Dusus<0 && Y.Kacis<0 &&
   Y.P.X>1100 && Y.P.X<1550 && Y.P.Y<0 && Y.P.Y>-19000)return Y.P;
 return IlkYaya();
}
