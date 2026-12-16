#include "KuryeSokak.h"
#include "GenisTablo.h"
#include "ProceduralMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"

// The close modules are instanced. Solid footprints, roofs and public surfaces
// are independent of instance visibility, including during teleports.
namespace Izmir
{
struct FParsel
{
 TArray<FVector> V,N;
 TArray<FVector2D> UV;
 TArray<int32> T;
 TArray<FColor> C;
 void Yuz(FVector A,FVector B,FVector D,uint32 R,int Etiket=255,const FVector* E=nullptr)
 {
  const FVector Normal=((B-A)^(D-A)).GetSafeNormal();
  if(Normal.IsNearlyZero())return;
  int J=V.Num();
  auto Gir=[&](FVector Q)
  {
   V.Add(Q);N.Add(Normal);
   UV.Add(FMath::Abs(Normal.Z)>.5?FVector2D(Q.X*.01,Q.Y*.01):FVector2D((Q|(B-A).GetSafeNormal())*.01,Q.Z*.01));
   const FLinearColor Ton=FLinearColor::FromSRGBColor(FColor(R>>16,R>>8,R));
   C.Add(FColor(FMath::Max(1,FMath::RoundToInt(Ton.R*255)),FMath::Max(1,FMath::RoundToInt(Ton.G*255)),FMath::Max(1,FMath::RoundToInt(Ton.B*255)),Etiket));
  };
  Gir(A);Gir(B);Gir(D);T.Append({J,J+2,J+1});
  if(E){Gir(*E);T.Append({J,J+3,J+2});}
 }
 void Dort(FVector A,FVector B,FVector D,FVector E,uint32 R){Yuz(A,B,D,R,255,&E);}
 void Cita(FVector A,FVector B,double W,double H,uint32 R)
 {
  FVector D=Veri::Sag((B-A).GetSafeNormal2D())*W*.5,Z(0,0,H);
  Dort(A-D,B-D,B-D+Z,A-D+Z,R);
  Dort(B+D,A+D,A+D+Z,B+D+Z,R);
  Dort(A-D+Z,B-D+Z,B+D+Z,A+D+Z,R);
  Dort(A+D,A-D,A-D+Z,A+D+Z,R);
  Dort(B-D,B+D,B+D+Z,B-D+Z,R);
 }
 void Direk(FVector Q,double W,double H,uint32 R)
 {
  Cita(Q-FVector(W*.5,0,0),Q+FVector(W*.5,0,0),W,H,R);
 }
 void Kur(AActor* Owner,UMaterialInterface* Mat,int Max,bool Golge)
 {
  if(!V.Num())return;
  auto* M=NewObject<UProceduralMeshComponent>(Owner);
  M->SetupAttachment(Owner->GetRootComponent());
  M->SetCanEverAffectNavigation(false);
  M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  M->SetGenerateOverlapEvents(false);M->SetCastShadow(Golge);
  M->SetAffectDistanceFieldLighting(false);
  M->SetAffectDynamicIndirectLighting(false);
  M->SetMaterial(0,Mat);
  if(Max)M->SetCullDistance(Max);
  M->CreateMeshSection(0,V,T,N,UV,C,{},false);
  M->RegisterComponent();
 }
};
}
void AKuryeSokak::MahalleKur()
{
 using namespace Izmir::Veri;
 using Izmir::FParsel;
 FRandomStream R(3842);
 const bool Plan=FParse::Param(FCommandLine::Get(),TEXT("T38Ust"));
 auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/Yuzey.Yuzey"));
 if(!ensure(Mat))Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Sokak/Kumas.Kumas"));
 TMap<FString,TArray<FTransform>> Paket;
 TMap<FString,int> Uzak;
 auto Koy=[&](FString Ad,FVector Q,double T,FVector Boy=FVector(1),int Metre=160)
 {
  Paket.FindOrAdd(Ad).Emplace(FRotator(0,T,0),Q,Boy);
  Uzak.Add(Ad,Metre*100);
 };
 FParsel Tabanlar,Kabuk,Ufuk,Isaret;
 TMap<FIntPoint,FParsel> Pencereler;
 TMap<FIntPoint,FParsel> SokakDetay;
 auto Detayli=[&](FVector Q)->FParsel&{return SokakDetay.FindOrAdd(FIntPoint(FMath::FloorToInt(Q.X/12800),FMath::FloorToInt(Q.Y/12800)));};
 const uint32 Boya[]={0x53565a,0xa69e90,0x686867,0xaaa499,0x606943,0x928b79,0xa7a494,0x44778a,0x356273,0x287e9c,0xdfd9ca,0xc3bcb1};
 const double Kotlar[]={14,14,14,18,12.9,8.8,13.58,13.64,-70,14.64,14.81,12.61};
 for(auto& Z:Izmir::Veri::Zemin)
 {
  int K=Z[6];double H=Kotlar[K];
  Tabanlar.Yuz(P(Z,H),P(Z+2,H),P(Z+4,H),Boya[K],K==1 || K==3 || K==6 || K==11?110:255);
 }
 // Distant land continues under the silhouette on the east and at Konak.
 Tabanlar.Dort({-440000,-420000,-79},{140000,-420000,-79},{140000,390000,-79},{-440000,390000,-79},0x4b737a);
 // A distant ridge beyond the south/east backdrop, with a lower second fold.
 for(int I=0;I<96;I++)
 {
  auto Etek=[](int J,double R,double H)
  {
   double T=J*UE_TWO_PI/96;
   return FVector(R*FMath::Cos(T)-12500,R*FMath::Sin(T)-22800,H);
  };
  auto Sirt=[&](int J){return Etek(J,278000.+22000*FMath::Sin(J*.89),
   10500+5900*FMath::Sin(J*.36)+2600*FMath::Cos(J*.79)+1890*FMath::Cos(J*2.32));};
  int J=(I+1)%96;
  Ufuk.Dort(Etek(I,198000,-120),Etek(J,198000,-120),Sirt(J),Sirt(I),I%3?0x758087:0x78858b);
 }
 // Break up the commercial waterfront with long warehouse roof lines.
 int Hol=0;
 for(auto& AmbarSatir:Ambar)
 {
  FVector A=P(AmbarSatir,9),B=P(AmbarSatir+2,9),X=(B-A).GetSafeNormal2D(),Y=Sag(X);
  FVector U=Y*435,Z(0,0,763+173*(Hol%2));
  Ufuk.Cita(A+U,B+U,870,Z.Z,Hol%2?0x979a96:0xb6b4a8);
  Ufuk.Cita(A+U+Z,B+U+Z,934,28,0x6e7477);
  for(int J=0;J<12;J++)
  {
   FVector P0=A+X*(28+J*254)+Y*875+FVector(0,0,510);
   Ufuk.Cita(P0,P0+X*219,8,139,0x476674);
   if(J%3==0)Ufuk.Cita(P0-FVector(0,0,510),P0+X*348-FVector(0,0,510),7,388,0x5e6565);
  }
  for(int J:{-1,1})
  {
   FVector L=J<0?A-X*5:B+X*5;
   Ufuk.Cita(L+Y*33,L+Y*835,8,62,0x655646);
   Ufuk.Cita(L+Y*58+FVector(0,0,504),L+Y*796+FVector(0,0,504),9,123,0x4b5f62);
  }
  ++Hol;
 }
 const uint32 Sandik[]={0x4c6974,0x995740,0xc3baa2,0x6a8178,0x823f34};
 for(auto& F:Yuk)
 {
  FVector X=Yon(F[2]),Y=Sag(X);
  for(int I=0;I<F[3];I++)
  {
   FVector Q=P(F,8+I*252.);
   Ufuk.Cita(Q-X*481,Q+X*481,268,250,Sandik[(I+(F[0]&15))%5]);
   auto& Metal=Detayli(Q);
   for(int J:{-1,1})
   {
    for(int N=-9;N<10;N++)Metal.Direk(Q+Y*(135*J)+X*(49*N),5,250,0x576364);
    for(int N=-1;N<=1;N++)Metal.Direk(Q+X*(483*J)+Y*(N*103),6,250,0xb6ada2);
   }
  }
 }
 Taban(-32000,-17000,32000,45000,9);
 for(auto& D:Sinir)
 {
  int K=D[4];FVector A=P(D,13),B=P(D+2,13);
  double L=FVector::Dist2D(A,B);
  if(L<2)continue;
  FParsel& Y=Detayli(A);
  if(K==0){Y.Cita(A,B,13,6.5,0xc9c2ae);continue;}
  if(K==4){Tabanlar.Cita(A-FVector(0,0,140),B-FVector(0,0,140),48,170,0x8b8984);}
  if(K==1 || K==7)
  {
   Y.Cita(A,B,26,39,0x968c7e);
   Y.Cita(A+FVector(0,0,39),B+FVector(0,0,39),32,41,0x526038);
  }
  if(K==3)
  {
   Kabuk.Cita(A,B,43,388,0xb8b1a0);
   Kabuk.Cita(A+FVector(0,0,388),B+FVector(0,0,388),52,17,0x726d61);
  }
  if(K==9 || K==10)
  {
   bool Liman=K==9;
   double H=Liman?184:128;
   Y.Cita(A,B,21,26,Liman?0x92806e:0x7d8084);
   for(double T:{38.,H})Y.Cita(A+FVector(0,0,T),B+FVector(0,0,T),7,7,0x9a9ea3);
   int N=FMath::CeilToInt(L/21);
   for(int I=0;I<N;I++)
   {
    FVector Q=FMath::Lerp(A,B,double(I)/N);
    if(Liman && I%14==0)
    {
     Y.Direk(Q,44,211,0x9e5f48);
     Y.Direk(Q+FVector(0,0,211),51,9,0xcebaa3);
    }
    else Y.Direk(Q+FVector(0,0,24),I%10==0?7:3,H-11,0x888f93);
   }
  }
  if(K==2 || K==5)
  {
   double H=K==2?177:226;
   Y.Cita(A,B,24,33,0x898680);
   for(double T:{47.,H})Y.Cita(A+FVector(0,0,T),B+FVector(0,0,T),8,7,0x46514b);
   int N=FMath::CeilToInt(L/23);
   for(int I=0;I<N;I++)Y.Direk(FMath::Lerp(A,B,double(I)/N)+FVector(0,0,30),I%10==0?9:3,H-22,0x394345);
  }
  if(K==8)
  {
   int N=FMath::CeilToInt(L/145);
   for(int I=0;I<N;I++)Y.Direk(FMath::Lerp(A,B,double(I)/N),16,83,0x575a58);
  }
  Engel(K==3?"Duvar":"Sinir",(A.X+B.X)*.5,(A.Y+B.Y)*.5,L*.5+3,K==3?23:10,K==3?410:K==5?245:140,(B-A).Rotation().Yaw);
 }
 // No sites or units behind this single closed perimeter.
 auto& D=DuvarKapi[0];
 FVector Door=P(D,11),Axis=-Yon(D[2]*.01);
 Kabuk.Cita(Door-Axis*260,Door+Axis*260,33,390,0x606761);
 Engel("Duvar",Door.X,Door.Y,260,22,405,D[2]*.01);
 Koy("Levha1",Door+Sag(Axis)*24+FVector(0,0,191),D[2]*.01-90);
 const uint32 CepheRenk[]={0xc8c0af,0xbaa88e,0x83968b,0xc6a08a,0xceaf68,0xe1d5b4,0xbca89b,0xd2c9b7};
 const uint32 Arka[]={0xae9e90,0x98908a,0xc0b5a5,0xb2a998,0x928b79};
 int KatSay=0;
 for(auto& B:Yapi)
 {
  const double Boy=B[2],Kat=(Boy-395)/(B[3]-1);
  const bool Far=B[5]!=0;
  const int Tip=B[4];
  uint32 Ton=Far?Arka[R.RandRange(0,4)]:CepheRenk[Tip];
  FParsel& Katman=Far?Ufuk:Kabuk;
  for(int J=0;J<B[1];J++)
  {
   auto& E=Cephe[B[0]+J];
   FVector A=P(E,7),V=P(E+2,7),U=(V-A).GetSafeNormal(),N=-Sag(U);
   const double L=FVector::Dist2D(A,V);
   if(L<1)continue;
   FVector M=(A+V)*.5;
   Katman.Dort(A,V,P(E+2,Boy),P(E,Boy),Ton);
   FParsel& Cam=Pencereler.FindOrAdd(FIntPoint(FMath::FloorToInt(M.X/12800),FMath::FloorToInt(M.Y/12800)));
   if(Far)
   {
    // Horizontal window strips in the second row, before the skyline.
    if(B[5]==2)
    {
     const FVector N0=N*5;
     int Sira=FMath::Max(2,int(L/330));
     for(int K=0;K<B[3];K++)
     {
      FVector Z=N0+FVector(0,0,110+K*Kat);
      Cam.Dort(A+Z+U*56,V+Z-U*56,V+Z-U*56+FVector(0,0,148),A+Z+U*56+FVector(0,0,148),K==0?0x495057:0x65727a);
      for(int I=1;I<Sira;I++)
      {
       FVector W=FMath::Lerp(A,V,double(I)/Sira)+Z+N0;
       Cam.Dort(W-U*39,W+U*39,W+U*39+FVector(0,0,150),W-U*39+FVector(0,0,150),Ton);
      }
      if(K%2==0)
      {
       FVector O=Z-FVector(0,0,49);
       Cam.Cita(A+O+U*29,V+O-U*29,92,25,0xd8cdb7);
      }
     }
    }
    else if(J<4 && M.X>-71000 && M.Y>-74000 && M.Y<23000)
     for(int K=0;K<B[3];K++)
     {
      FVector Z=N*4+FVector(0,0,140+K*Kat);
      Cam.Dort(A+Z+U*128,V+Z-U*128,V+Z-U*128+FVector(0,0,135),A+Z+U*128+FVector(0,0,135),0x6d7272);
     }
    continue;
   }
   Engel("Bina",M.X,M.Y,L*.5+2,9,Boy,U.Rotation().Yaw);
   FVector Z(0,0,Boy-18);
   Cam.Cita(A+Z,V+Z,26,28,0xccc3ad);
   if(!E[4])
   {
    if(L>400 && L<3500)
     for(int K=1;K<B[3];K++)
     {
      const FVector O=N*4+FVector(0,0,395+Kat*(K-1)+85);
      for(double T=184;T<L-125;T+=317)
      {
       FVector W=A+U*T+O;
       Cam.Dort(W-U*78,W+U*78,W+U*78+FVector(0,0,149),W-U*78+FVector(0,0,149),0x52626a);
      }
     }
    continue;
   }
   int Sayi=FMath::Clamp(FMath::RoundToInt(L/(Tip>=4?295.:342.)),1,40);
   double Gen=L/Sayi;
   int Magaza=R.RandRange(0,9);
   for(int I=0;I<Sayi;I++)
   {
    FVector Q=A+U*(Gen*(I+.5));
    const double Yaw=N.Rotation().Yaw;
    int Dukkan=I==Sayi/2 && Sayi>2?10:I%2==1?11+(I+Magaza)%3:(Magaza+I*3)%10;
    bool Cadde=Q.X<-6500 && Q.X>-12200 && Q.Y<6600 && Q.Y>-26200 && Izmir::Yaya(Q+N*339);
    if(Cadde && I==0)Dukkan=Magaza%3==0?4:Magaza%3==1?1:8;
    Koy(FString::Printf(TEXT("Dukkan%d"),Dukkan),Q+FVector(0,0,9),Yaw,{1,Gen/320,1},99);
    if(Cadde && Gen>=268 && (Dukkan==1 || Dukkan==4 || Dukkan==8))
    {
     FVector Aksam=Q+N*132+FVector(0,0,11);
     if(Izmir::Iceride(Aksam))Koy("Kafe",Aksam,Yaw,FVector(1),73);
    }
    for(int K=1;K<B[3];K++)
    {
     int Model=Tip<4 && K%4==1 && (I+J)%3==0?8+(Tip%2):Tip;
     Koy(FString::Printf(TEXT("Kat%d"),Model),Q+FVector(0,0,388+Kat*(K-1)),Yaw,{1,Gen/320,Kat/300},123);
     ++KatSay;
    }
   }
  }
 }
 for(auto& T:Cati)
 {
  static const uint32 CatiTonu[]={0x948f85,0x9c8778,0x976558,0xb5aea0,0x8e7c70};
  Kabuk.Yuz(P(T,T[6]),P(T+2,T[6]),P(T+4,T[6]),T[6]<1100?0x996956:CatiTonu[T[6]%5]);
 }
 for(auto& T:Agac)
 {
  bool Palm=T[3]!=0;
  Koy(Palm?"Sokak/Palmiye":"Cinar",P(T,12),R.FRandRange(-180,180),FVector(T[2]*.01*(Palm?.92:1)),Palm?240:145);
  if(Izmir::Iceride(P(T)))Engel("Agac",T[0],T[1],13,13,420);
 }
 for(auto& D0:Saksilik)
 {
  FVector Q=P(D0,17),X=Yon(D0[2]*.01),Y=Sag(X);
  auto& Kutu=Detayli(Q);
  Kutu.Cita(Q-X*122,Q+X*122,98,57,0x805c46);
  for(int I=0;I<14;I++)
   Kutu.Cita(Q-X*(114-17*I)-Y*50,Q-X*(114-17*I)+Y*50,2,56,0x4d3e30);
  Kutu.Cita(Q-X*127+FVector(0,0,56),Q+X*127+FVector(0,0,56),107,9,0xa3805a);
  Kutu.Cita(Q-X*117+FVector(0,0,65),Q+X*117+FVector(0,0,65),87,15,0x4f6238);
  Koy("Sokak/Palmiye",Q+FVector(0,0,64),D0[2]*.01,FVector(.53),240);
  Engel("Saksi",D0[0],D0[1],123,49,82,D0[2]*.01);
 }
 for(auto& D0:Fener)
 {
  FVector A=P(D0,15);
  FParsel& Y=Detayli(A);Y.Direk(A,11,520,0x485054);
  Y.Cita(A+FVector(-36,0,520),A+FVector(36,0,520),32,9,0xd6d2be);
  Engel("Direk",A.X,A.Y,7,7,542);
 }
 // The station, clock and three independent gate profiles are built in Blender.
 const FVector Gar(-29570,-13000,13);
 Koy("Gar",Gar,-10,FVector(1),650);
 for(int I=0;I<3;I++)
 {
  auto& K=Kapi[I];
  double Rot=180+K[2]*.01;
  Koy(I==0?"Lozan":I==1?"Montro":"Eylul",P(K,13),Rot,FVector(1),500);
 }
 Koy("Parasut",{-40915,-46732,13},0,FVector(1),1050);
 for(auto& T:Goz)
 {
  FVector X=Yon(T[2]),Y=Sag(X);
  for(int S:{-1,1})Isaret.Cita(P(T,15.5)+Y*(S*124)-X*237,P(T,15.5)+Y*(S*124)+X*237,6,1,0xdad6bd);
 }
 const TCHAR* Modeller[]={TEXT("Sokak/OtoInci"),TEXT("Sokak/OtoDenim"),TEXT("Sokak/OtoVisne"),TEXT("Sokak/OtoTaksi")};
 for(auto& T:Araba)
 {
  Koy(Modeller[T[3]],P(T,14),T[2],FVector(.94),210);
  Engel("Park",T[0],T[1],206,86,133,T[2]);
 }
 int I=0;
 for(auto& T:Giris)
 {
  const FVector Q=P(T,15),X=-Yon(T[2]*.01),Y=Sag(X);
  const FVector V=Q+Y*238;
  const double Rot=T[2]*.01;
  if(I!=1)Koy("Levha0",V+FVector(0,0,260),Rot,FVector(1.08));
  if(I!=1)Koy("Levha0",V+FVector(0,0,260),Rot+180,FVector(1.08));
  if(I!=1)Isaret.Direk(V,11,231,0x4b5256);
  Isaret.Direk(Q-Y*218,32,114,0xe7e2cb);
  for(int J=0;J<11;J++)Isaret.Direk(Q-Y*218+FVector(0,0,112+J*24),10,24,J%2?0xf2ebce:0xc1352a);
  if(I<4)
  {
   FVector S=Q+X*55-Y*391;
   Koy("Kulube",S,Rot);
   Engel("Kulube",S.X,S.Y,108,113,270,Rot);
   if(I==1)
   {
    Koy("Levha0",S+Y*642-X*233+FVector(0,0,384),Rot,FVector(1.6));
    Isaret.Cita(S-Y*110+FVector(0,0,376),S+Y*712+FVector(0,0,376),448,24,0x505354);
    for(int F:{0,1})Isaret.Direk(S+Y*(F*680),18,376,0x424447);
   }
  }
  for(int J:{-1,1})
  {
   FVector A=Q+Y*(107*J)+FVector(0,0,2),U=X*J;
   Isaret.Cita(A-U*84,A+U*84,14,1,0xe2e0d5);
   for(int S:{-1,1})Isaret.Cita(A+U*84,A+U*25+Y*(40*S),14,1,0xe2e0d5);
  }
  I++;
 }
 // Direction signs are mounted beside, never in, the travel lane.
 auto Levha=[&](FVector Q,int Id,double Rot)
 {
  Isaret.Direk(Q,8,278,0x515254);
  Koy(FString::Printf(TEXT("Levha%d"),Id),Q+FVector(0,0,289),Rot);
 };
 Levha({-8930,-1500,14},3,84);Levha({-9970,-11100,14},3,-96);
 Levha({-31710,351,14},2,-43);Levha({-28860,-15200,14},4,102);
 // Public cycle lane to the port and long curbside paint.
 for(auto& E:Kenar)
 {
  if(E[7] || E[2]==10 || E[3]<305 || E[6]<1050)continue;
  FVector A=Izmir::Nokta(E[0]),B=Izmir::Nokta(E[1]);
  if(E[0]>E[1] && E[3]!=335)continue;
  FVector X=(B-A).GetSafeNormal(),Y=Sag(X);
  if(A.Y>0 && A.X<-30000 && B.X<-30000 && (B.X>A.X))continue;
  for(double S=320;S<E[6]-450;S+=520)
   Isaret.Cita(A+X*S+FVector(0,0,15),A+X*(S+210)+FVector(0,0,15),11,.65,0xdbd7bf);
 }
 Tabanlar.Kur(this,Mat,0,false);Kabuk.Kur(this,Mat,0,true);Ufuk.Kur(this,Mat,0,false);
 Isaret.Kur(this,Mat,0,false);
 for(auto& Tile:SokakDetay)Tile.Value.Kur(this,Mat,Plan?0:17500,false);
 for(auto& Tile:Pencereler)Tile.Value.Kur(this,Mat,Plan?0:29700,false);
 for(auto& It:Paket)
 {
  FString Ad=It.Key;
  FString Asset=Ad.Contains(TEXT("/"))?Ad:TEXT("Genis/")+Ad;
  auto* Mesh=LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/")+Asset+TEXT(".")+FPaths::GetCleanFilename(Asset)));
  if(!ensure(Mesh))continue;
  UInstancedStaticMeshComponent* G=It.Value.Num()>60?
   NewObject<UHierarchicalInstancedStaticMeshComponent>(this):NewObject<UInstancedStaticMeshComponent>(this);
  G->SetupAttachment(RootComponent);G->SetStaticMesh(Mesh);
  G->SetGenerateOverlapEvents(false);G->SetCanEverAffectNavigation(false);
  G->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  G->SetAffectDistanceFieldLighting(false);G->SetAffectDynamicIndirectLighting(false);
  if(!Plan)G->SetCullDistances(Uzak[Ad]-1800,Uzak[Ad]);
  if(Ad.StartsWith(TEXT("Kat")) || Ad.StartsWith(TEXT("Dukkan")) || Ad.StartsWith(TEXT("Levha")))G->SetCastShadow(false);
  G->AddInstances(It.Value,false,false,false);
  G->RegisterComponent();
 }
 UE_LOG(LogTemp,Display,TEXT("T38 bina=%d katModul=%d arac=%d yaya=%d karo=%d"),int(UE_ARRAY_COUNT(Yapi)),KatSay,int(UE_ARRAY_COUNT(Araba)),int(UE_ARRAY_COUNT(Yuruyus)),SokakDetay.Num());
}
