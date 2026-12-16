// Birinci Kordon. Local coordinates are cm, from north to south along the
// wall, then outward towards the bay. Only the clipped Kiyi.inl row is used.
namespace Izmir::T44
{
constexpr uint32 Ivory=0xeeeae0, Ink=0x30343b, Wood=0x482f29, Steel=0x6b7479;
constexpr uint32 Window[]={0x344454,0x536879,0x687987,0x414951,0x879399};
struct FCard
{
 int Code,Axes;
 uint32 Plaster,Fascia;
 int Wear;
};
struct FFacade44
{
 FParsel& Shell;
 FParsel& Fine;
 FVector A,U,N;
 double L;
 FFacade44(FParsel& S,FParsel& D,FVector P,FVector Q):Shell(S),Fine(D),A(P),
 U((Q-P).GetSafeNormal()),N(-U.Y,U.X,0),L((Q-P).Size()){}
 FVector P(double X,double Y,double Z) const {return A+U*X+N*Y+FVector(0,0,Z);}
 // Rectangular section with its rear against the masonry.
 void Box(double X,double Y,double Z,double W,double D,double H,uint32 C,bool Detail=false) const
 {
  auto& M=Detail?Fine:Shell;
  FVector B=P(X-W*.5,Y,Z),E=B+U*W,V=N*D,T(0,0,H);
  M.Dort(E+V,B+V,B+V+T,E+V+T,C);
  M.Dort(B+V,B,B+T,B+V+T,C);
  M.Dort(E,E+V,E+V+T,E+T,C);
  M.Dort(B,B+V,E+V,E,C);
  M.Dort(B+T,E+T,E+V+T,B+V+T,C);
  if(Y>20)M.Dort(B,E,E+T,B+T,C);
 }
 void Panel(double X,double Y,double Z,double W,double H,uint32 C,int Tag=255) const
 {
  const FVector B=P(X-W*.5,Y,Z),E=B+U*W,T(0,0,H);
  Fine.Dort(E,B,B+T,E+T,C,Tag);
 }
 void Rail(double X,double Y,double Z,double W,uint32 C,int Pitch=17) const
 {
  for(double H:{12.,91.,106.})Box(X,Y,Z+H,W,6,5,C,true);
  const int Count=FMath::CeilToInt(W/Pitch);
  for(int I=0;I<=Count;++I)Panel(X-W*.5+I*W/Count,Y+3,Z+5,3.5,101,C);
 }
 void Fan(double X,double Y,double Z) const
 {
  Box(X,Y,Z,79,36,55,0xdad8cd,true);
  const FVector Q=P(X-10,Y+37,Z+27),V(0,0,1);
  auto Rim=[&](double Angle){return Q+(U*FMath::Cos(Angle)+V*FMath::Sin(Angle))*21;};
  for(int I=0;I<12;++I)Fine.Yuz(Q,Rim(I*UE_PI/6),Rim((I+1)*UE_PI/6),0x50555b);
  for(int I=-3;I<=3;++I)Panel(X-10+I*5,Y+38,Z+10,1.6,34,0xbfbfb8);
  Panel(X+26,Y+37,Z+38,14,6,0x466986);
  Box(X,Y,Z-6,84,39,4,Steel,true);
 }
 void Historic(bool Stone) const
 {
  const double H=Stone?900:750,Floor=Stone?488:367,W=L/3;
  const uint32 C=Stone?Ivory:Wood;
  Panel(L/2,1,0,L,H,Stone?0xb8ae99:0xf1eee5,Stone?112:255);
  if(Stone)
  {
   Box(L/2,0,0,L,15,132,0xd7d6cd);
   for(int J=0;J<3;++J)
   {
    double X=W*(J+.5);
    Panel(X,17,27,98,78,Ink);
    for(int K=-3;K<=3;++K)Panel(X+K*12,19,27,3,78,Steel);
   }
  }
  for(double Z:{Floor-15,H-34,H-12})Box(L/2,0,Z,L+5,Z==H-12?49:26,14,C);
  for(int J=0;J<3;++J)
  {
   const double X=W*(J+.5);
   for(int F=0;F<2;++F)
   {
    const double Z=F?Floor+44:Stone?174:65;
    Box(X,0,Z-14,W*.66,23,260,C);
    Panel(X,24,Z,W*.55,229,Stone?0x80898a:0x895540);
    for(int I=0;I<21;++I)Panel(X,25,Z+6+I*10,W*.54,2,Stone?0xacaeaa:Wood);
    Panel(X,26,Z,6,231,C);
    Box(X,0,Z+235,W*.74,30,11,C);
    Box(X,0,Z-20,W*.74,31,10,C);
   }
  }
  const double X=Stone?W*.61:L*.49,BW=Stone?W*1.18:L*.47;
  Box(X,0,Floor-8,BW,109,H-Floor-30,C);
  for(int J=-1;J<=1;++J)
  {
   double R=X+J*BW*.302;
   Panel(R,110,Floor+58,BW*.255,H-Floor-155,Stone?0x9cabad:0x795045);
   Panel(R,111,Floor+58,5,H-Floor-155,C);
   Panel(R,111,H-157,BW*.255,5,C);
   for(int S:{-1,1})Panel(R+S*BW*.13,111,Floor+40,4,H-Floor-109,Stone?0xc5c0ad:Ink);
   Panel(R,110,Floor+5,BW*.25,39,Stone?0xccc7bc:0x67453c);
  }
  for(int S:{-1,1})
  {
   const double R=X+S*(BW*.5-16);
   const FVector Q=P(R,5,Floor-110),D=P(R,98,Floor-9);
   for(int J:{-1,1})Fine.Dort(Q+U*(J*6),D+U*(J*6),D+U*(J*6)+FVector(0,0,15),Q+U*(J*6)+FVector(0,0,15),C);
   Box(R,0,Floor-30,18,105,21,C,true);
  }
  Box(X,0,H-54,BW+24,127,16,C);
  if(Stone)
  {
   Box(W*1.63,0,Floor-16,W*.79,85,15,Ivory);
   Rail(W*1.63,78,Floor,W*.76,Ink,10);
   Rail(L/2,5,H,L,Ivory,14);
  }
  else Rail(L/2,39,13,L-4,Ink,12);
 }
 void Elevation(FCard Card,bool Side=false) const
 {
  const int Id=Card.Code;
  check(Id>2);
  const int Groups=Side?FMath::Max(1,FMath::RoundToInt(L/365)):Card.Axes;
  const double Bay=L/Groups;
  const uint32 Base=Card.Plaster;
  const bool Band=Id==3 || (Side && Id!=11 && Id!=10);
  const double Deep=Band?13:Id==91?65:Id==4 || Id==14?162:122;
  const bool Grid=Id==10 || Id==17 || Id==152;
  const uint32 Trim=Id==20 || Id==92?Ink:Ivory;
  Box(L/2,0,0,L,9,386,Id==6 || Id==163 || Id==12?0x444646:Steel);
  const int Shops=FMath::Max(2,FMath::RoundToInt(L/188));
  for(int I=0;I<Shops;++I)
  {
   const double W=L/Shops,X=W*(I+.5);
   Panel(X,10,22,W-10,288,Window[(I+Id)%4]);
   Panel(X,11,36,W-13,98,0x27313a);
   Box(X-W/2+5,9,12,9,15,332,Ink,true);
   Panel(X,13,262,W,6,Ivory);
   if(I==0)Panel(X+W*.32,15,82,4,86,Ivory);
   if(Id==3 && I<Shops-1)
   {
    Panel(X,15,13,W,302,0xe3ab25);
    for(int K=0;K<27;++K)Panel(X,16,17+K*11,W,2,0x916e27);
   }
   if(Id==153)for(int K=1;K<13;++K)Panel(X-W*.5+K*W/13,17,23,3,248,Ink);
  }
  Box(L/2,0,320,L,40,63,Card.Fascia);
  Box(L/2,0,310,L,56,9,Id==162?0xb63d26:Trim,true);
  if(Id==20)
  {
   Panel(115,16,11,205,300,0x192028);
   for(int J=0;J<4;++J)Panel(115,17,296-J*11,190-J*25,4,Steel);
  }
  if(Id==11 || Id==12 || Id==19)
   for(int J=0;J<13;++J)Panel(L*.31+J*L*.029,41,337,10+J%3*5,28,J%3?Ivory:0x4980af);
  for(int F=0;F<7;++F)
  {
   const double Z=395+305*F;
   Box(L/2,0,Z-12,L,Deep+8,20,Base);
   Box(L/2,Deep,Z-9,L,10,5,Card.Wear>1?0x998d7c:0xbab7ae,true);
   for(int J=0;J<Groups;++J)
   {
    const int Seed=Id*31+J*13+F*7;
    const double X=Bay*(J+.5),W=Bay-24,D=Deep-(Id==92 && J?42:0);
    const bool Shut=!Band && (Grid || (Id==6 && F<3) || (Id==92 && F%3==1) ||
     (Id==163 && !J) || (Seed%7==2 && Id!=14));
    const bool Enclosed=Id==11 || Id==19 || ((Id==8 || Id==13 || Id==163) && Seed%3==0);
    const double Y=Band?8:Enclosed?D-14:4;
    const double Sill=Band?94:16;
    Box(X,Y-4,Z+Sill,W,6,268-Sill,Window[Seed%5]);
    const int Panes=FMath::Max(3,FMath::RoundToInt(W/105));
    for(int I=0;I<=Panes;++I)Panel(X-W/2+I*W/Panes,Y+4,Z+Sill,7,269-Sill,Trim);
    Panel(X,Y+5,Z+221,W,7,Trim);
    if(!Band)
    {
     Box(X-Bay/2+8,0,Z,15,D*.88,289,Base);
     if(Shut)
     {
      const double Height=Grid || Id==6?264:85+Seed%4*44;
      const uint32 Shade=Id==10?(F<4?0xa0644d:0xab7853):Id==17?((J+F/2)%3?0xae7848:0x894939):
       Id==92 || Id==152?0xbc9052:Id==6 || Id==7?0x885447:0xbdb39e;
      const double Edge=D-11;
      Panel(X,Edge,Z+279-Height,W,Height,Shade);
      for(int K=1;K<Height/12;++K)Panel(X,Edge+1,Z+279-12*K,W,2.1,0x70523f);
      for(int K=-1;K<=1;++K)Panel(X+W*K*.253,Edge+2,Z+279-Height,6,Height,Ivory);
     }
     if(Id==12)Box(X,D-15,Z+9,Bay,18,91,0x858b7b);
     else if(Id==4 || Id==14 || Id==13 || Id==18 || Id==20 || (Id==6 && F>=3) || Enclosed)
     {
      Panel(X,D,Z+12,W,91,Id==14?0x78a7c1:Enclosed?Window[Seed%3]:0x9cadb1);
      for(int K=-1;K<=1;++K)Panel(X+K*W*.33,D+1,Z+12,5,92,Trim);
     }
     else Rail(X,D,Z,W,Id==91 || Id==92 || (Id==161 && F<3)?Ink:Ivory,Id==91?10:18);
     Box(X,D,Z+106,Bay,6,6,Trim,true);
     if(Id==91)for(int K=-2;K<=2;++K)
     {
      double R=X+K*W/5;
      for(int S:{-1,1})Fine.Dort(P(R,D+8,Z+49),P(R+S*17,D+8,Z+71),P(R+S*17,D+8,Z+76),P(R,D+8,Z+54),Ink);
     }
     if(Id==18 && (F+J)%3==0)
     {
      Fine.Dort(P(X-W/2,20,Z+262),P(X+W/2,20,Z+262),P(X+W/2,D+35,Z+211),P(X-W/2,D+35,Z+211),0xcdaf7b);
      Panel(X,D+35,Z+190,W,23,0xc4ae8a);
     }
    }
    if(!Side && ((Id==3 && (J+F)%2==0) || (!Grid && J==0 && Seed%3!=0)))
     Fan(X-W/2+38,D+10,Z+177);
    if(Card.Wear && Seed%3!=0)for(int I=0;I<Card.Wear*2;++I)
     Panel(X-W*.39+I*5,Deep+9,Z-12,4,3+(Seed+I*3)%12,0xa5967f);
   }
  }
  Box(L/2,0,2518,L,Deep+18,23,Base);
  Box(L/2,0,2541,L,26,Id==3?22:41,Base);
  Box(L/2,0,Id==3?2563:2582,L,30,6,Steel,true);
 }
};
// Each index identifies the first edge of a part, then its street face and
// optional return. 91,92 = 09a,b. 152,153 = 15b,c. 161..163 = 16a..c.
struct FRow {int Start,Front,Return; FCard Main;};
constexpr FRow Rows[]={
 {0,2,1,{3,2,0xe4e5e1,0xe9b31d,2}},
 {4,4,-1,{8,2,0xe8e6df,0x233653,1}},
 {9,11,-1,{91,2,0xece9df,Ink,2}},
 {13,13,14,{7,2,0xe9e5d8,0x712738,1}},
 {17,20,-1,{92,2,0xe1d7bf,0x5a5148,2}},
 {21,24,23,{10,3,Ivory,0x295078,2}},
 {25,25,26,{152,2,0xd4cab7,0x263550,2}},
 {28,31,-1,{153,2,0xe5e4de,0xa6a6a0,1}},
 {33,35,-1,{161,2,0xe9e5d9,0x375b72,0}},
 {37,39,-1,{162,2,0xe0dfd6,0xe9b634,1}},
 {41,43,-1,{163,2,0xd4bea1,Ink,2}},
 {45,47,-1,{17,4,Ivory,0x483b34,1}},
 {49,51,-1,{18,2,0xe4e0d5,0x275244,1}},
 {53,55,-1,{19,3,0xd4d6d2,0x385777,0}},
 {57,59,-1,{20,2,0xdad3bf,Ink,2}},
 {61,63,61,{6,3,0xe4dbca,0x383436,1}},
 {65,65,69,{12,2,0x858b7b,Ink,2}},
 {70,70,71,{11,3,0xdcd6c7,0x4368a4,1}},
 {74,75,76,{11,3,0xdcd6c7,0x4368a4,1}},
 {77,80,-1,{1,3,0xb8ae99,Ivory,0}}
};
void Terrace(FFacade44& B,int I)
{
 const uint32 Fabric[]={Ink,0,0x732536,0x253e5b,0xe4e1d9,0,0x305983,0,0,Ink,Ivory,0,Ink,0x385673,Ink,0xd2cab7,0x514f48};
 const uint32 C=Fabric[I],Metal=I==10 || I==4?Ivory:Ink;
 const double W=B.L;
 B.Box(W/2,-920,300,W,920,17,C);
 B.Box(W/2,-920,317,W,919,6,0xc4bdb1);
 B.Box(W/2,-9,268,W,13,39,C);
 B.Box(W/2,-6,16,W,9,80,0x40505a);
 B.Box(W/2,-6,96,W,10,23,C);
 const int Bays=FMath::Max(3,FMath::RoundToInt(W/220));
 for(int J=0;J<=Bays;++J)
 {
  const double X=J*W/Bays;
  B.Box(X,-8,10,10,14,298,Metal);
  B.Box(X,-910,280,10,911,11,Metal,true);
  if(J==Bays)break;
  if(I==3 || I==16 || (I==2 && J%2==0))
   B.Panel(X+W/(2*Bays),1,120,W/Bays-10,147,I==3?0xbab7ac:0x647684);
  else B.Panel(X+W/(2*Bays),1,248,W/Bays-10,5,Metal);
 }
 for(double X:{5.,W-5})
 {
  B.Box(X,-920,11,10,920,103,0x43535d);
  for(int J=1;J<=5;++J)B.Box(X,-J*181,12,10,10,295,Metal);
 }
 // Stitched valance and unbranded striped canopy on the glass kiosk.
 if(I==6 || I==13 || I==10)
 {
  const int Stripes=FMath::CeilToInt(W/32);
  for(int J=0;J<Stripes;++J)
  {
   const double A=J*W/Stripes,E=(J+1)*W/Stripes;
   const uint32 Stripe=J%2?C:(I==10?0xc3c7c9:0x66849a);
   B.Fine.Dort(B.P(A,0,310),B.P(E,0,310),B.P(E,62,283),B.P(A,62,283),Stripe);
   B.Panel((A+E)/2,62,264,E-A,19,Stripe);
  }
 }
 // Tables and seats follow the existing seated pedestrian pitch.
 for(int J=0;J<5;++J)for(int K=0;K<3;++K)
 {
  const double X=50+W*J/5,Y=-170-K*242;
  B.Box(X,Y-40,77,70,80,7,I==14?Ivory:0x926342,true);
  B.Box(X,Y-5,12,10,10,65,Ink,true);
  for(int S:{-1,1})
  {
   const uint32 Chair=I==9?0xe0ab32:0x805437;
   B.Box(X,Y+54*S-17,49,38,34,7,Chair,true);
   B.Box(X,Y+69*S,12,36,6,75,Chair,true);
  }
 }
}
}

void AKuryeSokak::KordonCepheleri(const double (*Kenarlar)[4],int Adet,const double (*Kafeler)[2],int KafeAdet)
{
 using namespace Izmir::T44;
 check(Adet==81 && KafeAdet==17);
 auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Genis/Yuzey.Yuzey"));
 Izmir::FParsel Mass[4],Detail[4];
 int Walls=0;
 for(int I=0;I<UE_ARRAY_COUNT(Rows);++I)
 {
  const auto& Row=Rows[I];
  const int End=I+1<UE_ARRAY_COUNT(Rows)?Rows[I+1].Start:Adet;
  const int Tile=FMath::Clamp(int((6500-Kenarlar[Row.Front][1])/7600),0,3);
  auto& M=Mass[Tile];
  auto& D=Detail[Tile];
  const FVector Origin(Kenarlar[Row.Start][0],Kenarlar[Row.Start][1],0);
  for(int J=Row.Start;J<End;++J)
  {
   const auto& E=Kenarlar[J];
   const FVector A(E[2],E[3],0),B(E[0],E[1],0);
   check((FVector(Kenarlar[J+1<End?J+1:Row.Start][0],Kenarlar[J+1<End?J+1:Row.Start][1],0)-A).Size()<1);
   auto Wall=[&](FVector P,FVector Q,double Height,uint32 Color)
   {
    const FVector V(0,0,Height),Mid=(P+Q)*.5;
    M.Dort(Q,P,P+V,Q+V,Color);
    Engel("Bina",Mid.X,Mid.Y,(P-Q).Size()*.5+1,10,Height,(Q-P).Rotation().Yaw);
    ++Walls;
   };
   if(I==19)
   {
    // The low pair shares a single OSM perimeter. Continue the height
    // change across the rear and close the exposed party wall.
    auto Point=[&](int K){return FVector(Kenarlar[K][0],Kenarlar[K][1],0);};
    const FVector Front=FMath::Lerp(Point(77),Point(80),.53);
    const FVector Back=FMath::Lerp(Point(78),Point(79),.53);
    if(J==78){Wall(A,Back,750,Ivory);Wall(Back,B,900,0xb8ae99);}
    else if(J==80)
    {
     Wall(A,Front,900,0xb8ae99);Wall(Front,B,750,0xf1eee5);
     FFacade44(M,D,A,Front).Historic(true);
     FFacade44(M,D,Front,B).Historic(false);
     FVector H(0,0,900),Lo(0,0,750);
     M.Dort(A+H,Front+H,Back+H,Point(78)+H,0xc2b7a4);
     M.Dort(Front+Lo,B+Lo,Point(79)+Lo,Back+Lo,0x856254);
     M.Dort(Front+Lo,Back+Lo,Back+H,Front+H,0xb8ae99);
    }
    else Wall(A,B,J==77?900:750,J==77?0xb8ae99:Ivory);
    continue;
   }
   Wall(A,B,2530,Row.Main.Plaster);
   const FVector Roof(0,0,2530);
   M.Yuz(Origin+Roof,B+Roof,A+Roof,0xb9b4a9);
   if(J==Row.Return)
   {
    auto Card=Row.Main;
    if(I==16)Card={14,2,0xe8e8df,Ivory,1};
    if(I==0)Card={4,2,0xedebe1,Ink,0};
    FFacade44(M,D,A,B).Elevation(Card,true);
   }
   if(J!=Row.Front)continue;
   if(I==0)
   {
    const FVector Cut=FMath::Lerp(A,B,.41);
    FFacade44(M,D,A,Cut).Elevation(Row.Main);
    FFacade44(M,D,Cut,B).Elevation({4,2,0xedebe1,Ink,0});
   }
   else if(I==16)
   {
    const FVector P=FMath::Lerp(A,B,.235),Q=FMath::Lerp(A,B,.715);
    FFacade44(M,D,A,P).Elevation(Row.Main);
    FFacade44(M,D,P,Q).Elevation({13,5,0xe5d9d0,Ink,1});
    FFacade44(M,D,Q,B).Elevation({14,2,0xe8e8df,Ivory,1});
   }
   else FFacade44(M,D,A,B).Elevation(Row.Main);
  }
 }
 for(int I=0;I<KafeAdet;++I)
 {
  if(Kafeler[I][1]<=Kafeler[I][0])continue;
  double A=-100*Kafeler[I][0],B=-100*Kafeler[I][1],X=Yol((A+B)/2)-(I==4?523:444);
  const int Tile=FMath::Clamp(int((6500-A)/7600),0,3);
  FFacade44 Frame(Mass[Tile],Detail[Tile],{X,A,0},{X,B,0});
  Terrace(Frame,I);
 }
 int Triangles=0;
 for(int I=0;I<4;++I)
 {
  Mass[I].Kur(this,Mat,0,true);
  Detail[I].Kur(this,Mat,15500,false);
  Triangles+=(Mass[I].T.Num()+Detail[I].T.Num())/3;
 }
 UE_LOG(LogTemp,Display,TEXT("T44 Kordon parts=20 cards=23 walls=%d tris=%d"),Walls,Triangles);
}
