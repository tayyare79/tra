#include "KuryeSokak.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"

UInstancedStaticMeshComponent* AKuryeSokak::V4Grup(const FString& Ad,int Mesafe)
{
 if(auto* G=Gruplar.Find(Ad))return G->Get();
 auto* C=NewObject<UInstancedStaticMeshComponent>(this);
 C->SetupAttachment(RootComponent);
 C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
 C->SetGenerateOverlapEvents(false);C->SetCanEverAffectNavigation(false);
 C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);
 const FString Dizin=Ad.StartsWith(TEXT("Bekle"))?TEXT("/Game/Genis/"):TEXT("/Game/Fab/V4/");
 C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*(Dizin+Ad+"."+Ad)));
 ensure(C->GetStaticMesh());
 C->SetCullDistances(Mesafe-500,Mesafe);
 C->RegisterComponent();Gruplar.Add(Ad,C);
 return C;
}

void AKuryeSokak::ParkKur()
{
 FRandomStream R(94127);
 for(int Y=5300;Y>-66200;Y-=R.RandRange(1050,1640))
 {
  if(Y<-22700 && !(Cayir(Y+540) && Cayir(Y-560)))continue;
  const int N=Kiyi(Y)>6300?2:1;
  for(int I=0;I<N;I++)
  {
   const double X=Y<-23500?(Kiyi(Y)+Yol(Y))*.5:I?Kiyi(Y)-2240+R.RandRange(-245,235):R.RandRange(2700,3180);
   FVector O(X,Y+R.RandRange(-260,260),9.2);
   if(X>4100 && FMath::Abs(O.Y+12900)<1800)O.X=3680;
   const float A=R.FRandRange(-39,39);
   const FTransform Yer(FRotator(0,A,0),O);
   auto Parca=[&](const FString& Ad,FVector L,float Ac=0,float Boy=1)
   {
    auto* G=V4Grup(Ad,Ad=="Ortu" || Ad=="AhSapBank"?6800:3200);
    const auto T=FTransform(FRotator(0,Ac,0),L,FVector(Boy))*Yer;
    int No=G->AddInstance(T);
    if(Ad!="AhSapBank")ParcaListesi.Add({G,No,T});
   };
   auto Kisi=[&](FVector L,float Ac,int Etkinlik,int Tip)
   {
    Otur(Yer.TransformPosition(L),Ac+A,Tip%4,R.FRand());
    auto& Yaya=Yayalar.Last();Yaya.Etkinlik=Etkinlik;
   };
   const int J=Kume++;
   const int T=R.RandRange(0,3);
   if(J%3!=1)
   {
    Parca("Ortu",{5,0,1},0,1.23);
    Parca("Sepet",{0,7,5},-12,.78);
    Parca("Servis",{29,-27,5},0,.71);
    Parca("Cay",{-41,-16,5});
    Parca("Su",{-28,-33,6},0,.92);
    Kisi({-95,4,6},R.FRandRange(-15,15),1,T);
    Kisi({98,-5,6},R.FRandRange(159,195),2+J%3,T+1);
    if(J%2==0)Kisi({-7,102,1},-91,7,T+2);
   }
   if(J%3!=2)
   {
    const double Alt=J%3==1?0:-248;
    Parca("Ortu",{0,Alt,1},0,1.27);
    Parca("Havlu",{-81,Alt-32,5},-8);
    Kisi({0,Alt-34,6},-4,5,T+3);
    if(J%3==1)Kisi({82,Alt+105,0},-140,3,T);
   }
   if(J%4==0)
   {
    const FVector B=O+FVector(0,391,0);
    Toplar.Add(B);
    for(int S:{-1,1})
    {
     Otur(B+FVector(197*S,0,0),S>0?180:0,S>0?1:0,R.FRand());
     auto& Cocuk=Yayalar.Last();Cocuk.Etkinlik=6;Cocuk.Boy=S>0?.72:.64;Cocuk.Yon=S;Cocuk.Sohbet=Toplar.Num();
    }
   }
   if(J%3==1)
   {
    Parca("AhSapBank",{0,295,0},90);
    Kisi({-3,331,0},0,0,T+2);
   }
  }
 }
 UE_LOG(LogTemp,Display,TEXT("KURYE cim kume=%d top=%d"),Kume,Toplar.Num());
}
void AKuryeSokak::TopOyna(float Dt)
{
 ParkSaat+=Dt;
 auto* G=V4Grup("Top",4200);
 for(int I=0;I<Toplar.Num();I++)
 {
  const float Faz=ParkSaat*2.05f+I+1;
  const float T=FMath::Cos(Faz);
  FTransform Tr(FRotator(360*T,0,0),Toplar[I]+FVector(T*(166+32*T),38*FMath::Sin(Faz),11+39*FMath::Abs(FMath::Sin(Faz*2))));
  if(G->GetInstanceCount()<=I)G->AddInstance(Tr);
  else G->UpdateInstanceTransform(I,Tr,false,I+1==Toplar.Num(),true);
 }
}
bool AKuryeSokak::PiknikKontrol() const
{
 int Say[8]={};
 for(const auto& Y:Yayalar)if(Y.Etkinlik && Y.P.Z>=9 && Y.P.X>2000 && Y.P.X<Kiyi(Y.P.Y)-1200)++Say[Y.Etkinlik];
 for(int J=1;J<=7;J++)if(!Say[J])return false;
 for(const TCHAR* Ad:{TEXT("Sepet"),TEXT("Ortu"),TEXT("Top"),TEXT("Havlu"),TEXT("Su"),TEXT("AhSapBank")})
 {
  const auto* G=Gruplar.Find(Ad);
  if(!G || !(*G)->GetStaticMesh() || (*G)->GetInstanceCount()<4)return false;
 }
 UE_LOG(LogTemp,Display,TEXT("KURYE cim yemek=%d cay=%d kahve=%d su=%d uzanan=%d cocuk=%d dost=%d"),Say[1],Say[2],Say[3],Say[4],Say[5],Say[6],Say[7]);
 return Kume>=25 && Say[5]>=12 && Say[6]==2*Toplar.Num();
}

void AKuryeSokak::Savur(FVector P,FVector V)
{
 for(auto& A:ParcaListesi)
 {
  const FVector L=A.Yer.GetLocation();
  if(A.Sure>=0 || FVector::DistSquared2D(L,P)>179.*179)continue;
  A.Sure=0;
  const bool Bez=A.Grup==V4Grup("Ortu") || A.Grup==V4Grup("Havlu");
  A.V=V*(Bez?.24:.54)+(L-P).GetSafeNormal2D()*(Bez?59:174);
  A.V.Z=Bez?178:284+A.No%5*24;
  ++Savrulan;
 }
}
void AKuryeSokak::PiknikFizik(float Dt)
{
 for(auto& A:ParcaListesi)
 {
  if(A.Sure<0 || A.Sure>=2)continue;
  A.Sure+=Dt;
  FVector L=A.Yer.GetLocation()+A.V*Dt;
  const bool Bez=A.Grup==V4Grup("Ortu") || A.Grup==V4Grup("Havlu");
  A.V.Z-=980*Dt;
  if(L.Z<=10)
  {
   L.Z=10;
   if(Bez || FMath::Abs(A.V.Z)<94)A.Sure=2;
   A.V.Z=FMath::Abs(A.V.Z)*.32;A.V*=.72;
  }
  auto R=A.Yer.Rotator();
  R.Yaw+=Dt*(Bez?94:253);
  R.Roll=Bez?16*FMath::Sin(PI*FMath::Min(A.Sure/.36f,1.f)):FMath::Min(87.,R.Roll+Dt*240);
  if(A.Sure>=2 && Bez)R.Roll=0;
  A.Yer.SetRotation(R.Quaternion());A.Yer.SetLocation(L);
  A.Grup->UpdateInstanceTransform(A.No,A.Yer,false,true,true);
 }
}

void AKuryeSokak::Yesillendir()
{
 FRandomStream R(32111);
 TArray<FTransform> Dizi[6];
 for(int I=0;I<6;++I)
 {
  auto* G=NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
  G->SetupAttachment(RootComponent);
  G->SetCollisionEnabled(ECollisionEnabled::NoCollision);G->SetCanEverAffectNavigation(false);
  G->SetAffectDynamicIndirectLighting(false);G->SetAffectDistanceFieldLighting(false);G->SetCastShadow(false);
  G->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Fab/V5/Ot%d.Ot%d"),I%3,I%3)));
  G->SetCullDistances(I<3?1220:470,I<3?2110:1050);
  G->RegisterComponent();Otlar.Add(G);
 }
 // Each 2 m row follows the two actual Cimen strips in kordon.py.
 for(int Y=-23400;Y<6500;Y+=200)for(int S=0;S<2;S++)
 {
  const double Sol=S?Kiyi(Y)-895:Yol(Y)+1005,Sag=S?Kiyi(Y)-562:Kiyi(Y)-1200;
  const int N=FMath::Max(1,FMath::CeilToInt((Sag-Sol)/200));
  for(int I=0;I<N;I++)
  {
   const double X=Sol+(Sag-Sol)*(I+.5)/N;
   const bool Kenar=I==0 || I==N-1;
   const bool Patika=!S && (FMath::Abs(X-Yol(Y)-1270)<115 || FMath::Abs(X-Yol(Y)-1068)<73);
   bool Dip=false;
   if(S)for(int K:{-52,-37,-21,-5,12,20,27,34,42,50,59,68,79,92,107,125,140,160,180,200,220})
    if((K%3==0 || K>60) && FMath::Abs(Y+K*100)<152 && FMath::Abs(X-Kiyi(Y)+800)<145)Dip=true;
   const int Adet=Dip?36:Patika?5:Kenar?24:R.RandRange(18,26);
   for(int J=0;J<(Adet+1)/2;++J)
   {
    const double Py=Y+R.FRandRange(-97,97);
    const double SolY=S?Kiyi(Py)-895:Yol(Py)+1005,SagY=S?Kiyi(Py)-562:Kiyi(Py)-1200;
    const double Px=FMath::Clamp(SolY+(SagY-SolY)*(I+R.FRandRange(.02,.98))/N,SolY+19,SagY-19);
    const int Tip=(J>=8?3:0)+(R.FRand()<.66?0:R.RandRange(1,2));
    const float Boy=R.FRandRange(.62,1.12)*(Patika?.48:Dip?1.39:1.);
    Dizi[Tip].Emplace(FRotator(0,R.FRandRange(-180,180),0),FVector(Px,Py,8.5),FVector(Boy*1.53,Boy*1.53,Boy*.94));
   }
  }
 }
 for(int Y=-23650;Y>-66600;Y-=200)if(Cayir(Y))
 {
  for(int X=Yol(Y)+1540;X<Kiyi(Y)-1430;X+=42)
  {
   const int Tip=(R.FRand()<.42?0:3)+(R.FRand()<.63?0:R.RandRange(1,2));
   const double B=R.FRandRange(.71,1.13);
   Dizi[Tip].Emplace(FRotator(0,R.FRandRange(0,360),0),FVector(X+R.FRandRange(-19,19),Y+R.FRandRange(-45,45),8.5),FVector(B*1.52,B*1.52,B));
  }
 }
 int Toplam=0;
 for(auto& D:Dizi)Toplam+=D.Num();
 UE_LOG(LogTemp,Display,TEXT("KURYE V6 tutam=%d"),Toplam);
 for(int I=0;I<6;++I)Otlar[I]->AddInstances(Dizi[I],false,false,false);
 for(int I=0;I<8;++I)Kanat.Add(LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Fab/V5/Marti%d.Marti%d"),I,I)));
 for(int I=0;I<27;++I)
 {
  auto* C=NewObject<UStaticMeshComponent>(this);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetCastShadow(false);
  C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);C->RegisterComponent();
  Suru.Add(C);
 }
}

bool AKuryeSokak::OtKontrol() const
{
 TSet<int> Hucre;
 int Say=0,Tum=0,DoluSay=0;
 for(auto* G:Otlar)
 {
  if(!G->GetStaticMesh() || G->GetInstanceCount()<50)return false;
  for(int J=0;J<G->GetInstanceCount();++J)
  {
   FTransform T;G->GetInstanceTransform(J,T);const FVector P=T.GetLocation();
   if(P.Y<-23500)continue;
   const int Y=FMath::FloorToInt((P.Y+23500)/200)*200-23400;
   const bool S=P.X>Kiyi(P.Y)-1000;
   const double Sol=S?Kiyi(P.Y)-895:Yol(P.Y)+1005,Sag=S?Kiyi(P.Y)-562:Kiyi(P.Y)-1200;
   if(P.X<Sol || P.X>Sag)continue;
   const int N=S?2:FMath::CeilToInt((Kiyi(Y)-Yol(Y)-2205)/200);
   Hucre.Add(Y*100+int(S)*50+int(N*(P.X-Sol)/(Sag-Sol)));++Say;
  }
 }
 for(int Y=-23400;Y<6500;Y+=200)for(int S=0;S<2;S++)
 {
  int N=S?2:FMath::CeilToInt((Kiyi(Y)-Yol(Y)-2205)/200);
  for(int I=0;I<N;++I){++Tum;if(Hucre.Contains(Y*100+50*S+I))++DoluSay;}
 }
 UE_LOG(LogTemp,Display,TEXT("KURYE OT ornek=%d dolu=%d hucre=%d kapsam=%.2f"),Say,DoluSay,Tum,100.*DoluSay/Tum);
 return DoluSay>=Tum*.99 && Say>10000;
}
void AKuryeSokak::Kuslar(float Dt)
{
 for(int I=0;I<Suru.Num();I++)
 {
  double A=ParkSaat*(.22+.02*(I%4))+I*2;
  double Y=2600-(I/3)*7400+2300*FMath::Sin(A);
  auto* C=Suru[I];
  C->SetStaticMesh(Kanat[(int(ParkSaat*14)+I)%8]);
  C->SetWorldLocationAndRotation({Kiyi(Y)+386+1400*FMath::Cos(A),Y,810+(I%12)*49+81*FMath::Sin(3*A)},FRotator(4,90+FMath::RadiansToDegrees(A),11));
 }
}
