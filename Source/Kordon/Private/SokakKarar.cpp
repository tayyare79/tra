#include "KuryeSokak.h"
#include "KuryeMotor.h"
#include "KuryeSes.h"
#include "Anit.h"
#include "Components/StaticMeshComponent.h"

// All lengths in cm. The promenade is long and narrow. Index by 4 m strips,
// with one strip of padding for a moving neighbour and the look-ahead step.
namespace
{
 constexpr int SeritSayisi = 192;
 int SeritNo(double Y) { return FMath::Clamp(int((Y+68000)/400),0,SeritSayisi-1); }
}

void AKuryeSokak::YayaEngeli(FName Ad,double X,double Y,double RX,double RY,double Aci)
{
 if(!bKordon || Ad=="Trafik" || Ad=="Rihtim" || Ad=="Kafe")return;
 // v6city.py builds the first Republic Tree step with a 5.90 m radius.
 if(Ad=="AgacAniti")RX=RY=590;
 if(Ad=="AtliAnit"){RX+=95;RY+=95;}
 const double A=FMath::DegreesToRadians(Aci);
 const double C=FMath::Abs(FMath::Cos(A)),S=FMath::Abs(FMath::Sin(A));
 const double W=C*RX+S*RY+32,H=S*RX+C*RY+32;
 if(EngelDizini.IsEmpty())EngelDizini.SetNum(SeritSayisi);
 const int K=Yasak.Add(FYasak{X-W,X+W,Y-H,Y+H});
 for(int B=SeritNo(Y-H);B<=SeritNo(Y+H);++B)EngelDizini[B].Add(K);
}

bool AKuryeSokak::Acik(const FVector& Q,bool Sahil) const
{
 if(!bKordon || EngelDizini.IsEmpty())return true;
 if(Q.X>Kiyi(Q.Y)-75 || (Sahil && Q.X<Yol(Q.Y)+(Q.Y<-23500?545:810)))return false;
 for(int K:EngelDizini[SeritNo(Q.Y)])
 {
  const auto& B=Yasak[K];
  if(Q.X>B.Sol && Q.X<B.Sag && Q.Y>B.Alt && Q.Y<B.Ust)return false;
 }
 return true;
}

void AKuryeSokak::KararKur()
{
 Zihin.SetNum(Yayalar.Num());
 Suruculer.SetNum(Araclar.Num());
 Komsu.SetNum(SeritSayisi);
 for(const auto& E:Esyalar)
 {
  const auto Q=E.T.GetLocation();
  if(Q.X>0)YayaEngeli(FName(*E.Ad),Q.X,Q.Y,E.Boyut.X,E.Boyut.Y,0);
 }
 for(int I=0;I<Yayalar.Num();++I)
 {
  auto& Y=Yayalar[I];
  auto& A=Zihin[I];
  A.Mizac=(I*17+I/7)%3;
  A.Sonraki=6+(I*13)%31;
  A.Oturma=Y.Aci;
  if(!Y.Kisi.IsValid())continue;
  // Resolve static conflicts once, before the first rendered frame.
  for(int K=0;K<120;++K)
  {
   FVector Q=Y.P;
   Q.X+=((K+1)/2)*(K%2?35:-35);
   if(!Acik(Q,true))continue;
   bool Bos=true;
   for(int J=0;J<Yayalar.Num();++J)
   {
    if(J>=I && Yayalar[J].Kisi.IsValid())continue;
    if(FVector::DistSquared2D(Q,Yayalar[J].P)<76.*76){Bos=false;break;}
   }
   if(Bos){Y.P=Q;break;}
  }
  Y.P.Z=Zemin(Y.P);

 }
}

void AKuryeSokak::Algila(float Dt,AKuryeMotor* M)
{
 SokakSaat+=Dt;
 ++Dilim;
 const FVector U=M->GetActorForwardVector();
 const double Fark=FMath::Clamp((OncekiYon^U).Z/FMath::Max(.001f,Dt),-1.65,1.65);
 DonusHizi=(OncekiYon|U)>.96 ? .52*DonusHizi+.48*Fark : 0;
 OncekiYon=U;
 for(auto& B:Komsu)B.Reset();
 for(int I=0;I<Yayalar.Num();++I)Komsu[SeritNo(Yayalar[I].P.Y)].Add(I);
}

// Penalise crossing a neighbour's intended path, including another escape.
// Current positions are live so the second actor sees the first actor's step.
double AKuryeSokak::Alan(int Id,const FVector& Q,double Sure) const
{
 double En=130*130;
 if(Komsu.IsEmpty())return 130;
 const int B=SeritNo(Q.Y);
 for(int K=FMath::Max(0,B-1);K<=FMath::Min(B+1,SeritSayisi-1);++K)
 {
  for(int J:Komsu[K])
  {
   if(Id==J)continue;
   const auto& D=Yayalar[J];
   if(FMath::Abs(D.P.X-Q.X)>240 || FMath::Abs(D.P.Y-Q.Y)>240)continue;
   FVector L=D.P;
   if(Sure>0 && D.Dusus<0)
   {
    if(D.Kacis>=0)L+=D.KacYon*(Sure*330);
    else if(D.Tur==0 || D.Tur==4)L.Y+=D.Yon*D.Hiz*Sure;
   }
   En=FMath::Min(En,FVector::DistSquared2D(L,Q));
  }
 }
 return FMath::Sqrt(En);
}

FVector AKuryeSokak::AdimAt(int Id,FVector Hedef,float Dt,float Hiz,bool Kaciyor)
{
 auto& Y=Yayalar[Id];
 auto& A=Zihin[Id];
 const FVector Delta=Hedef-Y.P;
 const double Boy=FMath::Min(Delta.Size2D(),double(Hiz*Dt));
 if(Boy<.01)return Y.P;
 const FVector U=Delta.GetSafeNormal2D(),S(-U.Y,U.X,0);
 const bool Sahil=A.Gecit<0 && (Y.Kisi.IsValid() || Y.P.X>0);
 // A physical fall can end outside the normal walking surface. Allow only
 // speed-limited steps back to the last valid side, never clamp the position.
 if(!Acik(Y.P,Sahil))
 {
  FVector Cikis=Y.DonusYeri;
  if(!Acik(Cikis,Sahil) || FVector::DistSquared2D(Cikis,Y.P)>850.*850)
  {
   Cikis=Y.P;
   for(int R=30;R<=990 && Cikis==Y.P;R+=30)
   {
    for(int J=0;J<12;++J)
    {
     const FVector Q=Y.P+FRotator(0,J*30,0).Vector()*R;
     if(Acik(Q,Sahil) && Alan(Id,Q,0)>60){Cikis=Q;break;}
    }
   }
  }
  FVector Q=FMath::VInterpConstantTo(Y.P,Cikis,Dt,Hiz);
  Q.Z=Zemin(Q);
  return Q;
 }
 const double Simdi=Alan(Id,Y.P,0);
 FVector EnIyi=Y.P;
 double En=-1.e6;
 // Forward, diagonals, tangents and two back-out steps in a dead end.
 static constexpr double Aday[][2]={{1,0},{.8,.6},{.8,-.6},{.28,.96},{.28,-.96},{0,1},{0,-1},{-.8,.6},{-.8,-.6}};
 for(const auto& T:Aday)
 {
  const FVector Dir=U*T[0]+S*T[1];
  const FVector Q=Y.P+Dir*Boy;
  if(!Acik(Q,Sahil))continue;
  const double Bos=Alan(Id,Q,0);
  if(Bos<53 && Bos<=Simdi)continue;
  const double Bak=FMath::Min(Delta.Size2D(),Kaciyor?88.:65.);
  const FVector On=Y.P+Dir*Bak;
  const bool Duvar=!Acik(On,Sahil) || !Acik(Y.P+Dir*(Bak*.5),Sahil);
  const double Pay=Alan(Id,On,.20);
  double Puan=T[0]*65+(A.SonYon|Dir)*19-115*Duvar
    -FMath::Max(0.,80-Bos)*1.9-FMath::Max(0.,83-Pay)*1.4;
  if(Simdi<68)Puan+=(Bos-Simdi)*5;
  if(Puan>En){En=Puan;EnIyi=Q;}
  if(T[0]==1 && !Duvar && Bos>80 && Pay>83)break;
 }
 A.SonYon=(EnIyi-Y.P).GetSafeNormal2D();
 EnIyi.Z=Zemin(EnIyi);
 return EnIyi;
}

void AKuryeSokak::Taniklar(int Id,FVector Olay)
{
 int Konusan=-1;
 double En=440*440;
 for(int J=0;J<Yayalar.Num();++J)
 {
  auto& D=Yayalar[J];
  if(J==Id || D.Dusus>=0 || D.Etkinlik==6 || D.Sinir>=0)continue;
  const double Kare=FVector::DistSquared2D(D.P,Olay);
  if(Kare>520.*520)continue;
  auto& A=Zihin[J];
  A.Bak=Olay;
  // A seated witness who already faces the scene also checks the rider.
  A.TanikSon=SokakSaat+1.4f;
  A.BakBasla=SokakSaat+.08f+.04f*(J%6);
  A.BakSon=A.BakBasla+1.2f+.3f*(J%5);
  A.Hatirla=SokakSaat+33;
  if(Kare<En && A.Mizac==1){En=Kare;Konusan=J;}
 }
 if(Konusan>=0)
 {
  auto& D=Yayalar[Konusan];
  Zihin[Konusan].SesAni=SokakSaat+.7f;
  Zihin[Konusan].Bak=Olay;
 }
}

// Predict the moving capsule, including a short, bounded lead for steering.
// Keep the current side unless a new turn or an obstruction makes it unsafe.
bool AKuryeSokak::Kacin(FYaya& Y,int Id,float Dt,FVector P,AKuryeMotor* Motor)
{
 auto& A=Zihin[Id];
 const FVector R=Y.P-P;
 const double D=R.Size2D();
 if(Y.Kacis<0 && D>1550)return false;
 const double V=FMath::Abs(Motor->IleriHiz());
 const FVector U=Motor->GetActorForwardVector()*(Motor->IleriHiz()<0?-1:1);
 const FVector S(-U.Y,U.X,0);
 const double On=R|U,Yan=R|S;
 const bool Hatirliyor=SokakSaat<A.Hatirla;
 const bool Korna=Motor->KornaDuyulur>0;
 const bool Gordu=(FRotator(0,Y.Aci,0).Vector()|(-R))>D*(Y.Tur==2?.68:.26);
 const bool Duydu=Korna || D<260+V*.95;
 const bool Oturan=Y.Tur==3;
 const bool Sabit=!Y.Kisi.IsValid() && (!Oturan || !Y.Etkinlik);
 const double Zaman=(On-128)/FMath::Max(V,1.);
 const double Ufuk=FMath::Clamp(Zaman,0.,.43);
 const double Sapma=FMath::Clamp(.5*V*DonusHizi*Ufuk*Ufuk,-110.,110.);
 const double YanHiz=(Y.Tur==0 || Y.Tur==4)?Y.Hiz*Y.Yon*S.Y:0;
 const double Tahmin=Yan+YanHiz*Ufuk-Sapma;
 if(Y.Kacis<0)
 {
  if(Hatirliyor && D<1020 && On>0 && V>110 && FMath::Abs(Yan)<305 && SokakSaat>A.SonUyari+6)
  {
   A.SonUyari=SokakSaat;
   A.Bak=P;A.BakBasla=SokakSaat;A.BakSon=SokakSaat+1.35;
   Ses->Konus(Id,Y.SesNo,A.Mizac==1?"sinir":"kacis",Y.P);
  }
  const double Sure=.50+.045*(2-A.Mizac)+(Gordu?.08:0)+(Hatirliyor?.22:0)+(Korna?.13:0);
  const bool Tehlike=On>68 && V>110 && Zaman<Sure &&
    (FMath::Abs(Yan)<150 || (FMath::Abs(Yan)<240 && FMath::Abs(Tahmin)<128));
  if(!Tehlike || !(Gordu || Duydu || D<360 || Hatirliyor) || Y.Dinlen>0)
  {
   if(Korna && D<860 && A.BakSon+2<SokakSaat)
   {
    A.Bak=P;A.BakBasla=SokakSaat+.06*(Id%4);A.BakSon=SokakSaat+.9;
   }
   return false;
  }
  // Chairs and benches cannot slide away. Turn and brace in place instead.
  if(Sabit || (Oturan && (Zaman<.28 || Y.Etkinlik==5)))
  {
   A.Bak=P;A.BakBasla=SokakSaat;A.BakSon=SokakSaat+1.4;
   if(A.SonUyari+4<SokakSaat)
   {
    A.SonUyari=SokakSaat;
    Ses->Konus(Id,Y.SesNo,"kacis",Y.P);
   }
   A.Hatirla=SokakSaat+32;
   return false;
  }
  Y.Kalkis=Y.P;Y.Kacis=0;Y.KacYon=FVector::ZeroVector;
  if(Oturan){Y.DonusYeri=Y.P;Y.DonusAci=A.Oturma;}
  if(Y.Es>=0)
  {
   auto& Arkadas=Yayalar[Y.Es];
   Arkadas.Es=-1;
   Zihin[Y.Es].Bak=P;Zihin[Y.Es].BakBasla=SokakSaat+.12f;Zihin[Y.Es].BakSon=SokakSaat+1.1f;
  }
  Y.Es=-1;
  A.Hatirla=SokakSaat+34;
  Ses->Konus(Id,Y.SesNo,"kacis",Y.P);
  Ses->Efekt("adim_kosu",Y.P,.26,1.6);
  if(Y.Tur==2 && Y.Esya){Y.Esya->DestroyComponent();Y.Esya=nullptr;}
  if(!Oturan && Y.Tur!=4)Y.Tur=0;
 }
 const float Once=Y.Kacis;
 Y.Kacis+=Dt;
 if(Once==0 || (On>0 && Zaman<.85 && (Id+Dilim)%2==0))
 {
  double En=-1.e9;
  FVector Secim=Y.KacYon;
  const double T=FMath::Clamp(Zaman,.1,.68);
  // A rider unwinds the steering. Sample a short arc and its tangent,
  // then compare the lateral gap when the front, centre and rear pass.
  auto Viraj=[&](double t)
  {
   const double h=FMath::Min(t,.34);
   return .5*V*DonusHizi*h*(2*t-h);
  };
  for(double Taraf:{1.,-1.})for(double Aci:{0.,.6,-.6,.96,-.96})
  {
   const FVector Dir=S*(Taraf*FMath::Sqrt(1-Aci*Aci))+U*Aci;
   double Deger=0;
   double Mesafe=0;
   for(double L:{36.,78.,128.,192.,252.})
   {
    const FVector Q=Y.P+Dir*L;
    if(!Acik(Q,A.Gecit<0)){Deger-=L<100?315:85;break;}
    Mesafe=L;
    Deger-=FMath::Max(0.,85-Alan(Id,Q,FMath::Min(.36,L/380)))*.9;
   }
   const double Yaklasma=FMath::Max(150.,V-Aci*345);
   const double Varis=FMath::Clamp((On-115)/Yaklasma,.07,.85);
   double Bosluk=210;
   for(double ZamanAdimi:{Varis,Varis+.14,Varis+.27})
   {
    const double Adim=FMath::Min(Mesafe,ZamanAdimi*355);
    const double Ofset=Yan+(Dir|S)*Adim;
    const double YanalFark=Ofset-Viraj(ZamanAdimi);
    const double Kalan=On+Aci*Adim-V*ZamanAdimi;
    if(Kalan>=-160)
     Bosluk=FMath::Min(Bosluk,.74*FMath::Abs(YanalFark)+.26*FMath::Abs(Ofset));
   }
   Deger+=Bosluk-3.4*FMath::Max(0.,116-Bosluk);
   // At the kerb, running parallel to the bike only postpones the impact.
   const FVector Son=Y.P+Dir*Mesafe;
   const double Kaldirim=Son.X-Yol(Son.Y);
   if(Kaldirim<690 && FMath::Abs(Aci)>.83 && On>110)Deger-=170;
   // On a turn into the promenade, avoid being trapped between the
   // rising kerb and the bike. Only switch early enough to clear it.
   if(A.Gecit<0 && On>420 && T>.45 && U.X>.22 && U.X<.88 &&
      U.Y<-.35 && DonusHizi<-.22 && Y.P.X-Yol(Y.P.Y)<840 && Yan>-155)
    Deger+=FMath::Clamp((Kaldirim-755)*2.2,-380.,360.);
   const double TahminiYan=Yan+(Dir|S)*FMath::Min(Mesafe,T*370);
   if(Yan*TahminiYan<0 && FMath::Abs(Yan)>15)
    Deger-=(T<.35 || FMath::Abs(Yan)>130)?220:62;
   Deger+=64*(Dir|Y.KacYon)+24*(Dir|(Y.P-Y.Kalkis).GetSafeNormal2D())-40*FMath::Abs(Aci);
   if(Deger>En){En=Deger;Secim=Dir;}
  }
  Y.KacYon=Secim;
 }
 const float Hiz=(Y.Kacis<.42?394:308)+Id%24;
 const FVector Eski=Y.P;
 if(!Oturan || Y.Kacis>.12)
  Y.P=AdimAt(Id,Y.P+Y.KacYon*195,Dt,Hiz,true);
 const float Yukseklik=1.6f*FMath::Square(FMath::Sin(2*PI*Y.Kacis/.46));
 Y.P.Z=Zemin(Y.P)+Yukseklik;
 if(FVector::DistSquared2D(Eski,Y.P)>1 && (Y.KacYon|A.SonYon)<.5)Y.KacYon=A.SonYon;
 Y.Aci=FMath::FixedTurn(Y.Aci,Y.KacYon.Rotation().Yaw,Dt*530);
 if(Once<.27 && Y.Kacis>=.27)++Sicrayan;
 if(Once<.79 && Y.Kacis>=.79)++Kosan;
 Tepe=FMath::Max(Tepe,Yukseklik);
 Yanal=FMath::Max(Yanal,float(FVector::Dist2D(Y.P,Y.Kalkis)));
 const bool HalaRiskli=On>0 && On<700 && V>180 && FMath::Abs(Yan)<130;
 if(Y.Kacis>.83f+.065f*(Id%4) && (!HalaRiskli || Y.Kacis>1.32f))
 {
  Y.Kacis=-1;Y.Dinlen=.65f;
  if(Oturan)Y.Eve=true;
 }
 return true;
}

// A walker can use either marked crossing near the two main squares once the
// rider yields. Check the adjacent traffic lane again before the return leg.
bool AKuryeSokak::KarsiyaGec(int Id,FVector P,float Dt,AKuryeMotor* M)
{
 auto& Y=Yayalar[Id];
 auto& A=Zihin[Id];
 if(A.Gecit<0)
 {
  if(!Y.Kisi.IsValid() || Y.Tur!=0 || A.Arkadas>=0 || Y.Es>=0 ||
     M->GetSpeedKmh()>2 || SokakSaat<A.GecisSon || Y.P.X-Yol(Y.P.Y)>1080)return false;
  for(int I=0;I<2;++I)
  {
   const double Cizgi=I?-38200:-26200;
   if(Gecen[I]>=0 || P.Y-Cizgi<365 || P.Y-Cizgi>2800 ||
      FMath::Abs(Y.P.Y-Cizgi)>90 || FMath::Abs(P.X-Yol(P.Y))>490)continue;
   A.Gecit=I;Gecen[I]=Id;A.Etap=0;A.BekleSon=SokakSaat+.6f;
   break;
  }
  if(A.Gecit<0)return false;
 }
 const double B=A.Gecit?-38200:-26200;
 const double X=Yol(B);
 const bool Donuyor=A.Etap>=2;
 const bool Bekle=A.Etap==0 || A.Etap==2;
 if(Bekle)
 {
  Y.Tur=1;
  Y.Aci=FMath::FixedTurn(Y.Aci,90,Dt*160);
  if(SokakSaat<A.BekleSon)return true;
  if(A.Etap==0 && (M->GetSpeedKmh()>4 || SokakSaat>A.BekleSon+4))
  {
   Gecen[A.Gecit]=-1;A.Gecit=-1;A.GecisSon=SokakSaat+15;Y.Tur=0;
   return false;
  }
  if(P.Y-B>-200 && P.Y-B<350+M->GetSpeedKmh()*92)return true;
  if(!GecitBos(B))return true;
  ++A.Etap;
 }
 const FVector Hedef(X+(Donuyor?760:-435),B,9);
 Y.Tur=0;
 Y.Aci=FMath::FixedTurn(Y.Aci,(Hedef-Y.P).Rotation().Yaw,Dt*280);
 const FVector Eski=Y.P;
 Y.P=AdimAt(Id,Hedef,Dt,159,false);
 Y.Evre=FMath::Frac(Y.Evre+FVector::Dist2D(Eski,Y.P)/128);
 if(FVector::DistSquared2D(Y.P,Hedef)<32.*32)
 {
  if(Donuyor)
  {
   Gecen[A.Gecit]=-1;A.Gecit=-1;A.GecisSon=SokakSaat+120;
  }
  else
  {
   A.Etap=2;A.BekleSon=SokakSaat+9+Id%9;
  }
 }
 return true;
}
