// t41 gerçekçilik: zemin kusurları ve şantiyeler. MahalleKur içinden, Doku.inl öncesinde eklenir.
// Hiçbir kusur çarpışma eklemez; motor yüksekliği AKuryeSokak::Zemin ile analitik kalır.
// Tablolar Scripts/t41_sehir.py çıktısıdır (T41Veri.inl).
FParsel Santiyeler;
TMap<FIntPoint,FParsel> HasarKaro;
auto Hasarli=[&](FVector Q)->FParsel&{return HasarKaro.FindOrAdd(FIntPoint(FMath::FloorToInt(Q.X/12800),FMath::FloorToInt(Q.Y/12800)));};
// Kenarı düzensiz yelpaze. Gurultu 0 ile 1 arası; Etiket malzeme kolunu seçer.
auto Yelpaze=[&](FParsel& F,FRandomStream& Z,FVector O,FVector X,FVector Y,uint32 Ton,double Gurultu,int Etiket,int Dilim=14)
{
 FVector Ilk=O+X*Z.FRandRange(1-Gurultu,1.),Onceki=Ilk;
 for(int I=1;I<=Dilim;I++)
 {
  const double A=I*UE_TWO_PI/Dilim;
  const FVector Yeni=I==Dilim?Ilk:O+(X*FMath::Cos(A)+Y*FMath::Sin(A))*Z.FRandRange(1-Gurultu,1.);
  F.Yuz(O,Onceki,Yeni,Ton,Etiket);
  Onceki=Yeni;
 }
};
// Kenarları 35-45 cm'de bir oynatılmış dikdörtgen: asfalt yaması ve kapatılmış kazı izi.
auto Yama=[&](FParsel& F,FRandomStream& Z,FVector O,FVector X,FVector Y,double L,double W,uint32 Ton,int Etiket,double Pay)
{
 TArray<FVector> Cevre;
 auto KenarEkle=[&](FVector A,FVector B,FVector Dis)
 {
  const int N=FMath::Max(1,FMath::RoundToInt(FVector::Dist(A,B)/40.));
  for(int I=0;I<N;I++)Cevre.Add(FMath::Lerp(A,B,double(I)/N)+Dis*(I?Z.FRandRange(-Pay,Pay):Z.FRandRange(-Pay*.4,0.)));
 };
 const FVector A=O-X*L*.5-Y*W*.5,B=O+X*L*.5-Y*W*.5,C0=O+X*L*.5+Y*W*.5,Dk=O-X*L*.5+Y*W*.5;
 KenarEkle(A,B,-Y);KenarEkle(B,C0,X);KenarEkle(C0,Dk,Y);KenarEkle(Dk,A,-X);
 for(int I=0;I<Cevre.Num();I++)F.Yuz(O,Cevre[I],Cevre[(I+1)%Cevre.Num()],Ton,Etiket);
};
const double TasX=100./1.38*.5,TasY=100./2.17*.5;   // Yuzey gölgelendiricisindeki taş ızgarası
int T41Sayim[10]={};
for(int I=0;I<int(UE_ARRAY_COUNT(Kusur));I++)
{
 const auto& K=Kusur[I];
 const int Tur=K[3];
 FRandomStream Z(K[6]*31+I*7+41);
 ++T41Sayim[Tur];
 const FVector X=-Yon(K[2]),Y=Sag(X);
 if(Tur<=5 || Tur==9)
 {
  const FVector Q=P(K,14.);
  auto& F=Detayli(Q);
  if(Tur==0 || Tur==1)
  {
   // Zift derzi, üstünde farklı tonda yama. Yeni yama koyu, eski yama açık ve kahverengimsi.
   const double L=K[4],W=K[5];
   static const uint32 Tonlar[]={0x3a3c3f,0x414346,0x35373a,0x686a6a,0x5f5b55,0x4a4c4f};
   const uint32 Ton=Tonlar[Z.RandRange(0,Tur?3:5)+(Tur?2:0)];
   Yama(F,Z,Q+FVector(0,0,.14),X,Y,L+7,W+7,0x1b1c1e,26,1.6);
   Yama(F,Z,Q+FVector(0,0,.28),X,Y,L,W,Ton,26,Tur?2.6:2.2);
   if(Tur==0 && Z.FRand()<.3)
   {
    // Üst üste ikinci, daha küçük yama.
    const FVector O2=Q+X*Z.FRandRange(-.3,.3)*L+Y*Z.FRandRange(-.3,.3)*W;
    Yama(F,Z,O2+FVector(0,0,.36),X,Y,L*.42,W*.5,0x1b1c1e,26,1.4);
    Yama(F,Z,O2+FVector(0,0,.44),X,Y,L*.42-6,W*.5-6,Tonlar[Z.RandRange(0,2)],26,2.);
   }
  }
  else if(Tur==2)
  {
   // Atlas: AsphaltDamageSet001 beş parça.
   static const double Hucre[][4]={{0,0,.5,.13},{0,.135,.5,.245},{0,.25,.5,.37},{0,.37,.25,.5},{.25,.37,.5,.5}};
   const double* H=Hucre[K[5]%5];
   const double L=K[4]*.5,W=L*(H[3]-H[1])/(H[2]-H[0]);
   const FVector O=Q+FVector(0,0,.5);
   const int Ton=Z.RandRange(70,112);
   Hasarli(Q).Atlas(O-X*L-Y*W,O+X*L-Y*W,O+X*L+Y*W,O-X*L+Y*W,{H[0],H[1]},{H[2],H[3]},FColor(Ton,Ton,Ton+3));
  }
  else if(Tur==3)
  {
   const double R0=K[4]*.5,U0=.5+.25*(K[5]%2),V0=.25*((K[5]/2)%2);
   const FVector O=Q+FVector(0,0,.55);
   Hasarli(Q).Atlas(O-X*R0-Y*R0,O+X*R0-Y*R0,O+X*R0+Y*R0,O-X*R0+Y*R0,{U0,V0},{U0+.25,V0+.25},FColor(92,88,82));
  }
  else if(Tur==4)
  {
   // Kurumuş birikinti: açık renkli çamur halkası, içinde koyu nem izi.
   const FVector Xa=X*K[4]*.5,Ya=Y*K[5]*.5;
   Yelpaze(F,Z,Q+FVector(0,0,.16),Xa,Ya,0x6e6a61,.22,13);
   Yelpaze(F,Z,Q+FVector(0,0,.3),Xa*.8,Ya*.74,0x3d3f42,.3,26);
  }
  else if(Tur==5)
  {
   const double R0=K[4];
   Yelpaze(F,Z,Q+FVector(0,0,.2),X*R0,Y*R0*Z.FRandRange(.6,1.),0x212224,.38,26,11);
   for(int J=0;J<3;J++)
   {
    const FVector O=Q+X*Z.FRandRange(-2.2,2.2)*R0+Y*Z.FRandRange(-1.6,1.6)*R0+FVector(0,0,.22);
    Yelpaze(F,Z,O,X*R0*.22,Y*R0*.2,0x26272a,.3,26,7);
   }
  }
  else
  {
   const double R0=K[4]*.5;
   const FVector O=Q+FVector(0,0,.34);
   Hasarli(Q).Atlas(O-X*R0-Y*R0,O+X*R0-Y*R0,O+X*R0+Y*R0,O-X*R0+Y*R0,{.5,.5},{1.,1.},FColor(128,128,128));
  }
  continue;
 }
 // Kaldırım taşları: hücre dünya eksenine hizalıdır.
 const double Z0=K[5];
 const FVector Q=P(K,Z0);
 auto& F=Detayli(Q);
 const FVector Ex(TasX-.9,0,0),Ey(0,TasY-.9,0);
 const uint32 Taban=Z0>16?0xaaa499:0xa69e90;
 auto Koyult=[](uint32 R,double C0){return uint32(FMath::Clamp(int((R>>16&255)*C0),0,255))<<16|uint32(FMath::Clamp(int((R>>8&255)*C0),0,255))<<8|uint32(FMath::Clamp(int((R&255)*C0),0,255));};
 if(Tur==6)
 {
  // Eksik taş: kum dolgu, iki kenarında gölge payı.
  const FVector O=Q+FVector(0,0,.22);
  F.Dort(O-Ex-Ey,O+Ex-Ey,O+Ex+Ey,O-Ex+Ey,0x352f28,13);
  const FVector O2=O+FVector(1.6,1.4,.12);
  const FVector Kx=Ex*.93,Ky=Ey*.9;
  F.Dort(O2-Kx-Ky,O2+Kx-Ky,O2+Kx+Ky,O2-Kx+Ky,Z.FRand()<.7?0xa99b7f:0x8f8674,13);
  if(Z.FRand()<.45)
  {
   // Boşlukta kalmış yarım taş.
   const FVector O3=O2+FVector(Z.FRandRange(-12,12),Z.FRandRange(-6,6),.3);
   const FVector Hx=Yon(Z.FRandRange(0,180))*15,Hy=Sag(Hx)*.6;
   F.Dort(O3-Hx-Hy,O3+Hx-Hy,O3+Hx+Hy+FVector(0,0,1.4),O3-Hx+Hy+FVector(0,0,1.4),Koyult(Taban,.86),110);
  }
 }
 else if(Tur==7)
 {
  // Çökmüş ya da kabarmış taş: bir kenarı en çok 2,5 cm yukarıda. Yan yüzler koyu.
  const double Kalk=FMath::Clamp(K[4]*.1,.5,2.5);
  auto Kot2=[&](FVector V){return FVector(0,0,.25+Kalk*FMath::Max(0.,.5+.5*((V|X)/(TasX+TasY))));};
  const FVector A=-Ex-Ey,B=Ex-Ey,C0=Ex+Ey,Dk=-Ex+Ey;
  const uint32 Ton=Koyult(Taban,Z.FRandRange(.84,1.04));
  F.Dort(Q+A+Kot2(A),Q+B+Kot2(B),Q+C0+Kot2(C0),Q+Dk+Kot2(Dk),Ton,110);
  const FVector Kose[]={A,B,C0,Dk};
  for(int J=0;J<4;J++)
  {
   const FVector V0=Kose[J],V1=Kose[(J+1)%4];
   if(Kot2(V0).Z+Kot2(V1).Z<1.1)continue;
   F.Dort(Q+V0,Q+V1,Q+V1+Kot2(V1),Q+V0+Kot2(V0),0x4a463f);
  }
 }
 else
 {
  // Kırık taş: koyulaşmış yüzey, bir iki çatlak, bazen kopmuş köşe.
  const FVector O=Q+FVector(0,0,.2);
  F.Dort(O-Ex-Ey,O+Ex-Ey,O+Ex+Ey,O-Ex+Ey,Koyult(Taban,Z.FRandRange(.8,.95)),110);
  const FVector Orta=O+Ex*Z.FRandRange(-.4,.4)+Ey*Z.FRandRange(-.4,.4)+FVector(0,0,.12);
  const int Kol=Z.RandRange(2,3);
  for(int J=0;J<Kol;J++)
  {
   const double A=J*UE_TWO_PI/Kol+Z.FRandRange(-.5,.5);
   FVector U(FMath::Cos(A),FMath::Sin(A),0);
   const double T=FMath::Min(TasX/FMath::Max(.01,FMath::Abs(U.X)),TasY/FMath::Max(.01,FMath::Abs(U.Y)))-1.2;
   const FVector Uc=Orta+U*T,Yan=Sag(U)*.75;
   F.Dort(Orta-Yan,Uc-Yan*.5,Uc+Yan*.5,Orta+Yan,0x3e3a34);
  }
  if(Z.FRand()<.35)
  {
   const double Sx=Z.FRand()<.5?-1:1,Sy=Z.FRand()<.5?-1:1;
   const FVector Ko=O+Ex*Sx+Ey*Sy+FVector(0,0,.2);
   F.Yuz(Ko,Ko-Ex*Sx*Z.FRandRange(.3,.6),Ko-Ey*Sy*Z.FRandRange(.4,.8),0x9c8f76,13);
  }
 }
}
UE_LOG(LogTemp,Display,TEXT("T41 kusur=%d yama=%d kazi=%d catlak=%d cukur=%d su=%d yag=%d eksik=%d cokuk=%d kirik=%d sakiz=%d"),int(UE_ARRAY_COUNT(Kusur)),
 T41Sayim[0],T41Sayim[1],T41Sayim[2],T41Sayim[3],T41Sayim[4],T41Sayim[5],T41Sayim[6],T41Sayim[7],T41Sayim[8],T41Sayim[9]);
// ---------------------------------------------------------------- şantiyeler
{
 auto& S=Santiyeler;
 // Yerel eksen: X cephe boyunca, Y sokağa doğru.
 auto Kutu=[&](FVector O,FVector X,FVector Y,double Lx,double Ly,double H,uint32 Ton,int Etiket=255)
 {
  S.Cita(O-X*Lx*.5,O+X*Lx*.5,Ly,H,Ton,Etiket);
 };
 auto Koni=[&](FVector O,double R0,double R1,double H,uint32 Ton,int N=8)
 {
  for(int J=0;J<N;J++)
  {
   const double A0=J*UE_TWO_PI/N,A1=(J+1)*UE_TWO_PI/N;
   const FVector D0(FMath::Cos(A0),FMath::Sin(A0),0),D1(FMath::Cos(A1),FMath::Sin(A1),0),Zh(0,0,H);
   S.Dort(O+D0*R0,O+D1*R0,O+D1*R1+Zh,O+D0*R1+Zh,Ton);
   if(R1>.5)S.Yuz(O+Zh,O+D0*R1+Zh,O+D1*R1+Zh,Ton);
  }
 };
 auto Yigin=[&](FRandomStream& Z,FVector O,double R0,double H,uint32 Ton)
 {
  const int N=11;
  TArray<FVector> Dis,Ic;
  for(int J=0;J<N;J++)
  {
   const double A=J*UE_TWO_PI/N;
   const FVector Dk(FMath::Cos(A),FMath::Sin(A),0);
   Dis.Add(O+Dk*R0*Z.FRandRange(.84,1.12));
   Ic.Add(O+Dk*R0*Z.FRandRange(.42,.58)+FVector(0,0,H*Z.FRandRange(.6,.8)));
  }
  const FVector Tepe=O+FVector(Z.FRandRange(-.12,.12)*R0,Z.FRandRange(-.12,.12)*R0,H);
  for(int J=0;J<N;J++)
  {
   const int K0=(J+1)%N;
   S.Dort(Dis[J],Dis[K0],Ic[K0],Ic[J],Ton,13);
   S.Yuz(Ic[J],Ic[K0],Tepe,Ton,13);
  }
 };
 int Oge[16]={};
 for(int I=0;I<int(UE_ARRAY_COUNT(Santiye));I++)
 {
  const auto& K=Santiye[I];
  const int Tur=K[4],A=K[5],B=K[6],C0=K[7];
  FRandomStream Z(4100+I*131);
  const FVector Q=P(K,K[2]),X=-Yon(K[3]*.01),Y=Sag(X),Zb(0,0,1);
  const double Yaw=X.Rotation().Yaw;
  ++Oge[Tur];
  if(Tur==0)
  {
   // İskele: 2,5 m açıklık, 2 m kat, 1,1 m derinlik. Dış yüzde branda ya da file.
   // Tünelli tipte (ana cadde) iskele 2,5 m yukarıda başlar; altında kaldırım boyunca
   // yaya tüneli, yol tarafında sac paravan vardır. Yayalar ve kurye altından geçer.
   const bool Tunel=(C0&4)!=0;
   const double Boy=A,Derin=110,Zt=Tunel?250.:0.,Tdis=C0>>4;
   const int GozSay=FMath::Max(1,FMath::CeilToInt(Boy/250.)),KatAdet=FMath::Max(1,FMath::FloorToInt((B-Zt)/200.));
   const double Ad=Boy/GozSay;
   const uint32 Boru=0x8b9195,Tahta=0x9a875f;
   static const uint32 Kumas[][3]={{0x2f6a4b,0x2a6045,0x357552},{0x2d5f98,0x27558a,0x3468a4}};
   for(int G=0;G<=GozSay;G++)
   {
    S.Direk(Q+X*(G*Ad),5.5,Zt+KatAdet*200.+105,Boru);
    S.Direk(Q+X*(G*Ad)+Y*Derin+Zb*Zt,5.5,KatAdet*200.+105,Boru);
    S.Direk(Q+X*(G*Ad),14,3,0x53575a);
    if(!Tunel)S.Direk(Q+X*(G*Ad)+Y*Derin,14,3,0x53575a);
   }
   for(int L=Tunel?0:1;L<=KatAdet;L++)
   {
    const FVector H=Zb*(Zt+L*200.);
    for(double Dk:{0.,Derin})S.Cita(Q+Y*Dk+H,Q+X*Boy+Y*Dk+H,4.5,4.5,Boru);
    for(int G=0;G<=GozSay;G++)S.Cita(Q+X*(G*Ad)+H,Q+X*(G*Ad)+Y*Derin+H,4.5,4.5,Boru);
    // Platform, etek tahtası, iki sıra korkuluk.
    S.Cita(Q+Y*(Derin*.5)+H+Zb*4.5,Q+X*Boy+Y*(Derin*.5)+H+Zb*4.5,Derin-12,4,L%3?Tahta:0x857652);
    S.Cita(Q+Y*(Derin+1)+H+Zb*8,Q+X*Boy+Y*(Derin+1)+H+Zb*8,2.5,15,0x8d7a55);
    for(double R0:{55.,105.})S.Cita(Q+Y*Derin+H+Zb*R0,Q+X*Boy+Y*Derin+H+Zb*R0,4,4,Boru);
   }
   for(int G=0;G<GozSay;G+=2)
    for(int L=0;L<KatAdet;L++)
     S.Cita(Q+X*(G*Ad)+Y*(Derin+4)+Zb*(Zt+L*200.+8),Q+X*((G+1)*Ad)+Y*(Derin+4)+Zb*(Zt+L*200.+196),4,4,Boru);
   // Branda panelleri: göz ve kat başına, hafif kırıklı. Bazı gözler açık ya da sarkık.
   const int RenkNo=C0&1;
   const double Tavan=Zt+KatAdet*200.+100.;
   for(int G=0;G<GozSay;G++)
    for(int L=0;L<=KatAdet;L++)
    {
     if(Z.FRand()<.16 && L>0 && L<KatAdet)continue;
     const double Alt=Zt+L*200.+(L==0?Z.FRandRange(6,38):3),Ust=FMath::Min(Zt+(L+1)*200.-3,Tavan);
     const double Sark=Z.FRand()<.12?Z.FRandRange(25,70):0;
     const FVector P0=Q+X*(G*Ad+4)+Y*(Derin+7),P1=Q+X*((G+.5)*Ad)+Y*(Derin+7+Z.FRandRange(2.5,7)),P2=Q+X*((G+1)*Ad-4)+Y*(Derin+7);
     const uint32 Ton=Kumas[RenkNo][Z.RandRange(0,2)];
     S.Dort(P0+Zb*Alt,P1+Zb*(Alt-Z.FRandRange(0,9)),P1+Zb*Ust,P0+Zb*(Ust-Sark),Ton);
     S.Dort(P1+Zb*(Alt-Z.FRandRange(0,9)),P2+Zb*Alt,P2+Zb*Ust,P1+Zb*Ust,Ton);
     // Bağ şeritleri.
     S.Cita(P0+Y*.8+Zb*(Alt+60),P2+Y*.8+Zb*(Alt+60),.5,2.2,0x1f3b2b+RenkNo*0x000d22);
    }
   for(double U0:{-3.,Boy+3.})
    for(int L=0;L<=KatAdet;L++)
     S.Dort(Q+X*U0+Zb*(Zt+L*200.+4),Q+X*U0+Y*(Derin+7)+Zb*(Zt+L*200.+4),Q+X*U0+Y*(Derin+7)+Zb*FMath::Min(Zt+(L+1)*200.-3,Tavan),Q+X*U0+Zb*FMath::Min(Zt+(L+1)*200.-3,Tavan),Kumas[RenkNo][L%3]);
   if(Tunel)
   {
    // Yaya tüneli: bordür tarafında direkler ve sac paravan, üstte kalas tavan, alında ikaz şeridi.
    for(int G=0;G<=GozSay;G++)
    {
     S.Direk(Q+X*(G*Ad)+Y*Tdis,7,Zt,Boru);
     S.Direk(Q+X*(G*Ad)+Y*Tdis,16,3,0x53575a);
     S.Cita(Q+X*(G*Ad)+Zb*(Zt-6),Q+X*(G*Ad)+Y*Tdis+Zb*(Zt-6),6,6,Boru);
    }
    for(int G=0;G<GozSay;G++)
    {
     const FVector P0=Q+X*(G*Ad+3.5)+Y*(Tdis+2),P1=Q+X*((G+1)*Ad-3.5)+Y*(Tdis+2);
     S.Cita(P0+Zb*5,P1+Zb*5,2.2,186,G%2?0xe6e4dc:0xdedbd1,204);
     S.Cita(P0+Zb*150,P1+Zb*150,3,17,0xb53a2c);
     for(int J=0;J<int(Ad/30);J++)
      S.Cita(Q+X*(G*Ad+J*30.)+Y*(Tdis+5)+Zb*(Zt-34),Q+X*(G*Ad+(J+1)*30.)+Y*(Tdis+5)+Zb*(Zt-34),1.2,26,(J+G)%2?0xeeeae0:0xc8372b);
    }
    S.Cita(Q-X*10+Y*(Tdis*.5)+Zb*Zt,Q+X*(Boy+10)+Y*(Tdis*.5)+Zb*Zt,Tdis+30,5,Tahta);
    const FVector M=Q+X*(Boy*.5)+Y*(Tdis+2);
    Engel("Santiye",M.X,M.Y,Boy*.5+4,7,196,Yaw);
   }
   else
   {
    const FVector M=Q+X*(Boy*.5)+Y*(Derin*.5);
    Engel("Santiye",M.X,M.Y,Boy*.5+4,Derin*.5+8,FMath::Min(double(B),400.),Yaw);
   }
  }
  else if(Tur==1)
  {
   // Beyaz sac çit: 2 m paneller, beton ayaklar, üstte kırmızı şerit.
   const double Boy=A,Yukseklik=B;
   const int Panel=FMath::Max(1,FMath::CeilToInt(Boy/200.));
   const double Ad=Boy/Panel;
   for(int G=0;G<Panel;G++)
   {
    const FVector P0=Q+X*(G*Ad+1.5),P1=Q+X*((G+1)*Ad-1.5);
    S.Cita(P0+Zb*9,P1+Zb*9,2.4,Yukseklik-9,G%3?0xe7e5dd:0xdcd9cf,Z.RandRange(196,214));
    S.Cita(P0+Zb*(Yukseklik-22),P1+Zb*(Yukseklik-22),3.4,16,0xb23a2d);
    S.Cita(P0+Zb*60,P1+Zb*60,4.2,3,0xbfc2c2);
   }
   for(int G=0;G<=Panel;G++)
   {
    S.Direk(Q+X*(G*Ad),5,Yukseklik+4,0x9ea3a6);
    Kutu(Q+X*(G*Ad),Y,X,62,22,12,0x9a968d);
   }
   const FVector M=Q+X*(Boy*.5);
   Engel("Santiye",M.X,M.Y,Boy*.5+3,9,Yukseklik,Yaw);
  }
  else if(Tur==2)
  {
   // Plastik bariyer: geniş taban, dar gövde, yansıtıcı bant.
   const uint32 Ton=C0?0xe9e5da:0xc43a2b;
   Kutu(Q,X,Y,108,42,26,Ton);
   Kutu(Q+Zb*26,X,Y,104,26,38,Ton);
   Kutu(Q+Zb*64,X,Y,100,17,16,Ton);
   for(double U0:{-30.,30.})Kutu(Q+X*U0+Zb*40,X,Y,26,27.2,9,0xd8d8cf);
   Engel("Santiye",Q.X,Q.Y,54,21,80,Yaw);
  }
  else if(Tur==3)
  {
   Kutu(Q,X,Y,36,36,3,0x25221f);
   Koni(Q+Zb*3,13.5,9.2,20,0xe2581f);Koni(Q+Zb*23,9.2,6.6,12,0xeeeae0);Koni(Q+Zb*35,6.6,3.,17,0xe2581f);
  }
  else if(Tur==4)
  {
   // Esnek duba: siyah taban, turuncu gövde, iki beyaz bant.
   Koni(Q,11,10,4,0x1f1f20);
   Koni(Q+Zb*4,4.2,4.2,30,0xe55f22);Koni(Q+Zb*34,4.3,4.3,9,0xf0ece2);Koni(Q+Zb*43,4.2,4.2,12,0xe55f22);
   Koni(Q+Zb*55,4.3,4.3,9,0xf0ece2);Koni(Q+Zb*64,4.2,3.6,12,0xe55f22);
  }
  else if(Tur==5)
  {
   // Hafriyat konteyneri: paslı gövde, üstte moloz.
   const uint32 Ton=C0?0x3d6787:0x9a5a2c;
   Kutu(Q+Zb*8,X,Y,300,150,104,Ton,222);
   Kutu(Q+Zb*112,X,Y,316,164,7,0x2f3a42);
   for(double U0:{-120.,-40.,40.,120.})Kutu(Q+X*U0+Zb*8,X,Y,7,156,104,0x2f3a42);
   for(double U0:{-110.,110.})Kutu(Q+X*U0,X,Y,24,140,8,0x2a2a2a);
   Yigin(Z,Q+Zb*112,128,34,0x8e887d);
   Engel("Santiye",Q.X,Q.Y,158,82,150,Yaw);
  }
  else if(Tur==6)
  {
   static const uint32 Ton[]={0xb8a57d,0x8f8a80,0x6f5c47,0x8b8b87};
   Yigin(Z,Q,A,B,Ton[C0&3]);
   if((C0&3)==1)
    for(int J=0;J<7;J++)
    {
     // Moloz içinde kırık tuğla ve sıva parçaları.
     const FVector O=Q+FVector(Z.FRandRange(-.8,.8)*A,Z.FRandRange(-.8,.8)*A,Z.FRandRange(.1,.5)*B);
     const FVector U=Yon(Z.FRandRange(0,180));
     S.Cita(O-U*Z.FRandRange(7,13),O+U*Z.FRandRange(7,13),Z.FRandRange(8,13),Z.FRandRange(5,8),J%3?0xa5573f:0xc9c2b2);
    }
  }
  else if(Tur==7)
  {
   // Ayaklı uyarı levhası. Yazı yok; yalnız genel işaretler.
   for(double U0:{-22.,22.})
   {
    S.Cita(Q+X*U0-Y*16,Q+X*U0+Zb*118,3,3,0x505457);
    S.Cita(Q+X*U0+Y*16,Q+X*U0+Zb*118,3,3,0x505457);
   }
   const FVector O=Q+Y*2.2+Zb*62;
   if(C0==0)
   {
    // Sarı zemin, siyah üçgen ve ünlem.
    S.Dort(O-X*30,O+X*30,O+X*30+Zb*60,O-X*30+Zb*60,0xe8c31c);
    const FVector T0=O+Y*.5+Zb*8;
    S.Yuz(T0-X*24,T0+X*24,T0+Zb*44,0x1c1c1c);
    S.Yuz(T0+Y*.4-X*17+Zb*4,T0+Y*.4+X*17+Zb*4,T0+Y*.4+Zb*36,0xe8c31c);
    S.Dort(T0+Y*.8-X*2+Zb*14,T0+Y*.8+X*2+Zb*14,T0+Y*.8+X*2.6+Zb*29,T0+Y*.8-X*2.6+Zb*29,0x1c1c1c);
    S.Dort(T0+Y*.8-X*2+Zb*7,T0+Y*.8+X*2+Zb*7,T0+Y*.8+X*2+Zb*11,T0+Y*.8-X*2+Zb*11,0x1c1c1c);
   }
   else if(C0==1)
   {
    // Beyaz zemin, kırmızı çerçeve ve çapraz bant: geçiş yok.
    S.Dort(O-X*30,O+X*30,O+X*30+Zb*60,O-X*30+Zb*60,0xb8352a);
    S.Dort(O+Y*.4-X*25+Zb*5,O+Y*.4+X*25+Zb*5,O+Y*.4+X*25+Zb*55,O+Y*.4-X*25+Zb*55,0xeeebe2);
    S.Dort(O+Y*.8-X*24+Zb*9,O+Y*.8-X*17+Zb*5,O+Y*.8+X*24+Zb*51,O+Y*.8+X*17+Zb*55,0xb8352a);
   }
   else
   {
    // Turuncu zemin, siyah kenar ve ok: yol çalışması, sağdan geç.
    S.Dort(O-X*30,O+X*30,O+X*30+Zb*60,O-X*30+Zb*60,0x1c1c1c);
    S.Dort(O+Y*.4-X*27+Zb*3,O+Y*.4+X*27+Zb*3,O+Y*.4+X*27+Zb*57,O+Y*.4-X*27+Zb*57,0xe7801f);
    S.Dort(O+Y*.8-X*18+Zb*26,O+Y*.8+X*6+Zb*26,O+Y*.8+X*6+Zb*34,O+Y*.8-X*18+Zb*34,0x1c1c1c);
    S.Yuz(O+Y*.8+X*6+Zb*18,O+Y*.8+X*20+Zb*30,O+Y*.8+X*6+Zb*42,0x1c1c1c);
   }
  }
  else if(Tur==8)
  {
   // Palet üstünde istiflenmiş parke taşı, üstünde çemberleme şeridi.
   Kutu(Q,X,Y,118,98,13,0x8e7a55);
   for(int J=0;J<5;J++)Kutu(Q+Zb*(13+J*12.2),X,Y,112-(J%2),92-(J%2)*1.2,11.6,J%2?0xa29b90:0xaaa499);
   for(double U0:{-34.,34.})Kutu(Q+X*U0+Zb*13,X,Y,3,93.5,61.6,0x24282b);
  }
  else if(Tur==9)
  {
   // Çimento torbaları: kraft kağıt, kat kat ve hafif kaçık.
   for(int J=0;J<4;J++)
    for(double U0:{-22.,22.})
     Kutu(Q+X*(U0+Z.FRandRange(-3,3))+Y*Z.FRandRange(-3,3)+Zb*(J*13.),J%2?Y:X,J%2?X:Y,62,40,12.4,J%3?0xb9a883:0xae9c78);
   Kutu(Q+X*58+Y*10,X,Y,62,40,12.4,0xb5a37e);
  }
  else if(Tur==10)
  {
   Kutu(Q,X,Y,200,60,22,0xa3a199,210);Kutu(Q+Zb*22,X,Y,200,34,34,0xa3a199,210);Kutu(Q+Zb*56,X,Y,200,18,26,0xa8a69e,210);
   Engel("Santiye",Q.X,Q.Y,100,30,82,Yaw);
  }
  else if(Tur==11)
  {
   const double Lx=A*.5,Ly=B*.5;
   if(C0==0)
   {
    // Yol kenarında açık hendek: koyu taban, kırık asfalt dudağı, içinde boru.
    Yama(S,Z,Q+Zb*.2,X,Y,A+26,B+24,0x2b2c2e,26,4.);
    Yama(S,Z,Q+Zb*.34,X,Y,A,B,0x15110d,13,3.);
    S.Cita(Q-X*(Lx-12)+Zb*.4,Q+X*(Lx-12)+Zb*.4,B*.5,.8,0x231c15,13);
    S.Cita(Q-X*(Lx-20)+Y*4+Zb*.6,Q+X*(Lx-20)+Y*4+Zb*.6,13,9,0x3e6f9a);
    for(int J=0;J<9;J++)
    {
     const FVector O=Q+X*Z.FRandRange(-Lx,Lx)-Y*(Ly+Z.FRandRange(4,22))+Zb*.4;
     const FVector U=Yon(Z.FRandRange(0,180));
     S.Cita(O-U*Z.FRandRange(6,14),O+U*Z.FRandRange(6,14),Z.FRandRange(7,15),Z.FRandRange(2,5),0x2f3032,26);
    }
   }
   else
   {
    // Sökülmüş kaldırım: sıkıştırılmış kum yatağı, kenarda mastar ipi, dağınık taşlar.
    Yama(S,Z,Q+Zb*.25,X,Y,A,B,0x3a342c,13,3.);
    Yama(S,Z,Q+Zb*.4,X,Y,A-9,B-9,0xa99a7c,13,2.4);
    for(int J=0;J<int(A/90);J++)
    {
     const FVector O=Q+X*Z.FRandRange(-Lx+20,Lx-20)+Y*Z.FRandRange(-Ly+15,Ly-15)+Zb*.5;
     const FVector U=Yon(Z.FRandRange(0,180));
     S.Cita(O-U*10,O+U*10,10,Z.FRandRange(5.5,7),J%3?0xa59e93:0x9a9287);
    }
    for(double U0:{-Lx,Lx})S.Direk(Q+X*U0-Y*(Ly-4),2.5,34,0x7a5a3a);
    S.Cita(Q-X*Lx-Y*(Ly-4)+Zb*30,Q+X*Lx-Y*(Ly-4)+Zb*30,.8,.8,0xd9432e);
    // Yeni döşenmiş birkaç sıra taş: işin bittiği uç.
    for(int J=0;J<3;J++)
     S.Cita(Q-X*(Lx-4)+Y*(Ly-12-J*23.5)+Zb*.5,Q-X*(Lx-150)+Y*(Ly-12-J*23.5)+Zb*.5,22.4,6,J%2?0xb3ada2:0xaca59a,110);
   }
  }
  else if(Tur==12)
  {
   // El arabası.
   Kutu(Q+Zb*30,X,Y,78,52,20,0x3f5c4a);Kutu(Q+Zb*27,X,Y,58,40,4,0x35503f);
   Kutu(Q+X*40+Zb*4,X,Y,26,7,26,0x1d1d1e);
   for(double U0:{-22.,22.})
   {
    S.Cita(Q+Y*U0-X*20+Zb*30,Q+Y*U0-X*82+Zb*46,3,3,0x6e7377);
    S.Direk(Q+Y*U0-X*30,3,30,0x6e7377);
   }
  }
  else if(Tur==13)
  {
   // Cepheyi tutan ahşap payanda: iki eğik kalas, yatay kuşak, taban takozu.
   const double Yukseklik=A;
   for(double U0:{-36.,36.})
   {
    S.Cita(Q+X*U0+Y*150+Zb*8,Q+X*U0+Y*6+Zb*Yukseklik,13,13,0x8a7650);
    S.Cita(Q+X*U0+Y*96+Zb*8,Q+X*U0+Y*6+Zb*(Yukseklik*.52),11,11,0x7f6c49);
   }
   S.Cita(Q-X*150+Y*8+Zb*(Yukseklik-8),Q+X*150+Y*8+Zb*(Yukseklik-8),10,20,0x8e7a54);
   S.Cita(Q-X*150+Y*8+Zb*(Yukseklik*.5),Q+X*150+Y*8+Zb*(Yukseklik*.5),10,18,0x857150);
   Kutu(Q+Y*156,X,Y,112,34,12,0x6f5d40);
   Engel("Santiye",(Q+Y*80).X,(Q+Y*80).Y,60,84,200,Yaw);
  }
  else if(Tur==14)
  {
   for(int J=0;J<6;J++)
   {
    const FVector O=Q+Y*((J%3)*22.-22)+Zb*((J/3)*5.2)+X*Z.FRandRange(-9,9);
    S.Cita(O-X*150,O+X*150,20,4.6,J%2?0xa08a5e:0x93805a);
   }
  }
  else if(Tur==15)
  {
   // Kırmızı beyaz ikaz bandı: 40 cm aralıklı renk, ortada hafif sarkma.
   const int Parca=FMath::Max(2,int(A/40));
   for(int J=0;J<Parca;J++)
   {
    auto Nokta=[&](int N){const double T=double(N)/Parca;return Q+X*(A*T)+Zb*(88-4*T*(1-T)*14);};
    S.Cita(Nokta(J),Nokta(J+1),.6,7,J%2?0xeeeae0:0xc8372b);
   }
  }
 }
 UE_LOG(LogTemp,Display,TEXT("T41 santiye=%d oge=%d iskele=%d cit=%d bariyer=%d koni=%d duba=%d konteyner=%d yigin=%d levha=%d"),int(UE_ARRAY_COUNT(SantiyeYer)),int(UE_ARRAY_COUNT(Santiye)),
  Oge[0],Oge[1],Oge[2],Oge[3],Oge[4],Oge[5],Oge[6],Oge[7]);
}
