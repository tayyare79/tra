#include "KuryeSokak.h"
#include "KuryeMotor.h"
#include "GenisTablo.h"
#include "SemtTen.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMesh.h"

namespace Gun
{
#include "Esnaf.inl"
#include "Gunluk.inl"
using Izmir::Veri::P;
using Izmir::Veri::Yon;
using Izmir::Veri::Sag;

// Closed turns at the ends of a two-way cycle path. Distances in centimetres.
FVector Pedal(double S,double Bas,double Son)
{
 const double L=Son-Bas,R=89,B=UE_PI*R;
 S=FMath::Fmod(S,2*(L+B));
 double X=0,Y=0;
 if(S<L){X=R;Y=Bas+S;}
 else if(S<L+B){double T=(S-L)/R;X=R*FMath::Cos(T);Y=Son+R*FMath::Sin(T);}
 else if(S<2*L+B){X=-R;Y=Son-(S-L-B);}
 else {double T=(S-2*L-B)/R;X=-R*FMath::Cos(T);Y=Bas-R*FMath::Sin(T);}
 return FVector(AKuryeSokak::Kiyi(Y)-1047+X,Y,9.5);
}
}

void AKuryeSokak::GunKur()
{
 using namespace Gun;
 Vakit=FParse::Param(FCommandLine::Get(),TEXT("T38Gece"))?2:FParse::Param(FCommandLine::Get(),TEXT("T38Aksam"))?1:0;
 EsikRenk=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/EsikTen.EsikTen"));
 for(FString N:{"Gevrek","Bavul0","Bavul1","Bavul2","Olta","Kova","SehirBisikleti","Aynakol","OtoKapi0","OtoKapi1","OtoKapi2","OtoKapi3"})
 {
  auto* Model=LoadObject<UStaticMesh>(nullptr,*("/Game/Genis/"+N+"."+N));
  ensure(Model);GunEsya.Add(N,Model);
 }
 FRandomStream R(40821);
 Zihin.SetNum(Yayalar.Num());
 for(int I=0;I<Yayalar.Num();++I)
 {
  auto& Y=Yayalar[I];auto& A=Zihin[I];
  if(Y.GecitNo>=0 || Y.Kavsak>=0)continue;
  if(Y.SokakNo>=0)
  {
   A.Serbest=Izmir::Veri::Yuruyus[Y.SokakNo][4]!=0;
   A.Sure=R.FRandRange(1.8,16.);
   if(Vakit==2)A.Izinli=R.FRand()<(A.Serbest?.64:.43);
  }
  if(Y.Kisi.IsValid() && Vakit==2 && I>2 && I%19!=8 && I%19!=9)A.Izinli=I%5<2;
  if(Y.Tur==3 && !Y.Etkinlik)
  {
   if(Y.P.X<0)
   {
    A.Rol=EGun::Masa;A.Parca=I%3;
    if(Y.P.Y>300 || Y.P.Y< -910)A.Izinli=R.FRand()<(Vakit==1?.81:Vakit==2?.31:.49);
   }
   else
   {
    A.Rol=EGun::Bank;Y.P.Z=Zemin(Y.P);
    const int B=FMath::RoundToInt(Y.P.Y-27);
    A.Izinli=B!=3000 && B!=-5500 && B!=-12300 && B!=-14000 && (Vakit!=2 || I%3==0);
   }
  }
  if(Vakit==2 && Y.Etkinlik)A.Izinli=false;
 }
 auto Kisi=[&](EGun Is,FVector Bas,FVector Son,double Aci=0,int Parca=0)->int
 {
  const bool Sandalye=Is==EGun::Masa || Is==EGun::Bank;
  const int Id=Yayalar.Num();
  auto& Y=Yayalar.Add_GetRef(FYaya{Bas,FVector::ZeroVector,1,R.FRandRange(93,149),R.FRand(),R.FRandRange(.92,1.035),-1,R.RandRange(0,3)});
  auto& A=Zihin.AddDefaulted_GetRef();
  A.Rol=Is;A.Bas=Bas;A.Son=Son;A.Eksen=Yon(Aci);A.Parca=Parca;
  A.Sure=R.FRandRange(0,2);A.Donus=Aci;
  Y.Tur=Sandalye?3:0;Y.Aci=Aci;Y.Merkez=Y.P;Y.Saat=R.FRandRange(0,6);
  if(Sandalye || Is==EGun::Bisiklet)Y.Boy=1;
  return Id;
 };
 // Seven barriers on the physical pier. Leave the space between them
 // for the queue and reserve the approach separately from the coast path.
 for(int Y=-12300;Y>=-13500;Y-=200)Engel("Turnike",7010,Y,63,10.5,170);
 int T=0;
 for(auto& E:Esya)
 {
  const int K=E[3];
  const double En[]={44,26,33,100,62,49,69,54,54,44,44};
  const double Boy[]={96,38,32,35,35,19,44,198,198,96,96};
  const double Aci=E[2]*.01;
  YayaEngeli("Donati",E[0],E[1],En[K],Boy[K],Aci);
  if(K==7 || K==8)
  {
   if(Vakit!=2 && T++%2==0)Kisi(EGun::Bank,P(E,E[4])+Sag(Yon(Aci))*45,P(E),Aci);
   continue;
  }
  if(K!=0 && K!=9 && K!=10)continue;
  ++T;
  if(T%10>=(Vakit==2?5:Vakit==1?10:9))continue;
  const FVector Q=P(E,E[4]),V=Sag(Yon(Aci));
  int Once=-1;
  for(int S:{1,-1})
  {
   if(S<0 && T%7==0)continue;
   int I=Kisi(EGun::Masa,Q+V*(S*68),Q,Aci-S*90,(T+(S>0))%3);
   if(Once>=0 && Yayalar[Once].Tip==Yayalar[I].Tip)Yayalar[I].Tip=(Yayalar[I].Tip+1)%4;
   Once=I;
  }
 }
 for(auto& G:Gunluk)
 {
  const EGun Is=EGun(G[0]);
  if(Vakit==2 && ((Is==EGun::Bufeci && G[6]==15) || R.FRand()>.53))continue;
  const bool Yolcu=Is==EGun::Bavul || Is==EGun::Araba;
  FVector Bas=P(G+1,Yolcu?14:18),Son=P(G+3,Yolcu?14:18);
  double Ac=G[5]*.01;
  if(Is==EGun::Grup)
  {
   FVector V=Sag((Son-Bas).GetSafeNormal2D())*52;
   int J=Kisi(Is,Bas-V,Son-V,Ac),I=Kisi(Is,Bas+V,Son+V,Ac);
   Zihin[I].Arkadas=J;Zihin[J].Arkadas=I;
   Yayalar[I].Tip=(Yayalar[J].Tip+1)%4;
   Yayalar[J].Hiz=Yayalar[I].Hiz=R.FRandRange(93,128);
   const double S=R.FRandRange(.03,.91);
   for(int L:{J,I})Yayalar[L].P=FMath::Lerp(Zihin[L].Bas,Zihin[L].Son,S);
   continue;
  }
  int I=Kisi(Is,Bas,Son,Ac,G[6]);
  auto& Y=Yayalar[I];
  if(Is==EGun::Bufeci){Y.P=Son;Y.Tur=1;}
  else
  {
   Y.Aci=(Son-Bas).Rotation().Yaw;
   if(Is==EGun::Bavul){Y.P=FMath::Lerp(Bas,Son,R.FRand());Y.Hiz=R.FRandRange(100,137);}
   else {Y.Tur=1;Zihin[I].Durak=R.FRandRange(.1,Is==EGun::Araba?4.8:3.8);}
  }
 }
 for(int Y:{4700,1300,-2100,-7200,-8900,-10600,-15700,-20800})
 {
  // Inland row in kordon.py. The seafront row is already seated above.
  if(Vakit!=2 || Y==1300)Kisi(EGun::Bank,{1750,Y+29.,9},{1750,Y+29.,9});
 }
 for(int Y:{2640,-3520,-8820,-15480,-21100})
 {
  if(Vakit==2 && Y!=-3520)continue;
  const FVector B(Kiyi(Y)-87,Y,12);
  Kisi(EGun::Olta,B,B);
  YayaEngeli("Kova",B.X,B.Y+68,27,21,0);
 }
 if(Vakit!=2)
 {
  for(FVector Q:{FVector(5380,-5020,9),FVector(-28070,-13510,14)})
  {
   double Ac=Q.X>0?0.: -10.;
   FVector B=Q-Yon(Ac)*78;
   Kisi(EGun::Gevrek,B,B,Ac);
   YayaEngeli("Gevrek",Q.X,Q.Y,43,86,Ac);
   Engel("Tezgah",Q.X,Q.Y,35,69,140,Ac);
  }
 }
 for(int J=0;J<(Vakit==1?10:Vakit==2?2:6);J++)
 {
  double Bas=J%2?-21800:-10300,Son=J%2?-15500:4920;
  double O=J%3==0?175:325;
  double V=R.FRandRange(Bas,Son);
  FVector B(Kiyi(V)-O,V,12);
  int I=Kisi(EGun::Kosu,B,{O,Son,12});
  Zihin[I].Bas.Y=Bas;Yayalar[I].Hiz=R.FRandRange(213,283);
 }
 for(int J=0;J<(Vakit==2?1:4);++J)
 {
  double Bas=J==3?-22000:-10300,Son=J==3?-15500:4930,S=J*7630.+4210;
  int I=Kisi(EGun::Bisiklet,Pedal(S,Bas,Son),{0,Son,9.5});
  Zihin[I].Bas.Y=Bas;Zihin[I].Sure=S;Yayalar[I].Hiz=R.FRandRange(281,394);
 }
 // The evening walk fills the shore well before the cafes empty.
 // Use the two promenades outside the grass and keep clear of the pier.
 if(Vakit==1)
 {
  for(int J=0;J<26;++J)
  {
   double Orta=4200-J*984;
   if(FMath::Abs(Orta+12900)<2440)continue;
   auto Hat=[&](double y){return FVector(J%2?Kiyi(y)-298:Yol(y)+1270.,y,12);};
   FVector B=Hat(Orta-1050),E=Hat(Orta+1050);
   if(J%4<2)Swap(B,E);
   FVector V=Sag((E-B).GetSafeNormal2D())*49;
   int A=Kisi(EGun::Grup,B-V,E-V),I=Kisi(EGun::Grup,B+V,E+V);
   Zihin[I].Arkadas=A;Zihin[A].Arkadas=I;
   Yayalar[I].Tip=(Yayalar[A].Tip+1)%4;
   const double S=R.FRandRange(.21,.79),H=R.FRandRange(89,125);
   for(int L:{A,I})
   {
    auto& Y=Yayalar[L];Y.Hiz=H;Y.Aci=(E-B).Rotation().Yaw;
    Y.P=FMath::Lerp(Zihin[L].Bas,Zihin[L].Son,S);Y.P.Z=Zemin(Y.P);
   }
  }
 }
 UE_LOG(LogTemp,Display,TEXT("F4 gun saat=%d kisi=%d"),Vakit,Yayalar.Num());
}

bool AKuryeSokak::GunAdimi(FYaya& Y,int Id,float Dt,FVector P)
{
 using namespace Gun;
 auto& A=Zihin[Id];
 EGun Is=A.Rol;
 const FVector N=A.Eksen;
 auto Bak=[&](FVector D){Y.Aci=FMath::FixedTurn(Y.Aci,D.Rotation().Yaw,Dt*184);};
 if(Is==EGun::Gevrek || Is==EGun::Olta || Is==EGun::Bufeci)
 {
  Y.Tur=1;
  FVector H=Is==EGun::Gevrek?A.Bas:A.Son;
  if(Is==EGun::Bufeci)H+=Sag(N)*(24*FMath::Sin(Y.Saat*.83));
  if(FVector::DistSquared2D(H,Y.P)>28*28 && FVector::DistSquared2D(H,P)>134*134)
  {
   Y.P=AdimAt(Id,H,Dt,92,false);Y.Tur=0;
  }
  Bak(N);return true;
 }
 if(Is==EGun::Bisiklet)
 {
  double Bas=A.Bas.Y,Son=A.Son.Y;
  FVector H=Pedal(A.Sure+36,Bas,Son),Yon0=(H-Y.P).GetSafeNormal2D();
  double Hedef=Y.Hiz;
  if(Alan(Id,Y.P+Yon0*139,.27)<110 || FVector::Dist2D(P,Y.P+Yon0*135)<146)Hedef=52;
  if(Alan(Id,Y.P+Yon0*93,.14)<75 || FVector::Dist2D(P,Y.P+Yon0*96)<114)Hedef=0;
  A.AdimHizi=FMath::FInterpConstantTo(A.AdimHizi,float(Hedef),Dt,Hedef>105?146:574);
  double S=A.Sure+A.AdimHizi*Dt;
  const FVector Q=Pedal(S,Bas,Son);
  if(Alan(Id,Q,0)>78 && Alan(Id,Q+Yon0*82,0)>57 && Acik(Q,true))
  {
   A.Ayak+=FVector::Dist2D(Q,Y.P)*.018;
   Y.P=Q;A.Sure=S;
  }
  else A.AdimHizi=0;
  Bak(Pedal(A.Sure+36,Bas,Son)-Pedal(A.Sure-36,Bas,Son));
  Y.Tur=A.AdimHizi<16?1:0;return true;
 }
 if(Is==EGun::Kosu)
 {
  if(Y.P.Y>A.Son.Y)Y.Yon=-1;
  if(Y.P.Y<A.Bas.Y)Y.Yon=1;
  const double B=Y.P.Y+Y.Yon*141;
  Y.Tur=0;Y.P=AdimAt(Id,{Kiyi(B)-A.Son.X,B,12},Dt,Y.Hiz,false);
  return true;
 }
 if(Is==EGun::Grup || Is==EGun::Bavul)
 {
  const FVector H=Y.Yon>0?A.Son:A.Bas;
  if(A.Durak>0)
  {
   A.Durak-=Dt;Y.Tur=1;
   if(A.Arkadas>=0)
   {
    auto& D=Yayalar[A.Arkadas];
    Bak(D.P-Y.P);
    if(Y.Yon!=D.Yon && A.Durak<=0)
    {
     D.Yon=Y.Yon;
     Zihin[A.Arkadas].Durak=.27f;
    }
   }
   return true;
  }
  double Hiz=Y.Hiz;
  if(A.Arkadas>=0)
  {
   auto& D=Yayalar[A.Arkadas];
   const double Pay=(D.P-Y.P)|(A.Son-A.Bas).GetSafeNormal2D();
   if(Y.Yon==D.Yon)
   {
    Hiz*=FMath::Clamp(1.+Y.Yon*Pay/146.,.2,1.37);
    if(Y.Yon*Pay< -178 && Zihin[A.Arkadas].Engelli<1.1 && D.Kacis<0)
    {
     Y.Tur=1;Bak(D.P-Y.P);return true;
    }
   }
  }
  Y.Tur=0;
  Y.P=AdimAt(Id,H,Dt,Hiz,false);
  if(FVector::Dist2D(Y.P,H)<49 || A.Engelli>1.35)
  {
   Y.Yon*=-1;A.Durak=Is==EGun::Grup?1.56f:2.4f+.72f*(Id%6);
   A.Engelli=0;
  }
  return true;
 }
 // Window, shop and car have real endpoints. A door opens before the
 // passenger bends down. Keep the slot unoccupied while the person is inside.
 const bool Oto=Is==EGun::Araba,Esik=Is==EGun::Dukkan;
 A.Sure+=Dt;
 const double Mesafe=FVector::Dist2D(Y.P,A.Son);
 if(A.Durak>0){A.Durak-=Dt;Y.Tur=1;return true;}
 if(A.Asama==1)
 {
  Y.Tur=1;Bak(Oto?-Sag(N)*FMath::Sign(A.Parca):-N);
  if(!Esik && !Oto)
  {
   if(A.Sure>3.1+.73*(Id%5)){A.Asama=3;A.Sure=0;}
  }
  else
  {
   A.Oran=1-FMath::SmoothStep(Oto?.81f:.13f,Oto?1.61f:.85f,A.Sure);
   if(A.Oran<.01f){A.Disarda=false;A.Asama=2;A.Sure=0;}
  }
  return true;
 }
 if(A.Asama==2)
 {
  if(A.Sure<(Oto?4.7:3.2)+(Id%7)*.65 || Alan(Id,A.Son,0)<85 || FVector::Dist2D(P,A.Son)<144)return true;
  Y.P=A.Son;Y.Aci=Oto?A.Donus:N.Rotation().Yaw;
  A.Disarda=true;A.Sure=0;A.Asama=3;
 }
 if(A.Asama==3 && (Oto || Esik))
 {
  A.Oran=FMath::SmoothStep(Oto?.55f:0.f,Oto?1.34f:.7f,A.Sure);
  if(A.Sure<(Oto?1.86:.72)){Y.Tur=1;return true;}
 }
 bool Git=A.Asama==0;
 FVector H=Git?A.Son:A.Bas;
 if(Esik && Mesafe>110 && Git)H+=N*60;
 Y.Tur=0;Y.P=AdimAt(Id,H,Dt,Mesafe<120?87:Y.Hiz,false);
 if(FVector::Dist2D(Y.P,Git?A.Son:A.Bas)<15)
 {
  A.Asama=Git?1:0;A.Sure=0;Y.Tur=1;
  if(!Git)A.Durak=1.36+.19*(Id%9);
 }
 else if(A.Engelli>1.5)
 {
  A.Asama=Git?3:0;A.Sure=3;A.Engelli=0;A.Durak=.52f;
 }
 return true;
}

void AKuryeSokak::HavuzBirak(FYaya& Y)
{
 if(!Y.Ten)return;
 Y.Ten->SetVisibility(false);Y.Ten->SetComponentTickEnabled(false);
 BosTen[Y.Tip].Add(Y.Ten);Y.Ten=nullptr;
 if(Y.Esya){Y.Esya->DestroyComponent();Y.Esya=nullptr;}
}

void AKuryeSokak::GunPoz(FYaya& Y,FKarar& A,int Id,float Dt)
{
 auto* C=CastChecked<USemtTen>(Y.Ten);
 const bool Serbest=Y.Kacis<0 && Y.Sinir<0 && Y.Dusus<0 && !Y.Eve;
 const bool Bakiyor=A.BakBasla<=SokakSaat && SokakSaat<A.BakSon;
 const float Saat=SokakSaat+Id*.73f;
 const float Sal=FMath::Sin(Saat*(.91+.06*(Id%5)));
 float Yan=10*Sal+4*FMath::Sin(Saat*1.62),Asagi=3*Sal;
 bool Goruyor=false;
 if(Bakiyor){Goruyor=true;Yan=FMath::FindDeltaAngleDegrees(double(Y.Aci),(A.Bak-Y.P).Rotation().Yaw);}
 else if(A.Arkadas>=0 && Sal>.42)
 {
  Yan=FMath::FindDeltaAngleDegrees(double(Y.Aci),(Yayalar[A.Arkadas].P-Y.P).Rotation().Yaw)*.48;
 }
 else if(A.Rol==EGun::Vitrin && A.Asama==1){Yan=19*Sal;Asagi=9*FMath::Cos(Saat*1.2)-9;}
 else if(Y.GecitNo>=0 || Y.Kavsak>=0)Yan=Y.Tur==1?46*Sal:12*Sal;
 else if(Y.Tur==2)Asagi=-17;
 const bool Masa=A.Rol==EGun::Masa && Y.Tur==3;
 const float Evre=FMath::Fmod(Saat+(Masa && A.Parca!=0?3.65f:0.f),8.7f+.54f*(Id%6));
 auto Yum=[&](float X,float Uzun){return FMath::SmoothStep(X,X+.66f,Evre)*(1-FMath::SmoothStep(X+Uzun,X+Uzun+.73f,Evre));};
 const float Ic=Masa && A.Parca!=0 && !Goruyor?Yum(1.2,1.69):0;
 const bool Satici=A.Rol==EGun::Bufeci || A.Rol==EGun::Gevrek;
 C->Yudum=Serbest?Ic:0;
 C->Anlat=Serbest && (Masa || Satici || Y.Es>=0 || (A.Rol==EGun::Grup && Y.Tur==1))?Yum(5.,1.63)*(.75f+.25f*FMath::Sin(Saat*5.34)):0;
 C->Suruyor=Serbest && A.Rol==EGun::Bisiklet;
 C->Pedal=A.Ayak;
 C->Yolcu=Serbest && A.Rol==EGun::Bavul;
 C->Balik=Serbest && A.Rol==EGun::Olta && Y.Tur==1;
 C->Selam=Sal;
 C->Egim=Serbest && A.Rol==EGun::Araba && A.Asama>0?1-A.Oran:0;
 A.Yuz=FMath::FInterpTo(A.Yuz,Serbest?FMath::Clamp(Yan,-49.f,49.f)*(1-Ic):0.f,Dt,Goruyor?11.f:5.f);
 A.Dikey=FMath::FInterpTo(A.Dikey,Serbest?Asagi+Ic*6.f:0.f,Dt,5.f);
 const float Tepki=Y.Kacis-A.Gecikme;
 C->Korun=A.TepkiNo==1 && Tepki>0?
    FMath::SmoothStep(0.f,.14f,Tepki)*(1-FMath::SmoothStep(.36f,.67f,Tepki)):0.f;
 if(Tepki>0 && A.TepkiNo!=2)
 {
  const float Fark=FMath::FindDeltaAngleDegrees(double(Y.Aci),(A.Bak-Y.P).Rotation().Yaw);
  A.Yuz=FMath::FInterpTo(A.Yuz,FMath::Clamp(Fark,-56.f,56.f),Dt,12.f);
 }
 C->Bak=A.Yuz;C->Egil=A.Dikey-7*C->Korun;
 if(A.Rol==EGun::Araba || A.Rol==EGun::Dukkan)
  if(auto* M=Cast<UMaterialInstanceDynamic>(C->GetMaterial(0)))M->SetScalarParameterValue("Oran",Serbest?A.Oran:1.f);
}

void AKuryeSokak::GunNesne(FYaya& Y,FKarar& A,FVector P)
{
 if(A.Rol==EGun::Kosu || A.Rol==EGun::Grup)return;
 const bool Buyuk=A.Rol==EGun::Gevrek || A.Rol==EGun::Bisiklet;
 static const bool Tarama=FParse::Param(FCommandLine::Get(),TEXT("T42Test"));
 const bool Yakin=(Tarama && A.Rol==EGun::Gevrek) || FVector::DistSquared2D(P,Y.P)<(Buyuk?6400.*6400:2650.*2650);
 bool Aktif=Yakin && Y.Dusus<0 && Y.Sinir<0 && !Y.Eve && Y.Kacis<0;
 auto Koy=[&](int No,FString Ad,FVector Q,FRotator R,FVector Olcek=FVector(1))
 {
  UStaticMeshComponent*& C=A.Nesne[No];
  if(!C)
  {
   C=NewObject<UStaticMeshComponent>(this);C->SetStaticMesh(GunEsya.FindChecked(Ad));
   C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetGenerateOverlapEvents(false);
   C->SetAffectDynamicIndirectLighting(false);C->SetAffectDistanceFieldLighting(false);
   C->SetCanEverAffectNavigation(false);C->RegisterComponent();
  }
  C->SetVisibility(true);C->SetWorldTransform(FTransform(R,Q,Olcek));
 };
 FRotator R(0,Y.Aci,0);
 if(Yakin && A.Rol==EGun::Gevrek)Koy(0,"Gevrek",A.Bas+A.Eksen*78,A.Eksen.Rotation());
 else if(Aktif && A.Rol==EGun::Olta)
 {
  const double L=FMath::Sin((SokakSaat+int(&Y-Yayalar.GetData())*.73)*(.91+.06*(int(&Y-Yayalar.GetData())%5)));
  Koy(0,"Olta",Y.P+R.RotateVector({32,-1,108+6*L})*Y.Boy,FRotator(3*L,Y.Aci,0));
  Koy(1,"Kova",A.Bas+FVector(0,68,0),FRotator::ZeroRotator);
 }
 else if(Aktif && A.Rol==EGun::Bavul)
 {
  FVector Q=Y.P+R.RotateVector({-12,37,0})*Y.Boy;
  Koy(0,FString::Printf(TEXT("Bavul%d"),int(&Y-Yayalar.GetData())%3),Q,FRotator(0,Y.Aci+90,0),FVector(Y.Boy));
 }
 else if(Aktif && A.Rol==EGun::Bisiklet)
 {
  Koy(0,"SehirBisikleti",Y.P,R);
  Koy(1,"Aynakol",Y.P+R.RotateVector({10.6,0,30.8}),FRotator(FMath::RadiansToDegrees(A.Ayak),Y.Aci,0));
 }
 else if(Aktif && A.Rol==EGun::Araba && A.Asama!=0)
 {
  const double S=FMath::Sign(A.Parca);
  const float T=A.Sure;
  float U=A.Asama==1?FMath::SmoothStep(0.f,.63f,T):A.Asama==2?1-FMath::SmoothStep(.05f,.73f,T):
   FMath::SmoothStep(0.f,.6f,T)*(1-FMath::SmoothStep(1.37f,1.94f,T));
  const FVector Q=A.Son+A.Eksen*136-Gun::Sag(A.Eksen)*(S*45);
  if(U>.01f)Koy(0,FString::Printf(TEXT("OtoKapi%d"),FMath::Abs(A.Parca)-1),Q,FRotator(0,A.Donus-S*U*58,0));
  else if(A.Nesne[0])A.Nesne[0]->SetVisibility(false);
 }
 else for(auto*& C:A.Nesne)if(C)
 {
  if(!Yakin){C->DestroyComponent();C=nullptr;}
  else C->SetVisibility(false);
 }
}

void AKuryeSokak::AdimSonu(FYaya& Y,FKarar& A,FVector Once,float Dt)
{
 if(!bKordon || Y.Dusus>=0 || Y.Sinir>=0 || Y.Eve || Y.Kacis>=0 || Y.Tur==3 || Y.GecitNo>=0 || Y.Kavsak>=0)return;
 const FVector D=Y.P-Once;
 if((Y.Tur==0 || Y.Tur==4) && FVector::DistSquared2D(Y.P,A.SonYer)<24.*24)A.Engelli+=Dt;
 else {A.Engelli=0;A.SonYer=Y.P;}
 if(A.Rol==EGun::Bisiklet || Y.Tur==5)return;
 if((Y.Tur==0 || Y.Tur==4) && D.SizeSquared2D()>.05)
 {
  Y.Aci=FMath::FixedTurn(Y.Aci,D.Rotation().Yaw,Dt*238);
  A.Hareket+=D.Size2D()/(Y.Boy*(A.Rol==EGun::Kosu?192:128));
  Y.Evre=FMath::Frac(A.Hareket);
 }
}
