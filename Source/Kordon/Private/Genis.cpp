#include "Genis.h"
#include "GenisTablo.h"
#include "KuryeSokak.h"
#include "Algo/BinarySearch.h"
namespace Izmir
{
using namespace Veri;
FVector Nokta(int Id){return P(Dugum[Id]);}
FVector Durak(int Id){return P(Veri::Durak[Id]);}
FVector Bolge(int Id)
{
 const FVector Konum[]={{-9640,-15300,0},{-27340,-13210,0},{-29590,-39840,0}};
 return Konum[Id];
}
const TCHAR* Ad(FVector Q)
{
 if(Q.Y>6500)return Q.X<-18000?TEXT("LİMAN"):TEXT("ALSANCAK");
 if(Q.X<-5000)
 {
  if(Q.Y>0 && Q.X<-23500)return TEXT("LİMAN");
  if(Q.Y<-36700 && Q.X<-23000)return TEXT("KÜLTÜRPARK");
  if(Q.X<-25500 && Q.Y>-27000)return TEXT("GAR");
  if(Yaya(Q))return TEXT("YAYA YOLU");
  return TEXT("ALSANCAK");
 }
 double D=-Q.Y;
 return D>56700?TEXT("KONAK"):D<25000?TEXT("KORDON"):D<36300?TEXT("GÜNDOĞDU"):D<44800?TEXT("CUMHURİYET"):TEXT("BULVAR");
}
bool Agiz(double Y)
{
 for(int S:{3350,-4728,-12605,-26200,-30200})
  if(FMath::Abs(Y-S)<650)return true;
 return false;
}
double Kot(FVector Q)
{
 // Keep the original kerb outside the five openings. A smooth apron bridges
 // the old roadway at 0 cm and the new, continuous surface at 14 cm.
 if(Q.Y>=6500)return FMath::Lerp(0.,14.,FMath::SmoothStep(6500.,6820.,Q.Y));
 if(Q.X<-250 && Q.X>-645 && Agiz(Q.Y))
  return FMath::Lerp(0.,14.,FMath::SmoothStep(250.,645.,-Q.X));
 return 14.;
}
struct FAg
{
 TArray<TArray<int>> Cikis;
 TArray<int> Tarama[100],YayaKollari;
 TArray<FVector> Cizgi;
 TArray<FYol> Yay;
 FAg()
 {
  Cikis.SetNum(UE_ARRAY_COUNT(Dugum));
  for(int I=0;I<int(UE_ARRAY_COUNT(Kenar));I++)
  {
   const auto& E=Kenar[I];
   auto& H=Yay.AddDefaulted_GetRef();
   H.Ekle(Nokta(E[0]));
   for(int J=0;J<E[5];J++)H.Ekle(P(Ara[E[4]+J]));
   H.Ekle(Nokta(E[1]));
   Cikis[E[0]].Add(I);
   if(E[2]==10)YayaKollari.Add(I);
   if(E[0]>E[1] && Cikis[E[1]].ContainsByPredicate([&](int K){return Kenar[K][1]==E[0];}))continue;
   for(int J=1;J<H.Hat.Num();J++)
   {
    Cizgi.Add(H.Hat[J-1]);Cizgi.Add(H.Hat[J]);
   }
  }
  for(int I=0;I<int(UE_ARRAY_COUNT(Alan));I++)
  {
   const auto& A=Alan[I];
   for(int J=Kova(FMath::Min(A[1],A[3]));J<=Kova(FMath::Max(A[1],A[3]));J++)Tarama[J].Add(I);
  }
 }
 static int Kova(double Y){return FMath::Clamp(int((Y+70000)/1000),0,99);}
};
static const FAg& Ag(){static const FAg G;return G;}
const TArray<FVector>& Harita(){return Ag().Cizgi;}
bool Iceride(FVector Q)
{
 if(Q.Y>=-67000 && Q.Y<6500 && Q.X>=-1375)return true;
 bool Ic=false;
 for(int I:Ag().Tarama[FAg::Kova(Q.Y)])
 {
  const auto& A=Alan[I];
  if((A[1]>Q.Y)!=(A[3]>Q.Y) && Q.X<A[0]+(Q.Y-A[1])*(A[2]-A[0])/(A[3]-A[1]))Ic=!Ic;
 }
 return Ic;
}
bool Yaya(FVector Q)
{
 if(Q.X>-490 || Q.Y<-35200 || Q.Y>20500)return false;
 Q.Z=0;
 for(int Id:Ag().YayaKollari)
 {
  const auto& H=Ag().Yay[Id].Hat;
  for(int J=1;J<H.Num();J++)
   if(FMath::PointDistToSegmentSquared(Q,H[J-1],H[J])<FMath::Square(475.))return true;
 }
 return false;
}
void FYol::Ekle(FVector V)
{
 V.Z=0;
 double S=0;
 if(Hat.Num())
 {
  double D=FVector::Dist2D(Hat.Last(),V);
  if(D<.1)return;
  S=Cm.Last()+D;
 }
 Cm.Add(S);Hat.Add(V);
}
FVector FYol::Konum(double S) const
{
 if(Hat.IsEmpty())return FVector::ZeroVector;
 if(S<=0)return Hat[0];
 if(S>=Cm.Last())return Hat.Last();
 int I=Algo::LowerBound(Cm,S);
 return FMath::Lerp(Hat[I-1],Hat[I],(S-Cm[I-1])/(Cm[I]-Cm[I-1]));
}
static void Kol(FYol& Y,int I)
{
 const auto& E=Kenar[I];
 for(int K=0;K<E[5];K++)Y.Ekle(P(Ara[E[4]+K]));
 Y.Ekle(Nokta(E[1]));
 Y.Sn+=E[6]*.036/E[2];
}
struct FBag
{
 int K=-1;
 FVector V=FVector::ZeroVector;
 double U=0;
};
static FBag Yakin(FVector Q)
{
 FBag B;Q.Z=0;
 double D=1e20;
 for(int I=0;I<int(UE_ARRAY_COUNT(Kenar));I++)
 {
  const auto& H=Ag().Yay[I];
  for(int J=1;J<H.Hat.Num();J++)
  {
   const auto R=FMath::ClosestPointOnSegment(Q,H.Hat[J-1],H.Hat[J]);
   const double T=FVector::DistSquared2D(Q,R);
   if(T>=D)continue;
   D=T;B={I,R,(H.Cm[J-1]+FVector::Dist2D(R,H.Hat[J-1]))/H.Uzunluk()};
  }
 }
 return B;
}
FYol Tarif(FVector Bas,FVector Son)
{
 if(FVector::DistSquared2D(Bas,Son)<1.)
 {
  FYol Kisa;Kisa.Ekle(Bas);return Kisa;
 }
 // Split the nearest directed edge at the rider and destination. This also
 // handles two addresses on one long, one-way block in opposite orders.
 const auto A=Yakin(Bas),B=Yakin(Son);
 const auto& E=Kenar[A.K];const auto& F=Kenar[B.K];
 auto Ters=[](const int* K){return Ag().Cikis[K[1]].ContainsByPredicate([K](int J){return Kenar[J][1]==K[0];});};
 FYol Y;Y.Ekle(Bas);Y.Ekle(A.V);
 auto Kesit=[&](int I,double U,double V)
 {
  const auto& H=Ag().Yay[I];
  int Yon=U<=V?1:-1;
  double BasCm=U*H.Uzunluk(),SonCm=V*H.Uzunluk();
  for(int J=Yon>0?1:H.Hat.Num()-2;J>0 && J<H.Hat.Num()-1;J+=Yon)
   if((H.Cm[J]-BasCm)*Yon>0 && (SonCm-H.Cm[J])*Yon>0)Y.Ekle(H.Hat[J]);
 };
 Y.Sn=(FVector::Dist2D(Bas,A.V)+FVector::Dist2D(B.V,Son))*.0036;
 if(A.K==B.K && (A.U<=B.U || Ters(E)))
 {
  Kesit(A.K,A.U,B.U);
  Y.Sn+=FMath::Abs(A.U-B.U)*E[6]*.036/E[2];
 }
 else
 {
  struct FIs {int I;double D;bool operator<(const FIs& Baska) const{return D<Baska.D;}};
  TArray<FIs> Bekle;
  TArray<double> D;D.Init(1.e20,UE_ARRAY_COUNT(Dugum));
  TArray<int> Prev;Prev.Init(-1,D.Num());
  auto Yaz=[&](int I,double T,int J){if(T<D[I]){D[I]=T;Prev[I]=J;Bekle.HeapPush(FIs{I,T});}};
  Yaz(E[1],(1-A.U)*E[6]*.036/E[2],-1);
  if(A.U<.015 || Ters(E))Yaz(E[0],A.U*E[6]*.036/E[2],-1);
  int SonId=-1;double Opt=1.e20;
  while(Bekle.Num())
  {
   FIs Is;Bekle.HeapPop(Is,EAllowShrinking::No);
   if(Is.D>Opt)break;
   const int I=Is.I;
   if(Is.D>D[I])continue;
   if(I==F[0] || (I==F[1] && (B.U>.985 || Ters(F))))
   {
    double T=Is.D+(I==F[0]?B.U:1.-B.U)*F[6]*.036/F[2];
    if(T<Opt){SonId=I;Opt=T;}
   }
   for(int K:Ag().Cikis[I])
   {
    const auto& H=Kenar[K];Yaz(H[1],Is.D+H[6]*.036/H[2],K);
   }
  }
  if(SonId>=0)
  {
   const int Varis=SonId;
   TArray<int> Yol;
   while(Prev[SonId]>=0){int K=Prev[SonId];Yol.Add(K);SonId=Kenar[K][0];}
   Kesit(A.K,A.U,SonId==E[0]?0.:1.);
   Y.Ekle(Nokta(SonId));
   for(int J=Yol.Num()-1;J>=0;--J)Kol(Y,Yol[J]);
   Kesit(B.K,Varis==F[0]?0.:1.,B.U);
   Y.Sn=Opt+(FVector::Dist2D(Bas,A.V)+FVector::Dist2D(B.V,Son))*.0036;
  }
 }
 Y.Ekle(B.V);Y.Ekle(Son);
 return Y;
}
FYol Deneme(int Id)
{
 FYol Y;
 const auto& Test=Pilot[Id];
 if(Id==0)
 {
  for(int S=60200;S>-3350;S-=100)Y.Ekle({AKuryeSokak::Yol(-S)-119.,-double(S),0});
 }
 for(int I=0;I<Test[1];I++)
 {
  int K=Adim[Test[0]+I][0];
  if(I==0)Y.Ekle(Nokta(K));
  else for(int J:Ag().Cikis[Adim[Test[0]+I-1][0]])if(Kenar[J][1]==K){Kol(Y,J);break;}
 }
 return Y;
}
}
