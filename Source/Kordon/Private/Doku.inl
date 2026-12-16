// Short-range furnishings. Esnaf.inl is generated against the actual road,
// stop approaches, tree trunks, entrance bays and pedestrian splines.
const TCHAR* Parcalar[]={TEXT("Kafe"),TEXT("Menu"),TEXT("SaksiEv"),TEXT("MotorEv"),TEXT("SkuterEv"),
 TEXT("Pano"),TEXT("Konteyner"),TEXT("Oturma0"),TEXT("Oturma1"),TEXT("Sofra"),TEXT("Fincan")};
for(auto& D0:Esya)Koy(Parcalar[D0[3]],P(D0,D0[4]),D0[2]*.01,FVector(1),(D0[3]<3 || D0[3]>8)?51:77);
FRandomStream Iz(38157);
// Worn patches are fans of unequal wedges. No physical seam or height step.
auto Leke=[&](FParsel& F,FVector O,FVector X,FVector Y,uint32 Ton,double Gurultu)
{
 FVector Eski=O+X;
 for(int I=1;I<=14;I++)
 {
  double A=I*UE_TWO_PI/14;
  FVector Yeni=O+(X*FMath::Cos(A)+Y*FMath::Sin(A))*(I==14?1.:Iz.FRandRange(1-Gurultu,1.));
  F.Yuz(O,Eski,Yeni,Ton);
  Eski=Yeni;
 }
};
for(auto& D0:Tamir)
{
 const int K=D0[3];
 FVector Q=P(D0,14.63),X=Yon(D0[2]*.01),Y=Sag(X),Z(0,0,1);
 auto& F=Detayli(Q);
 if(K==0)
 {
  for(int I=0;I<3;I++)
  {
   double R0=I==0?41:I==1?36:32;
   Leke(F,Q+Z*(I*.28),X*R0,Y*R0,I==0?0x777570:I==1?0x303132:0x565555,.012);
  }
  for(int I=-3;I<=3;I++)
  {
   FVector A=Q+Z*.63+Y*(I*7);
   double L=FMath::Sqrt(28.*28-49*I*I);
   F.Dort(A-X*L,A+X*L,A+X*L+Y*1.9,A-X*L+Y*1.9,0x353636);
  }
 }
 else if(K==1)
 {
  F.Dort(Q-X*37-Y*25,Q+X*37-Y*25,Q+X*37+Y*25,Q-X*37+Y*25,0x41413f);
  for(int I=-5;I<=5;I++)
  {
   FVector A=Q+X*(I*6)+Z*.29;
   F.Dort(A-Y*22,A+Y*22,A+Y*22+X*3.4,A-Y*22+X*3.4,0x73716b);
  }
 }
 else
 {
  double L=Iz.FRandRange(72,145);
  Leke(F,Q,X*L,Y*61,K==2?0x494b4d:0x60605d,.29);
  FVector A=Q-X*L+Z*.34;
  for(int I=0;I<13;I++)
  {
   FVector B0=A+X*(L*.151)+Y*Iz.FRandRange(-18,18);
   F.Dort(A,B0,B0+Y*2.34,A+Y*1.78,0x3b3b3c);
   A=B0;
  }
 }
}
int Budak=0;
for(auto& T:Agac)
{
 if(Budak<int(UE_ARRAY_COUNT(Budama)) && &T-Agac==Budama[Budak][0] && !Budama[Budak++][1])continue;
 if(T[0]<-25200 || T[0]>-500 || T[1]<-36100)continue;
 FVector Q=P(T,18.67);
 if(!Iceride(Q))continue;
 auto& F=Detayli(Q);
 Leke(F,Q,{53,0,0},{0,52,0},0x5f513f,.11);
 for(int I=0;I<8;I++)
 {
  double A=UE_TWO_PI*I/8;
  FVector X(FMath::Cos(A),FMath::Sin(A),0);
  F.Cita(Q+X*46-Sag(X)*18,Q+X*46+Sag(X)*18,9,5,0x887e70);
 }
}
// Kordon. Avoid both protected squares and the paved pier approach.
for(int I=-59;I<232;I+=3)
{
 if(I>109 && I<148)continue;
 double Y=-I*100.;
 FVector O(Kiyi(Y),Y,0);
 auto& F=Detayli(O);
 if(Iz.FRand()<.62)
 {
  FVector Q=O+FVector(32,0,-41);
  Leke(F,Q,{0,119,0},{0,0,17},0x54614c,.46);
  Leke(F,O+FVector(-3,0,15.68),{22,0,0},{0,86,0},0x938d77,.5);
 }
 if(I%2==0)
 {
  FVector Q(FMath::Lerp(Yol(Y)+1280.,O.X-1540.,double(Iz.FRand())),Y,9.64);
  Leke(F,Q,{118,0,0},{0,157,0},0x777647,.56);
  Leke(F,Q+FVector(0,0,.26),{57,0,0},{0,97,0},0x897953,.46);
 }
}
for(int Y:{3670,200,-3800,-7230,-10300,-15800,-19000,-21500})
{
 Koy((Y/100)%3?"Oturma0":"Oturma1",FVector(Kiyi(Y)-477,Y,12),0,FVector(1),78);
}
