#include "Anit.h"
#include "KuryeSokak.h"
#include "KuryeMotor.h"
#include "KuryeGameMode.h"
#include "KuryeSes.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"

void AKuryeSokak::KapsulGuncelle(FYaya& Y,int Id,AKuryeMotor* M)
{
 const FVector P=M->GetActorLocation();
 // A transient overlap probe can have a capsule before it has AI state.
 // Its collision and protection rules are the same as any other pedestrian.
 if((Zihin.IsValidIndex(Id) && !Zihin[Id].Disarda) || Y.Dusus>=0 || Y.Etkinlik==6 || FVector::DistSquared2D(Y.P,P)>760.*760)
 {
  if(Y.Kapsul){Temaslar.Remove(Y.Kapsul);Y.Kapsul->DestroyComponent();Y.Kapsul=nullptr;}
  return;
 }
 const bool Oturuyor=Y.Tur==3 && Y.Kacis<0 && Y.Sinir<0 && !Y.Eve;
 const float R=Oturuyor?(Y.Etkinlik==5?49:38):30*Y.Boy;
 const float H=Oturuyor?53:84*Y.Boy;
 if(!Y.Kapsul)
 {
  auto* C=Y.Kapsul=NewObject<UCapsuleComponent>(this);
  C->ComponentTags.Add("Yaya");
  C->SetCanEverAffectNavigation(false);C->SetGenerateOverlapEvents(false);
  C->SetCollisionResponseToAllChannels(ECR_Ignore);
  C->SetCollisionResponseToChannel(ECC_GameTraceChannel1,ECR_Block);
  C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
  C->InitCapsuleSize(R,H);
  C->RegisterComponent();Temaslar.Add(C,Id);
 }
 // A pedestrian stepping toward a stationary bike must also respect its footprint.
 const FVector U=M->GetActorForwardVector();
 const FVector Q=FMath::ClosestPointOnSegment(Y.P,P-U*63,P+U*63);
 FVector D=Y.P-Q;
 if(!Oturuyor && D.Size2D()<R+38.5)
 {
  const FVector N=D.Size2D()<.1?M->GetActorRightVector():D.GetSafeNormal2D();
  const FVector Q2=Y.P+N*FMath::Min(16.,R+38.6-D.Size2D());
  if(Acik(Q2,Y.Kisi.IsValid()) && Alan(Id,Q2,0)>46)Y.P=Q2;
 }
 Anit::Disari(Y.P,90);
 Y.Kapsul->SetCapsuleSize(R,H,false);
 Y.Kapsul->SetWorldLocation(Y.P+FVector(0,0,H));
}

bool AKuryeSokak::YayaTemas(UPrimitiveComponent* C,FVector P,FVector Eksen,FVector N,float Hiz,float& Itki)
{
 const int* Index=Temaslar.Find(C);
 if(!Index)return false;
 auto& Y=Yayalar[*Index];
 // Include the distance a falling pedestrian can travel before getting up.
 if(Y.Dusus>=0 || Hiz<105 || Anit::Yakin(Y.P,640) || Anit::Yakin(P,330))return false;
 const bool Piknik=Y.Etkinlik>0;
 const float Kutle=72*Y.Boy;
 const FVector Q=FMath::ClosestPointOnSegment(Y.P,P-Eksen*63,P+Eksen*63);
 const double Aciklik=FVector::Dist2D(Q,C->GetComponentLocation())-38-Y.Kapsul->GetScaledCapsuleRadius();
 EnDerin=FMath::Max(EnDerin,float(-Aciklik));Aralik=FMath::Min(Aralik,float(FMath::Abs(Aciklik)));
 // Equal and opposite impulse, followed by tyre braking in the motor.
 Itki=FMath::Min(466.f*Kutle,1.08f*Hiz*255.f*Kutle/(255.f+Kutle));
 Y.V=-N*(Itki/Kutle);Y.V.Z=FMath::Min(171.f,Hiz*.19f);
 auto& A=Zihin[*Index];
 const bool Tekrar=SokakSaat-A.SonTemas<30;
 A.SonTemas=SokakSaat;A.Hatirla=SokakSaat+38;
 A.Durdu=0;A.DonusMesafesi=1.e6f;A.BakSon=-1;A.SesAni=-1;
 // Use impact speed along the contact normal, not the speedometer.
 const bool Hafif=Hiz<278;
 A.KalkSure=Hafif?2.27f:(Hiz<700?2.64f:2.86f)+.08f*A.Mizac;
 A.OfkeSure=(Hafif?.82f:2.1f)+.37f*A.Mizac+(Tekrar?1.55f:0.f);
 // Repeated contact or a severe impact on a seated picnic group.
 A.Saldir=(A.Mizac==1 && Tekrar && Hiz>430) || (Piknik && Hiz>700);
 if(A.Saldir)A.OfkeSure=5.7f;
 if(Y.Sinir<0 && !Y.Eve && (Y.Kacis<0 || Y.Tur!=3))
 {
  Y.DonusYeri=Y.P;Y.DonusAci=Y.Tur==3?A.Oturma:Y.Aci;
 }
 Taniklar(*Index,Y.P);
 if(Y.Tur==3)++OturanDustu;
 Y.Dusus=0;Y.Kacis=-1;Y.Sinir=-1;Y.Eve=false;Y.Yumruk=-1;Y.Dinlen=1.5;
 Y.Kapsul->SetCollisionEnabled(ECollisionEnabled::NoCollision);
 SonId=*Index;++Temas;++Dusen;
 Ses->Efekt("carpma_insan",Y.P,.87,.12);
 Ses->Konus(*Index,Y.SesNo,Piknik?"piknik":"carpma",Y.P);
 if(Piknik)Savur(Y.P,Y.V);
 UE_LOG(LogTemp,Display,TEXT("KURYE TEMAS id=%d oturan=%d aciklik_cm=%.4f hiz=%.1f itki=%.1f"),*Index,Y.Tur==3,Aciklik,Hiz,Itki);
 return true;
}

bool AKuryeSokak::Tepki(FYaya& Y,int Id,float Dt,FVector P,AKuryeMotor* Motor)
{
 if(Y.Sinir>=0 && (Anit::Yakin(P,420) || Anit::Yakin(Y.P,420)))
 {
  Y.Sinir=Y.Yumruk=-1;Y.Eve=true;Y.Dinlen=2;
 }
 if(Y.Sinir<0 && !Y.Eve)return false;
 const double D=FVector::Dist2D(Y.P,P);
 auto* GM=GetWorld()->GetAuthGameMode<AKuryeGameMode>();
 Y.Saat+=Dt;
 if(Y.Sinir>=0)
 {
  Y.Sinir+=Dt;
  auto& A=Zihin[Id];
  if(Motor->GetSpeedKmh()<1.5 && D>175)A.Durdu+=Dt;
  else A.Durdu=0;
  if(A.Durdu>.7 && !Y.Etkinlik)A.Saldir=false;
  if(Y.Sinir>A.OfkeSure || D>1100 || GM->Kaza>=0 || (A.Durdu>1.25 && !A.Saldir))
  {
   Y.Sinir=Y.Yumruk=-1;Y.Eve=true;Y.Dinlen=2;
  }
 }
 const FVector Yon=Motor->GetActorForwardVector();
 const FVector Hedef=Y.Eve?Y.DonusYeri:FMath::ClosestPointOnSegment(Y.P,P-Yon*54,P+Yon*54);
 const double Uzak=FVector::Dist2D(Y.P,Hedef);
 Y.Aci=FMath::FixedTurn(Y.Aci,(Hedef-Y.P).Rotation().Yaw,Dt*350);
 if(Y.Eve && Uzak<8)
 {
  Zihin[Id].DonusMesafesi=1.e6f;
  Y.Eve=false;Y.P=Y.DonusYeri;Y.Aci=Y.DonusAci;
  if(Y.Esya)Y.Esya->SetVisibility(true);
  return true;
 }
 if(!Y.Eve && !Zihin[Id].Saldir && Y.Yumruk<0)return true;
 if(Y.Yumruk>=0)
 {
  const float Once=Y.Yumruk;
  Y.Yumruk+=Dt;
  if(Once<.43 && Y.Yumruk>=.43 && Uzak<111 && D<167 && GM->Kaza<0)
  {
   Ses->Efekt("vurma",P,.82);
   GM->Hasar(13);Motor->Sars(.61);++Vurdu;
   UE_LOG(LogTemp,Display,TEXT("KURYE VUR id=%d mesafe=%.1f"),Id,Uzak);
  }
  if(Y.Yumruk>1.02){Y.Yumruk=-1;Y.Dinlen=.84;}
 }
 else if(Y.Eve || (Y.Sinir>.54 && Uzak>85))
 {
  Y.P=AdimAt(Id,Hedef,Dt,Y.Eve?139:199,false);
  if(Y.Eve)
  {
   // Do not walk forever into a blocked seat or the stationary courier.
   auto& A=Zihin[Id];
   // A step forward after a step back is not progress past a chair.
   const float Kalan=FVector::Dist2D(Y.P,Hedef);
   if(Kalan<A.DonusMesafesi-12 && D>=145){A.DonusMesafesi=Kalan;A.Durdu=0;}
   else A.Durdu+=Dt;
   if(A.Durdu>2.4f)
   {
    Y.Eve=false;A.Durdu=0;A.DonusMesafesi=1.e6f;
    if(Y.Tur==3){Y.Tur=1;if(Y.Esya){Y.Esya->DestroyComponent();Y.Esya=nullptr;}}
   }
  }
  Y.P.Z=bKordon?Zemin(Y.P):0;
  Y.Evre=FMath::Frac(Y.Evre+Dt*(Y.Eve?1.1:1.55));
  if(!Y.Eve && FVector::Dist2D(Y.P,Hedef)<Uzak)++Yaklasti;
 }
 else if(Y.Sinir>.78 && (Y.Dinlen-=Dt)<=0)
 {
  Y.Yumruk=0;Zihin[Id].Saldir=false;
  Ses->Konus(Id,Y.SesNo,"vurma",Y.P);
 }
 return true;
}

FVector AKuryeSokak::PiknikHedef() const
{
 for(auto& Y:Yayalar)if(Y.Etkinlik==1)return Y.Merkez;
 return {};
}
FVector AKuryeSokak::TepkiHedef() const
{
 return SonId>=0?Yayalar[SonId].P:PiknikHedef();
}
FVector AKuryeSokak::DostHedef() const
{
 for(auto& Y:Yayalar)if(Y.Tur==4 && Y.Yon<0 && Y.Kacis<0 && Y.P.X>2000 && Y.P.Y<2600)return Y.P;
 for(auto& Y:Yayalar)if(Y.Tur==4 && Y.Kacis<0 && Y.P.X>1100 && Y.P.X<1900)return Y.P;
 for(auto& Y:Yayalar)if(Y.Tur==4)return Y.P;
 return {};
}

void AKuryeSokak::Canlilar(FYaya& Y,FVector P,float Dt,AKuryeMotor* Motor)
{
 const bool Cocuk=Y.Etkinlik==6;
 const bool Oturuyor=Y.Etkinlik==7 && Y.Kacis<0 && Y.Dusus<0 && Y.Sinir<0 && !Y.Eve;
 const double D=FVector::Dist2D(Y.P,P);
 if(D>(Cocuk?5100:3400))
 {
  if(Y.Dost){Y.Dost->DestroyComponent();Y.Dost=nullptr;Y.DostKlip=-1;}
  return;
 }
 if(!Y.Dost)
 {
  auto* C=Y.Dost=NewObject<USkeletalMeshComponent>(this);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  C->SetGenerateOverlapEvents(false);C->SetCanEverAffectNavigation(false);
  C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);
  C->RegisterComponent();
 }
 auto* C=Y.Dost;
 FVector L=Y.P;
 double Yon=Y.Aci;
 if(!Cocuk)
 {
  const int Id=int(&Y-Yayalar.GetData());
  const double Bak=Zihin[Id].GorunenAci;
  const bool Yeni=Y.DostKlip<0;
  const FVector Son=C->GetComponentLocation();
  // Move on an arc about the handler. A chord between two safe targets
  // could cut through a stride when the handler turns after a sprint.
  const double Hedef=Bak+(Oturuyor?90.:-83.);
  const double Eski=Yeni?Hedef:(Son-Y.P).Rotation().Yaw;
  const double Pay=158.;
  const double Sinir=Yeni?180.:Dt*128.;
  double En=1e10;
  for(int S:{0,1,-1,2,-2,3,-3,4,-4,5,-5,6})
  {
   const double Ac=Hedef+S*30.;
   const FVector U=FRotator(0,Ac,0).Vector();
   const FVector Q=Y.P+U*Pay;
   const double Sec=FMath::FixedTurn(Eski,Ac,Sinir);
   const FVector Ara=Y.P+FRotator(0,Sec,0).Vector()*Pay;
   double Puan=FMath::Abs(S)*16+FMath::Abs(FMath::FindDeltaAngleDegrees(Eski,Ac))*.33;
   if(!Acik(Q,true) || !GecitBos(Q,Id))Puan+=360;
   if(!Acik(Ara,true) || !GecitBos(Ara,Id))Puan+=500;
   Puan+=FMath::Max(0.,126-Alan(Id,Q,.20))*6+FMath::Max(0.,112-Alan(Id,Ara,0))*9;
   if(FVector::Dist2D(Q,FMath::ClosestPointOnSegment(Q,MotorArka,MotorOn))<120)Puan+=315;
   if(Puan<En){En=Puan;L=Ara;}
  }
  const double Aci=Yeni || FVector::DistSquared2D(L,Son)<1.?Bak:(L-Son).Rotation().Yaw;
  Yon=Yeni?Bak:FMath::FixedTurn(C->GetComponentRotation().Yaw+90.,Aci,Dt*252.);
  L.Z=Zemin(L);
  Y.Havla-=Dt;
  if(Y.Havla<=0 && D<610 && Motor->GetSpeedKmh()>7)
  {
   Ses->Efekt("kopek_havlama",L,.52,3.6);Y.Havla=8;
  }
 }
 else if(D<825)Ses->Efekt("cocuk_gulme",L,.27,12);
 const float Hiz=FVector::Dist2D(L,C->GetComponentLocation())/FMath::Max(.001f,Dt);
 const int Klip=Cocuk?4+Y.Tip:Oturuyor?3:Hiz>188?1:Hiz<14?2:0;
 if(Y.DostKlip!=Klip)
 {
  C->SetSkeletalMeshAsset(DostModel[Klip]);
  C->PlayAnimation(DostPoz[Klip],true);
  Y.DostKlip=Klip;
 }
 if(Klip==0 && Hiz>50 && C->IsPlaying() && C->GetPosition()>.03)++KopekAdim;
 C->SetPlayRate(Klip<2?FMath::Clamp(Hiz/(Klip==0?122.f:337.f),.68f,1.55f):1.f);
 if(Cocuk)C->SetPosition(FMath::Frac((ParkSaat*2.05f+Y.Sohbet)/(2*PI)+(Y.Yon<0?.5:0))*DostPoz[Klip]->GetPlayLength(),false);
 C->SetWorldTransform(FTransform(FRotator(0,Yon-90,0),L,FVector(Cocuk?(Y.Tip?.91:.84):1.03)));
}
bool AKuryeSokak::CocukKontrol() const
{
 int Maske=0;
 for(auto& Y:Yayalar)if(Y.Etkinlik==6 && Y.Dost && Y.Dost->GetSkeletalMeshAsset()==DostModel[4+Y.Tip] && !Y.Ten)Maske|=1<<Y.Tip;
 return Maske==3;
}

FVector AKuryeSokak::DostKamera(FVector& Hedef) const
{
 for(auto& Y:Yayalar)if(Y.Tur==4 && Y.Dost && Y.DostKlip==0 && Y.Yon<0 && Y.P.X>2000)
 {
  const FVector D=Y.Dost->GetComponentLocation();
  const FVector U=FRotator(0,Y.Aci,0).Vector();
  const FVector S(-U.Y,U.X,0);
  Hedef=D+FVector(0,0,69)-S*26-U*8;
  return D+S*257+U*97+FVector(0,0,88);
 }
 Hedef=DostHedef();return Hedef+FVector(240,100,120);
}
